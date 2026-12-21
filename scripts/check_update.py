#!/usr/bin/env python3
"""Check public candidate manifests, retain last known URLs, and check optional XMLTV."""
import concurrent.futures
import datetime as dt
import json
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / "channels.json").read_text(encoding="utf-8"))
PLAYLIST = ROOT / "malaysia.m3u"
STATUS = ROOT / "status.json"
TIMEOUT = 15
MAX_MANIFEST = 256 * 1024

def get(url, limit):
    if urllib.parse.urlparse(url).scheme != "https":
        raise ValueError("HTTPS required")
    req = urllib.request.Request(url, headers={"User-Agent": "MalaysiaIPTV-LinkCheck/1.0"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        if urllib.parse.urlparse(response.geturl()).scheme != "https":
            raise ValueError("HTTPS redirect required")
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Response too large")
        return data

def probe(url):
    try:
        body = get(url, MAX_MANIFEST).decode("utf-8-sig", errors="strict")
        if not body.startswith("#EXTM3U") or "#EXT-X-" not in body:
            return "not_hls"
        if re.search(r'#EXT-X-(?:SESSION-)?KEY:.*(?:KEYFORMAT="(?!identity")|METHOD=SAMPLE-AES)', body):
            return "drm_or_unsupported"
        return "manifest_ok"
    except urllib.error.HTTPError as e:
        return "http_" + str(e.code)
    except (OSError, ValueError, UnicodeError):
        return "network_or_invalid"

def previous_urls():
    out = {}
    if PLAYLIST.exists():
        lines = PLAYLIST.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines[:-1]):
            match = re.search(r'tvg-id="([^"]+)"', line)
            if line.startswith("#EXTINF:") and match and lines[i+1].startswith("https://"):
                out[match.group(1)] = lines[i+1]
    return out

def check_channel(channel, previous):
    urls = channel["urls"]
    chosen = previous if previous in urls else urls[0]
    result = probe(chosen)
    checks = [{"url": chosen, "result": result}]
    # Do not try alternative URLs to get around an access denial.
    if result in ("http_400", "http_404", "http_410", "not_hls", "network_or_invalid"):
        for alternative in urls:
            if alternative == chosen:
                continue
            alt_result = probe(alternative)
            checks.append({"url": alternative, "result": alt_result})
            if alt_result == "manifest_ok":
                chosen, result = alternative, alt_result
                break
            if alt_result in ("http_401", "http_403", "http_451"):
                break
    return {"id": channel["id"], "name": channel["name"],
            "selected_url": chosen, "result": result, "checks": checks}

def xmltv_time(value):
    parts = value.split()
    if len(parts) != 2 or not re.fullmatch(r"[+-]\d{4}", parts[1]):
        return None
    try:
        return dt.datetime.strptime(" ".join(parts), "%Y%m%d%H%M%S %z")
    except ValueError:
        return None

def check_epg():
    url = CAT.get("epg_url")
    if not url:
        return {"state": "not_configured", "matched_ids": []}
    try:
        root = ET.fromstring(get(url, 12 * 1024 * 1024))
        if root.tag != "tv":
            return {"state": "invalid_xmltv", "matched_ids": []}
        ids = {c["id"] for c in CAT["channels"]}
        declared = {e.get("id") for e in root.findall("channel")}
        now = dt.datetime.now(dt.timezone.utc)
        active = set()
        for p in root.findall("programme"):
            stop = xmltv_time(p.get("stop", ""))
            if stop and stop > now and p.get("channel") in ids & declared:
                active.add(p.get("channel"))
        return {"state": "available" if active else "no_current_matching_programmes",
                "url": url, "matched_ids": sorted(active)}
    except (OSError, ValueError, ET.ParseError):
        return {"state": "unavailable", "url": url, "matched_ids": []}

def main():
    prior = previous_urls()
    channels = CAT["channels"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda c: check_channel(c, prior.get(c["id"])), channels))
    epg = check_epg()
    header = '#EXTM3U'
    if epg["state"] == "available":
        header += ' x-tvg-url="' + epg["url"] + '"'
    lines = [header]
    for c, result in zip(channels, results):
        lines.append('#EXTINF:-1 tvg-id="{id}" tvg-name="{name}" tvg-logo="{logo}" group-title="{group}",{name}'.format(**c))
        lines.append(result["selected_url"])
    playlist = "\n".join(lines) + "\n"
    PLAYLIST.write_text(playlist, encoding="utf-8")
    summary = {
        "checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "method": "HTTPS HLS manifest check only; not a playback or rights guarantee. Runner region may differ from Malaysia. Access denials are not bypassed; last known candidate URLs stay listed.",
        "total": len(results),
        "manifest_ok": sum(r["result"] == "manifest_ok" for r in results),
        "channels": results, "epg": epg,
    }
    STATUS.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f'{summary["manifest_ok"]}/{summary["total"]} HLS manifests accessible; EPG: {epg["state"]}')
    for r in results:
        print(f'{r["name"]}: {r["result"]}')

if __name__ == "__main__":
    main()

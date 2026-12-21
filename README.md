# Malaysia IPTV — Nuvio + IPTV

Playlist M3U saluran Malaysia free-to-air, tanpa langganan repository, API key, login peribadi, proxy, token sesi atau pemintasan DRM/geosekatan.

## Tambah dalam Nuvio + IPTV

- Settings → Live TV → Add M3U Playlist
- Nama: Malaysia Live TV
- URL: https://raw.githubusercontent.com/syazzy55/malaysia-iptv/main/malaysia.m3u
- Simpan, buka Live TV, refresh playlist selepas kemas kini.

## Saluran
RTM: TV1, TV2, TV Okey, Sukan RTM, Berita RTM, TV6.
Media Prima: TV3, DidikTV KPM, 8TV, TV9.

Pautan adalah calon HLS yang disenaraikan secara awam, bukan jaminan siaran boleh dimainkan atau kebenaran pemain pihak ketiga. RTM dan Media Prima mungkin menyekat akses melalui pemain luar, negara atau waktu tertentu. Gunakan laman/aplikasi rasmi jika pautan ditolak. Repository hanya menyediakan pautan, bukan menyiarkan semula video.

## Auto-check dan kemas kini
Workflow **Check and update Malaysia IPTV** menyemak setiap enam jam (02:17, 08:17, 14:17, 20:17 waktu Malaysia; jadual GitHub boleh lewat). Boleh juga dijalankan secara manual dari Actions. Ia menguji respons manifest HLS sahaja, bukan playback, dan memilih alternatif yang telah disenaraikan dalam channels.json jika pautan asal rosak. Jika tidak dapat diuji atau akses ditolak, pautan sedia ada dikekalkan dan status direkodkan tanpa memintas sekatan. Runner GitHub mungkin berada di luar Malaysia.

- Status: https://github.com/syazzy55/malaysia-iptv/blob/main/status.json
- Actions: https://github.com/syazzy55/malaysia-iptv/actions
- Untuk mengganti URL rasmi yang berubah, kemas kini channels.json. Tiada penjana token atau pengimbas rawak yang cuba mencari akses tersembunyi.

## EPG dan logo
Logo menggunakan pautan awam daripada FreewatchMY; hak logo kekal milik penyiar. EPG pilihan daripada Freeview IPTV hanya akan ditambah pada kepala M3U jika XMLTV mengandungi ID saluran sepadan dan program yang belum berakhir. Jika tidak tersedia, playlist tetap berfungsi tanpa EPG. Tiada jadual rekaan.

## Sumber
- RTMKlik: https://rtmklik.rtm.gov.my/
- Tonton: https://www.tonton.com.my/
- Rujukan alamat HLS dan logo: https://github.com/FreemediaMY/FreemediaMY/blob/main/FreewatchMY
- Rujukan EPG pilihan: https://github.com/Ceruss/iptv-indonesia
- Dokumentasi Nuvio + IPTV Mobile: https://github.com/homelessbrian/NuvioPlusIPTV-Mobile

Untuk penggunaan peribadi; hormat terma penyiar dan batasan akses.

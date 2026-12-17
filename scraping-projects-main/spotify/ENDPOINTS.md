# Spotify — Peta Endpoint (audit 2026-12-03)

Prinsip user: **semua endpoint, jangan sampai ada yang terlewat.**
Setiap endpoint wajib berakhir dengan salah satu status:
`OK-DATA` / `OK-KOSONG` / `BUTUH-SCOPE` / `DEPRECATED` / `TIDAK-TERSEDIA-DI-KONEKTOR` / `WRITE-ONLY (tidak diuji destruktif)`

## Lapisan 1 — Web API resmi `api.spotify.com/v1`
Sumber: dokumentasi resmi Spotify (developer.spotify.com/documentation/web-api).
Total terkonfirmasi dari indeks referensi: **98 pola route = 96 kombinasi method/path resmi + 2 endpoint OAuth** di accounts.spotify.com.

### OAuth (2)
- GET accounts.spotify.com/authorize
- POST accounts.spotify.com/api/token

### Albums (8)
GET /albums/{id} · GET /albums · GET /albums/{id}/tracks · GET /me/albums · PUT /me/albums · DELETE /me/albums · GET /me/albums/contains · GET /browse/new-releases

### Artists (5)
GET /artists/{id} · GET /artists · GET /artists/{id}/albums · GET /artists/{id}/top-tracks · GET /artists/{id}/related-artists
Catatan: related-artists termasuk yang didepresiasi Spotify Nov 2024 untuk aplikasi baru — wajib diuji, bukan diasumsikan ada.

### Audiobooks (7)
GET /audiobooks/{id} · GET /audiobooks · GET /audiobooks/{id}/chapters · GET /me/audiobooks · PUT /me/audiobooks · DELETE /me/audiobooks · GET /me/audiobooks/contains

### Chapters / Episodes / Shows (15)
GET /chapters/{id} · GET /chapters · GET /episodes/{id} · GET /episodes · GET /me/episodes · PUT /me/episodes · DELETE /me/episodes · GET /me/episodes/contains · GET /shows/{id} · GET /shows · GET /shows/{id}/episodes · GET /me/shows · PUT /me/shows · DELETE /me/shows · GET /me/shows/contains

### Browse / Search / Markets / Genres (6)
GET /search · GET /browse/categories · GET /browse/categories/{id} · GET /browse/categories/{id}/playlists · GET /browse/featured-playlists · GET /markets · GET /recommendations/available-genre-seeds

### Generic Library (3)
PUT /me/library · DELETE /me/library · GET /me/library/contains

### Playlists (19, termasuk jalur deprecated /tracks dan jalur kini /items)
GET /playlists/{id} · PUT /playlists/{id} · GET|PUT|POST|DELETE /playlists/{id}/tracks (deprecated) · GET|PUT|POST|DELETE /playlists/{id}/items · GET /me/playlists · POST /me/playlists · GET /users/{user_id}/playlists · POST /users/{user_id}/playlists · GET /playlists/{id}/images · PUT /playlists/{id}/images · PUT /playlists/{id}/followers · DELETE /playlists/{id}/followers · GET /playlists/{id}/followers/contains

### Player (15)
GET /me/player · PUT /me/player · GET /me/player/devices · GET /me/player/currently-playing · PUT /me/player/play · PUT /me/player/pause · POST /me/player/next · POST /me/player/previous · PUT /me/player/seek · PUT /me/player/repeat · PUT /me/player/volume · PUT /me/player/shuffle · GET /me/player/recently-played · GET /me/player/queue · POST /me/player/queue

### Tracks / Audio (10)
GET /tracks/{id} · GET /tracks · GET /me/tracks · PUT /me/tracks · DELETE /me/tracks · GET /me/tracks/contains · GET /audio-features · GET /audio-features/{id} · GET /audio-analysis/{id} · GET /recommendations
Catatan: audio-features, audio-analysis, recommendations didepresiasi Nov 2024 untuk aplikasi baru — wajib diuji dan dicatat hasilnya apa adanya.

### Users / Profile / Top / Follows (7)
GET /me · GET /me/top/{type} · GET /users/{user_id} · GET /me/following · PUT /me/following · DELETE /me/following · GET /me/following/contains

## Lapisan 2 — Permukaan konektor Muse (yang benar-benar bisa dieksekusi di sini)
Perintah: search (7 tipe: TRACKS/ALBUMS/ARTISTS/PLAYLISTS/EPISODES/PODCASTS/AUDIOBOOKS), experience, next-page, library (filter: ALBUMS/ARTISTS/PLAYLISTS/EPISODES/PODCASTS/SHOWS/PODCASTS_AND_SHOWS/AUDIOBOOKS + unfiltered), save/unsave, create/add/update-collection, devices, play/pause/resume/skip/previous/seek/shuffle/repeat/volume/transfer/queue/now-playing, save-to-spotify shows/episodes.
Scope yang diberikan saat connect: user-read-playback-state, user-library-read, user-follow-read, user-modify-playback-state, user-library-modify, playlist-modify-private, user-follow-modify, app-remote-control, sts-content-management.
**Tidak tersedia lewat konektor** (dicatat eksplisit di doc konektor): home, recommendations, check-saved, section-items, hapus playlist, hapus item dari playlist, urut-ulang playlist.
Artinya: endpoint resmi yang tidak punya padanan konektor = status TIDAK-TERSEDIA-DI-KONEKTOR, bukan "terlewat".

## Lapisan 3 — API internal aplikasi / web player (audit lanjutan, seperti pola Doujindesu/Komiku Plus)
Permukaan non-resmi yang dipakai aplikasi Spotify sendiri (partner/pathfinder, spclient, lyrics, home/feed) — belum diaudit. Ini lapisan yang menentukan apakah ada data di luar Web API resmi (mis. lirik, home feed, chart internal). Tidak dijanjikan bisa diambil sebelum audit membuktikannya.

## Probe awal akun (2026-12-03, 19:04 WIB)
- status: connected
- library semua filter (PLAYLISTS/ALBUMS/ARTISTS/EPISODES/PODCASTS/SHOWS/PODCASTS_AND_SHOWS/AUDIOBOOKS + unfiltered): 200, items kosong semua
- devices: 200, tidak ada device aktif
- now-playing: 200, NONE (tidak ada yang sedang diputar)
File: data/probe/probe_2026-12-03.json

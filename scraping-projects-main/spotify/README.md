# Spotify — Peta Fitur & Dokumentasi Endpoint

Proyek dokumentasi, **bukan crawl penuh** (keputusan user 2026-12-03): yang penting
semua fitur Spotify yang bisa diakses Muse **terpetakan jelas** dan setiap fitur
punya **satu sample respons nyata** untuk dokumentasi.

## Status akhir proyek (2026-12-03 malam)

| Fase | Status | Dokumen |
|---|---|---|
| API resmi + konektor (98 route, 28 sample) | **Tuntas** | README ini + `ENDPOINTS.md` |
| API internal anonim (embed, server-time) | **Tuntas** | `INTERNAL_API.md` |
| API internal login (lirik, friend activity) | **Tuntas** — lirik terbuka (sample tersimpan), buddylist kosong | `INTERNAL_API.md` §10, `data/internal_loggedin/` |
| Pathfinder — registri 180 operasi | **Tuntas** — 180/180 hash terverifikasi terdaftar di server | `pathfinder/PATHFINDER.md` |
| Pathfinder — panen isi (token anonim + putaran login) | **Tuntas** — 124 operasi berisi data nyata; operasi akun terbuka saat putaran login | `pathfinder/HARVEST_DATA.md`, `data/pathfinder_data/` |
| Media (gambar, preview, canvas, video) | **Tuntas** — gambar & preview 30 dtk bisa; canvas tidak keluar via web; video/lagu utuh DRM | `data/images_sample/` |
| Harga Premium + trial, 184 negara | **Tuntas** — 727 baris paket; 154 negara intro gratis, 6 berbayar | `PREMIUM_PRICES.md`, `data/premium_prices/` |
| Pembayaran | **Tuntas** — terbukti tidak ada permukaan billing di API resmi maupun internal | `INTERNAL_API.md` |
| **Charts** | **DILEWATI atas keputusan user (2026-12-03)** — mekanisme auth terbongkar penuh (silent OAuth, kode otorisasi berhasil terbit), tetapi penukaran kode→token diblokir egress proxy lingkungan Muse sendiri; data chart belum terambil. Satu-satunya jalur sisa: user mengunduh CSV dari charts.spotify.com di browser-nya sendiri | `INTERNAL_API.md` §11 |

Sisa kecil yang terdokumentasi belum tuntas: 8 operasi home/browse terhalang scalar
`EndUserIntegration`; 8 operasi keluarga getAlbum membalas 500 bahkan dengan login
(perilaku backend); `isFollowingUsers` belum teruji benar (kesalahan seeding skrip);
2 dari 167 chunk bundle Pathfinder tidak terambil; 30 mutation Pathfinder tidak
dieksekusi isinya (operasi tulis); sisa spclient (metadata protobuf, client-token)
baru terpetakan.

- Tanggal audit: 2026-12-03
- Akun terhubung: ya (`status: connected`); library akun memang kosong (dikonfirmasi user)
- Sample: `data/samples/` — 28 file JSON; 12 berkas yang dulu dipotong ke 3 item pertama diambil ulang utuh pada 2026-12-09 mengikuti aturan sampel baru
- Peta endpoint resmi lengkap (98 route): `ENDPOINTS.md`
- Batas konektor: 300 request/menit, burst 50

## Ringkasan hasil uji

| Kelompok | Hasil |
|---|---|
| Koneksi | OK |
| Search (7 tipe) | OK-DATA semua |
| Library (unfiltered + 7 filter) | OK-KOSONG semua (akun memang kosong) |
| Experience/detail (6 tipe) | OK-DATA 5, episode OK tapi sections kosong (lihat catatan) |
| Paginasi (next-page) | OK — terverifikasi penuh: playlist 50 track = 5 halaman × 10 |
| Player read (devices, now-playing, queue) | OK-KOSONG (tidak ada device / tidak ada yang diputar) |
| Tulis library (save → unsave track yang sama) | OK 200/200, akun dikembalikan kosong |
| Save to Spotify (shows) | OK-KOSONG (`{"shows":[]}`) |
| Fitur tulis/pemutar lain | Terdokumentasi, tidak dieksekusi (butuh device aktif / mengubah akun) |
| Fitur resmi tanpa padanan konektor | Tercatat eksplisit di bagian "Tidak tersedia" |

## 1. Koneksi

| Fitur | Perintah | Padanan resmi | Status | Sample |
|---|---|---|---|---|
| Cek status koneksi | `spotify-api status` | OAuth accounts.spotify.com/authorize + /api/token | OK — `{"status":"connected"}` | `status.json` |
| Putuskan koneksi | `spotify-api disconnect` | — | Tidak diuji (akan memutus akses) | — |

Scope yang diberikan saat connect: `user-read-playback-state, user-library-read,
user-follow-read, user-modify-playback-state, user-library-modify,
playlist-modify-private, user-follow-modify, app-remote-control, sts-content-management`.
Konsekuensi: endpoint resmi yang butuh scope di luar daftar ini (mis. `user-top-read`,
`user-read-recently-played`, `user-read-playback-position`, `playlist-read-private`)
tidak bisa dijanjikan lewat koneksi ini.

## 2. Search — `GET /v1/search`

Perintah: `spotify-api search --query <q> [--artist <a>] --search-type <TIPE>`
Satu tipe per panggilan; query uji: `love`. Semua **200 OK-DATA**.

| Tipe | Sample | Contoh hasil pertama |
|---|---|---|
| TRACKS | `search_tracks.json` | "Love Story (Taylor's Version)" — Taylor Swift |
| ALBUMS | `search_albums.json` | "Love Me" — JMSN (2023) |
| ARTISTS | `search_artists.json` | Music Travel Love (2.033.789 monthly listeners) |
| PLAYLISTS | `search_playlists.json` | playlist user + editorial Spotify |
| EPISODES | `search_episodes.json` | "LOVE BIRD JUARA" — Kicau Mania |
| PODCASTS | `search_podcasts.json` | "Love Talk" (show) |
| AUDIOBOOKS | `search_audiobooks.json` | "The Love Hypothesis" — Ali Hazelwood |

Field per item (search): `title, subtitle, spotify_uri, spotify_url, traits`,
plus per tipe: track/episode `duration_ms, is_explicit`; album `release_date`;
artis `subtitle` berisi monthly listeners.
Catatan: search album per artis terukur mentok 10 hasil — search **bukan**
alat enumerasi diskografi.

## 3. Library (baca) — padanan `GET /v1/me/*`

Perintah: `spotify-api library [--filter <FILTER>]`
Semua **200 OK-KOSONG** — struktur respons: `sections: [{items: []}]`.

| Filter | Padanan resmi | Sample |
|---|---|---|
| (tanpa filter) | campuran /me | `library_unfiltered.json` |
| PLAYLISTS | GET /me/playlists | `library_playlists.json` |
| ALBUMS | GET /me/albums | `library_albums.json` |
| ARTISTS | GET /me/following (artis) | `library_artists.json` |
| EPISODES | GET /me/episodes | `library_episodes.json` |
| PODCASTS | GET /me/shows | `library_podcasts.json` |
| SHOWS | GET /me/shows | `library_shows.json` |
| AUDIOBOOKS | GET /me/audiobooks | `library_audiobooks.json` |

Catatan: filter `TRACKS` ditolak sebagai filter library; track tersimpan dicari
lewat panggilan library tanpa filter atau search TRACKS.

## 4. Detail / Experience + paginasi

Perintah: `spotify-api experience --id <spotify_uri>`, lanjut halaman dengan
`spotify-api next-page --url <next>` (URL `partner.spotify.dev` apa adanya, jangan dibuat sendiri).
Respons: `rendering_style: "entity"`, berisi section berisi item terkait entitas itu
(bukan selalu isi mentahnya — mis. experience track mengembalikan track terkait).

| Tipe | URI uji | Status | Sample |
|---|---|---|---|
| Track | spotify:track:3CeCwYWvdfXbZLXFhBrbnf | OK-DATA | `experience_track.json` |
| Album | spotify:album:1Ye7yrA7vAlQnoooj8yDXb (The Beatles "Love") | OK-DATA — item = track album | `experience_album.json` |
| Artist | spotify:artist:33tFkBLsl6f8TjKkV0uF0C (Lovejoy) | OK-DATA — item = top tracks, subtitle = play count | `experience_artist.json` |
| Playlist | spotify:playlist:37i9dQZF1DXcBWIGoYBM5M (Today's Top Hits) | OK-DATA — 50 track penuh via 4× next-page | `experience_playlist.json` + `data/probe/todays_top_hits.json` |
| Show | spotify:show:26DYQBOVR0qSUQAAPLq2MJ | OK-DATA — item = episode show | `experience_show.json` |
| Episode | spotify:episode:2JthPa0KCZfuvKCBlxfCJs | OK tapi `sections: []` — hanya `title` ("LOVE BIRD JUARA") yang kembali | `experience_episode.json` |

Format next-page berbeda dari experience: item ada di field `items` tingkat atas,
disertai `next, next_offset, total_items, url`.

## 5. Library (tulis) — padanan `PUT/DELETE /v1/me/library`, `/v1/me/tracks`, dll.

| Fitur | Perintah | Status |
|---|---|---|
| Simpan item | `save --uri <uri>` / `save --current` | **Teruji**: save track → 200, `body: null` (`save_track.json`) |
| Hapus simpan | `unsave --uri/--uris/--current` (maks 50 URI, playlist ditolak) | **Teruji**: unsave track yang sama → 200 (`unsave_track.json`); akun kembali kosong |

## 6. Playlist (tulis)

| Fitur | Perintah | Padanan resmi | Status |
|---|---|---|---|
| Buat playlist | `create-collection --name <n> [--add-current]` | POST /me/playlists | Terdokumentasi, tidak diuji — playlist tidak bisa dihapus lewat konektor, jadi uji akan mengotori akun permanen |
| Tambah item | `add-to-collection --collection-uri/--collection-name --uris/--current [--position-*]` | POST /playlists/{id}/items | Terdokumentasi, tidak diuji |
| Ganti nama | `update-collection --collection-uri --name <n>` | PUT /playlists/{id} | Terdokumentasi, tidak diuji |

## 7. Player — padanan `GET/PUT/POST /v1/me/player/*`

Read (semua teruji, 200):

| Fitur | Perintah | Hasil uji | Sample |
|---|---|---|---|
| Device tersedia | `devices` | `body: {}` — tidak ada device aktif | `devices.json` |
| Sedang diputar | `now-playing` | `playback_status: "NONE"` | `now_playing.json` |
| Antrean | `get-queue` | `previous: [], upcoming: []` | `get_queue.json` |

Kontrol (terdokumentasi, tidak diuji — tidak ada device aktif saat audit):
`play --context-uri/--uid/--restart-current`, `pause`, `resume`, `skip`, `previous`,
`seek --position-ms/--offset-ms`, `set-playback-options --shuffle/--no-shuffle --repeat off|one|all`,
`set-volume --volume-percent 0-100`, `transfer --target-device-id`, `add-to-queue --query/--item-uri`.

## 8. Save to Spotify (show buatan user di Muse)

Perintah terpisah: `save-to-spotify --json shows|episodes ...`
Teruji: `shows` → `{"shows":[]}` OK-KOSONG (`sts_shows.json`).
Terdokumentasi: `shows get <id>`, `episodes --show-id <id>`, `episodes status <id> --wait`,
`episodes delete`, `shows delete` (menghapus semua episode di dalamnya).

## 9. Tidak tersedia lewat konektor (eksplisit, bukan terlewat)

Dari dokumentasi konektor: `home`, `recommendations`, `check-saved`, `section-items`,
**hapus playlist**, **hapus item dari playlist**, **urut-ulang playlist**.
Endpoint resmi lain tanpa padanan perintah konektor (ada di `ENDPOINTS.md`, status
TIDAK-TERSEDIA-DI-KONEKTOR): browse categories, featured playlists, new-releases,
markets, genre seeds, top items user, recently-played, audio-features, audio-analysis,
related-artists, profil user publik, cover playlist.
Sebagian di antaranya juga didepresiasi Spotify untuk aplikasi baru sejak Nov 2024
(related-artists, audio-features, audio-analysis, recommendations).

## 10. Struktur data sample

Semua sample di `data/samples/` adalah JSON respons konektor apa adanya
(attribution "Content provided by Spotify", `ok`, `status`); sejak
2026-12-09 daftarnya disimpan utuh tanpa potongan per section (12 berkas
diambil ulang, paginasi diikuti sampai habis). Sample mentah paginasi penuh playlist
ada di `data/probe/todays_top_hits.json` (50 track, 57 nama artis di kredit).

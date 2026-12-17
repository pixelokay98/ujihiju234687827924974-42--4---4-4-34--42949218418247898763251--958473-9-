# YouTube Music — Inventaris Endpoint

Audit 2026-12-03. Basis: `https://music.youtube.com/youtubei/v1/`, POST JSON,
konteks klien `WEB_REMIX` (clientName 67) versi `1.20261130.07.00`, kunci API
publik tertanam di halaman utama music.youtube.com. Status dari uji anonim
nyata; sample di `data/samples/`.

## Innertube — terbukti jalan anonim

| Endpoint | Parameter kunci | Untuk |
|---|---|---|
| `search` | `query`, `params` (filter), `continuation` | Pencarian + paginasi |
| `music/get_search_suggestions` | `input` | Saran pencarian |
| `browse` | `browseId`, `params`, `continuation` | Semua halaman (beranda, charts, artis, album, playlist, lirik, genre) |
| `next` | `videoId`, `playlistId`, `continuation` | Radio/automix, up next, panel lirik (sumber browseId `MPLYt_...`) |
| `music/get_queue` | `videoIds[]`, `playlistId` | Antrean putar |
| `player` | `videoId`, `playbackContext` | Metadata + streamingData — **terkunci anonim di lingkungan ini** (anti-bot) |
| `account/account_menu` | — | Menu akun (anonim: menu umum saja) |

Filter `params` untuk `search` (token protobuf ter-encode, stabil per jenis):
lagu `EgWKAQIIAWoKEAoQAxAEEAUQCg%3D%3D`, video `EgWKAQIQAWoKEAoQAxAEEAUQCg%3D%3D`,
album `EgWKAQIYAWoKEAoQAxAEEAUQCg%3D%3D`, artis `EgWKAQIgAWoKEAoQAxAEEAUQCg%3D%3D`,
playlist `EgWKAQIoAWoKEAoQAxAEEAUQCg%3D%3D`.

browseId tetap yang terverifikasi: `FEmusic_home`, `FEmusic_explore`,
`FEmusic_charts`, `FEmusic_new_releases`, `FEmusic_moods_and_genres`,
`FEmusic_podcasts`, `FEmusic_library_landing` (login). browseId entitas:
album `MPREb_...`, artis `UC...`, playlist `VL...`, lirik `MPLYt_...`,
podcast episode/show mengikuti pola browseId dari respons explore/podcasts.

## Innertube — login (SUDAH diuji 2026-12-03 malam; baca OK, tulis tidak dieksekusi)

| Endpoint | Untuk | Hasil uji |
|---|---|---|
| `account/account_menu` | Menu + identitas akun | OK-DATA (channel "Reupload Content") |
| browse `FEmusic_library_landing` | Library | OK, kosong; sub-id `FEmusic_liked_*` terpetakan |
| browse `VLLM` | Lagu disukai | OK, kosong (0 lagu) |
| browse `FEmusic_history` | Riwayat dengar | OK, kosong |
| `like/like`, `like/removelike` | Suka/batal suka lagu | Tidak dieksekusi (tulis) |
| `subscription/subscribe`, `subscription/unsubscribe` | Langganan artis | Tidak dieksekusi (tulis) |
| `playlist/create`, `playlist/edit` | Buat/ubah playlist pribadi | Tidak dieksekusi (tulis) |

Autentikasi: cookie Google (`SAPISID` dkk.) → header
`Authorization: SAPISIDHASH <ts>_<sha1>` + header `X-Goog-AuthUser`.

## Konteks klien lain yang diuji untuk `player`

WEB_REMIX (UNPLAYABLE), WEB (UNPLAYABLE), TVHTML5 (LOGIN_REQUIRED),
WEB_EMBEDDED_PLAYER (ERROR unavailable), TVHTML5_SIMPLY_EMBEDDED_PLAYER
(ERROR unsupported), ANDROID / ANDROID_MUSIC / IOS_MUSIC (HTTP 400, termasuk
dengan kunci API aplikasi Android). Kesimpulan: gerbang anti-bot per-IP,
bukan per-klien.

## API resmi — YouTube Data API v3 (tidak diuji; butuh API key sendiri)

Basis `https://www.googleapis.com/youtube/v3/`: `search`, `videos`,
`channels`, `channelSections`, `playlists`, `playlistItems`, `subscriptions`,
`activities`, `captions` (+`captions.download` OAuth), `comments`,
`commentThreads`, `videoCategories`, `i18nLanguages`, `i18nRegions`,
`members`/`membershipsLevels` (channel memberships), `superChatEvents`.
Tidak mencakup fitur khas YouTube Music (lirik, radio, charts, library musik,
riwayat dengar) — untuk itu hanya Innertube.

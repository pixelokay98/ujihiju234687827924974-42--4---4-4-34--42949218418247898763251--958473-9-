# YouTube Music — Peta Fitur & Dokumentasi Endpoint

Proyek dokumentasi mengikuti pola proyek Spotify (keputusan user 2026-12-03):
semua fitur yang bisa diakses **terpetakan jelas** + **satu sample respons nyata**
per fitur. Bukan crawl penuh.

- Tanggal audit: 2026-12-03
- Tidak ada konektor resmi YouTube Music di Muse. Permukaan utama adalah
  **Innertube**, API internal yang dipakai aplikasi web music.youtube.com
  (`POST https://music.youtube.com/youtubei/v1/<endpoint>?key=<kunci publik web>`,
  klien `WEB_REMIX` versi `1.20261130.07.00`). Kunci API dan versi klien dibaca
  dari konfigurasi halaman utama (publik, tertanam di HTML).
- Semua uji di bawah **anonim** (tanpa login), kecuali dinyatakan lain.
- Sample terpotong (maks 3 item per daftar): `data/samples/` — 23 file.
  Respons mentah utuh: `data/raw/`. Peta endpoint: `ENDPOINTS.md`.

## Ringkasan hasil uji

| Kelompok | Hasil |
|---|---|
| Search (semua + filter lagu/album/artis/video) | **OK-DATA** semua |
| Saran pencarian | **OK-DATA** |
| Browse: Beranda, Jelajahi, **Charts**, Rilis baru, Suasana & genre, Podcast | **OK-DATA** semua |
| Halaman artis / album / playlist | **OK-DATA** |
| Radio (automix) & "Berikutnya" | **OK-DATA** |
| **Lirik** | **OK-DATA** — teks lirik penuh, sumber LyricFind |
| Antrean (get_queue) | **OK-DATA** |
| Paginasi (continuation) | **OK** — terverifikasi |
| Player / streamingData | **TERKUNCI** — gerbang poToken/BotGuard; ditolak di 13 konteks klien, anonim maupun login (lihat catatan) |
| Unduh audio | **Tidak bisa dari lingkungan ini** — tertahan di gerbang player yang sama |
| Library / akun | **Sudah diuji login** — terbuka penuh, isinya kosong (riwayat, lagu disukai, library semua belum ada isi) |
| Gambar (thumbnail) | OK — URL publik `i.ytimg.com` di dalam data |

## 1. Pencarian

| Fitur | Endpoint | Status | Sample |
|---|---|---|---|
| Search semua | `search` {query} | OK-DATA (477 KB) | `search_all.json` |
| Search lagu | `search` {query, params=filter lagu} | OK-DATA | `search_songs.json` |
| Search album | `search` {query, params=filter album} | OK-DATA | `search_albums.json` |
| Search artis | `search` {query, params=filter artis} | OK-DATA | `search_artists.json` |
| Search video | `search` {query, params=filter video} | OK-DATA | `search_videos.json` |
| Saran pencarian | `music/get_search_suggestions` {input} | OK-DATA | `search_suggestions.json` |
| Halaman berikutnya | `search` {continuation} | OK-DATA | `search_continuation.json` |

## 2. Browse & discovery

| Fitur | browseId | Status | Sample |
|---|---|---|---|
| Beranda | `FEmusic_home` | OK-DATA | `browse_home.json` |
| Jelajahi | `FEmusic_explore` | OK-DATA (1,7 MB) | `browse_explore.json` |
| **Charts** | `FEmusic_charts` | OK-DATA (2,3 MB — daftar negara + tangga lagu) | `browse_charts.json` |
| Rilis baru | `FEmusic_new_releases` | OK-DATA | `browse_new_releases.json` |
| Suasana & genre | `FEmusic_moods_and_genres` | OK-DATA | `browse_moods_genres.json` |
| Podcast | `FEmusic_podcasts` | OK-DATA (3,7 MB) | `browse_podcasts.json` |
| Halaman album | `MPREb_...` | OK-DATA | `browse_album.json` |
| Halaman artis | `UC...` (channelId) | OK-DATA | `browse_artist.json` |
| Halaman playlist | `VLPL...` / `VLRD...` | OK-DATA | `browse_playlist.json` |
| Halaman genre/mood | `FEmusic_moods_and_genres` → sub-browseId per kategori | Terpetakan (rantai dari moods) | — |

Catatan kontras dengan Spotify: **charts di YouTube Music terbuka anonim**
(Spotify Charts terkunci total). Lirik juga terbuka anonim (di Spotify butuh
login).

## 3. Pemutaran

| Fitur | Endpoint | Status | Sample |
|---|---|---|---|
| Radio / automix | `next` {videoId, playlistId: RDAMVM<videoId>} | OK-DATA (1,3 MB) | `next_radio.json` |
| Berikutnya (up next) | `next` {videoId} | OK-DATA | `next_upnext.json` |
| Antrean | `music/get_queue` {videoIds[]} | OK-DATA | `get_queue.json` |
| Lirik | `browse` {browseId: MPLYt_...} (dari respons `next`) | OK-DATA — lirik penuh + kredit sumber | `browse_lyrics.json` |
| Player (metadata + stream) | `player` {videoId} | **TERKUNCI** — lihat bawah | `player.json` |
| Caption/subtitle | bagian dari respons `player` (captions.playerCaptionsTracklistRenderer) | Ikut terkunci bersama player | — |

### Gerbang player (tercatat apa adanya — SUDAH diuji anonim DAN login)

`player` dari lingkungan Muse ditolak di **13 konteks klien**: anonim —
WEB_REMIX `UNPLAYABLE` "The page needs to be reloaded", TVHTML5
`LOGIN_REQUIRED` (uji bot), WEB `UNPLAYABLE`, WEB_EMBEDDED_PLAYER `ERROR`
"This video is unavailable", TVHTML5_SIMPLY_EMBEDDED_PLAYER `ERROR`,
ANDROID/ANDROID_MUSIC/IOS_MUSIC HTTP 400 (termasuk dengan kunci API aplikasi
Android). **Dengan login** (uji 2026-12-03 malam): WEB_REMIX, WEB, dan
TVHTML5 semuanya `UNPLAYABLE` "The page needs to be reloaded" (login lolos
uji bot TVHTML5, tetapi gerbang berikutnya tetap menutup), ANDROID_MUSIC dan
IOS_MUSIC tetap HTTP 400.

Kesimpulan: gerbangnya adalah lapisan **poToken/BotGuard** Google (token
bukti-integritas yang hanya bisa dibuat JavaScript resmi di browser
sungguhan), bukan login dan bukan per-klien — keluarga tembok yang sama
dengan Spotify Charts. Metadata dan semua permukaan browse/search/lirik
tidak terpengaruh; hanya data stream.

Konsekuensi: **unduh audio TIDAK bisa dari lingkungan ini**, anonim maupun
login. Berbeda dari Spotify, stream YouTube pada dasarnya tidak di-DRM
(format audio itag 140/251 dst.; sebagian URL langsung, sebagian perlu
penyelesaian *signature cipher*) — tetapi rantai itu berhenti di gerbang
player di atas sebelum format apa pun diterbitkan.

**Audit kedua (2026-12-03 malam, atas permintaan user)** menutup jalur sisa:
halaman watch music.youtube.com dan halaman embed youtube.com sama-sama
memuat (98–158 KB) tetapi **tidak menyematkan streamingData sama sekali**;
klien ANDROID_VR dan VISIONOS membalas `LOGIN_REQUIRED` "Sign in to confirm
you're not a bot" (putusan bot eksplisit terhadap IP lingkungan ini); video
kedua yang berbeda tetap `UNPLAYABLE`. Total 15 konteks klien + 2 jalur
embed + login — semua tertutup. Yang bisa mengubah keadaan hanya konteks
jaringan/browser pengguna sendiri, bukan variasi permintaan dari sini.

## 4. Akun (SUDAH diuji dengan login, 2026-12-03 malam)

Autentikasi terbukti: cookie Google → header `Authorization: SAPISIDHASH ...`
(diturunkan dari `SAPISID`) + `X-Goog-AuthUser: 0`. Akun yang terbaca:
channel **"Reupload Content" (@ReuploadContent01)**. Sample versi login di
`data/samples_loggedin/`, mentah di `data/raw_loggedin/`.

| Fitur | Endpoint/browseId | Hasil |
|---|---|---|
| Menu akun | `account/account_menu` | **OK-DATA** — versi login (nama channel, "Upload music", "History", "Switch account", ...) |
| Library | `FEmusic_library_landing` | **OK tapi kosong** — "No content yet"; sub-id terpetakan: `FEmusic_liked_albums`, `FEmusic_liked_playlists`, `FEmusic_liked_videos`, `FEmusic_library_corpus_track_artists`, `FEmusic_library_user_profile_channels_list`, `FEmusic_library_non_music_audio_list` |
| Lagu disukai | `VLLM` | **OK tapi kosong** — "Nothing saved yet", 0 lagu |
| Riwayat | `FEmusic_history` | **OK tapi kosong** — "Once you listen to something it will show up here" |
| browseId tebakan `FEmusic_library_songs/albums/artists` | `browse` | HTTP 400 — ID itu tidak ada; yang benar keluarga `FEmusic_liked_*` di atas |
| Suka / batal suka | `like/like`, `like/removelike` | Operasi tulis; tidak dieksekusi |
| Langganan artis | `subscription/subscribe` | Operasi tulis; tidak dieksekusi |

Cookie dipakai sekali jalan lewat stdin dan **tidak disimpan** (pola yang
sama seperti sp_dc di proyek Spotify).

## 5. API resmi (YouTube Data API v3) — terpetakan, tidak diuji live

Tidak ada konektor; pemakaian butuh API key Google Cloud milik sendiri
(+ OAuth untuk data pengguna). Permukaannya umum-YouTube, **bukan** khas
YouTube Music: `search.list`, `videos.list`, `channels.list`,
`playlists`/`playlistItems`, `subscriptions`, `activities`, `captions`
(unduh caption butuh OAuth), `comments`. Fitur khas YTM (lirik, radio,
charts musik, library musik) **tidak punya padanan** di API resmi — Innertube
adalah satu-satunya permukaan untuk itu. Rincian di `ENDPOINTS.md`.

## 6. Premium

Harga YouTube Premium/Music Premium tidak diekspos Innertube; sumbernya
halaman publik youtube.com/premium per negara (pola yang sama seperti panen
harga Spotify). Belum dipanen — bisa dikerjakan bila diminta.

## Skrip

- `ytm.py` — klien Innertube minimal (konfigurasi dibaca dari halaman utama;
  memakai curl karena urllib timeout dari lingkungan ini)
- `probe_search.py` / `probe_search.sh` — probe awal
- `harvest.py`, `harvest2.py`, `harvest3.py` — audit per fitur + sample
- `player_clients.py`, `player_clients2.py` — uji player lintas konteks klien

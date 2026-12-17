# AnimeLovers V3 — Peta Host & Endpoint

Dipetakan 2026-12-09 dari bedah statis APK 1.3.1 (versionCode 58) dan
probe live ke backend produksi. Setiap entri ditandai buktinya:

- ✅ = diverifikasi dengan request nyata dari proyek ini (2026-12-09)
- 🔍 = terbaca dari APK (string `libapp.so`, manifest, `resources.arsc`)
- 📄 = dari dokumentasi pihak ketiga (sniffing
  `data/raw/thirdparty_sniff_api_docs.md` repo
  `tiyanzxbellas/animelovers3-sniff`, dan gist klien API baru
  `ayashiiiyo/322eda586fc5f8b28067b33f023758bc` untuk aplikasi
  1.3.5) — sebagian sudah dicek ulang ✅

Batasan: hanya endpoint katalog/konten publik yang diuji. Tidak ada
akun dibuat, tidak ada login, permukaan chat/Family/member tidak
diakses isinya.

## 1. Terverifikasi live — API katalog `apps.animekita.org` ✅

Basis: `https://apps.animekita.org/api/v1.1.9` — aplikasi Flutter
mengirim `User-Agent: Dart/3.1 (dart:io)`; respons JSON (kadang
gzip). Tanpa header khusus pun endpoint menjawab, tetapi scraper
proyek ini meniru header aplikasi. Basis versi `v1.1.8` juga hidup
✅; dokumen pihak ketiga menyebut `v1.0.0` dan `v1.1.0` setara 📄.

| Endpoint | Parameter | Respons (terverifikasi) | Sampel |
|---|---|---|---|
| `GET /baruupload.php` | `page` (bawaan 1) | Array 25 item/halaman: `id, url (slug), judul, cover, lastch, lastup` | `data/samples/baruupload_page1.json` |
| `GET /anime-list.php` | — | Objek 27 grup huruf (`#`, `A`–`Z`) berisi **total 4.818 judul**: `id, judul, url, cover` (±901 KB) | `data/samples/anime_list_sample.json`; mentah `data/raw/api_anime_list.json` |
| `GET /jadwal.php` | — | `data`: 7 hari (Minggu–Sabtu), total 51 anime terjadwal saat probe | `data/samples/jadwal.json` |
| `GET /genrelist.php` | — | `data[0]`: `jumlah: 37` + daftar genre (`genre_name, id, link, image_link`); tautan genre menunjuk struktur `otakudesu.lol/genres/...` | `data/samples/genrelist.json` |
| `GET /genreseries.php` | `url=<genre>/`, `page` | Array 25 item/halaman: `link, anime_name, thumb, episode` | `data/samples/genreseries_action_page1.json` |
| `GET /movie.php` | — | Array 20 film: `url, judul, cover` | `data/samples/movie.json` |
| `GET /search.php` | `keyword` | `data[0]`: `jumlah` + `result[]` (uji "naruto": 9 hasil) | `data/samples/search_naruto.json` |
| `GET /series.php` | `url=<slug>` | `data[0]`: metadata lengkap (`judul, type, status, rating, published, author, genre[], sinopsis`) + `chapter[]` berisi `id, ch, url (kode episode), date` | `data/samples/series_detail.json` |
| `GET /chapter.php` | `url=<kode episode>`, `reso` (320p/480p/720p/1080p/4K) | `data[0]`: `episode_id, likeCount, dislikeCount, reso[], stream[]` — stream berisi tautan MP4 langsung & cermin (lihat host stream) | `data/samples/chapter_episode.json` |
| `GET /model/report/laporanOtomatis.php` | — (endpoint laporan otomatis) | HTTP 200, JSON `{status, message}` — endpoint tulis/laporan; keberadaannya dicatat, tidak dipakai | — |

Genre yang dikenal (37) 📄✅: action, adventure, comedy, demons,
drama, ecchi, fantasy, game, harem, historical, horror, josei, magic,
martial-arts, mecha, military, music, mystery, psychological, parody,
police, romance, samurai, school, sci-fi, seinen, shoujo, shoujo-ai,
shounen, slice-of-life, sports, space, super-power, supernatural,
thriller, vampire, yaoi, yuri.

## 2. Terverifikasi live — API baru `api.animeverse.id/api/v1` ✅

Basis: `https://api.animeverse.id/api/v1`. API ini ditemukan dari
gist pihak ketiga 📄 (klien untuk aplikasi 1.3.5, diuji penulisnya
2026-12-01), lalu **seluruh endpoint katalog di bawah dicek ulang
live dari proyek ini pada 2026-12-09** ✅ dengan limit kecil
(`limit=5`, jeda 1,3 detik). Tanpa akun dan tanpa login.

### Protokol sesi terenkripsi (anonim) ✅

- Request data tanpa sesi dibalas **HTTP 428**
  `ENC_SESSION_REQUIRED` ✅ (terverifikasi live).
- Sesi dibuat anonim lewat `POST /auth/handshake` dengan header
  `X-Enc-Ver: 2`; body adalah ciphertext format CryptoJS
  (`Salted__`, AES-256-CBC passphrase) berisi public key X25519
  klien. Respons (terenkripsi sama) berisi `session_id`,
  `server_public_key`, `expires_in`, `expires_at`, `version` ✅.
- Kunci sesi diturunkan dengan HKDF-SHA256 dari shared secret
  X25519 (salt = public key klien + server). Request berikutnya
  memakai header `X-Enc-Ver: 3` dan `X-Enc-Session: <session_id>`;
  body request/respons AES-256-CBC mode passphrase CryptoJS ✅.
- Masa berlaku sesi terverifikasi ±24 jam dari `expires_at` ✅.
- Passphrase awal protokol adalah konstanta klien dari aplikasi;
  keberadaannya dicatat, **nilainya tidak ditulis di repo ini**.
- Envelope sukses: `{success, message, data, timestamp}` (sebagian
  daftar berpaginasi menambah `meta: {page, page_size, total_pages,
  total_items}`); envelope gagal:
  `{success: false, error: {code, message, details}, timestamp}` ✅.

### Endpoint katalog

| Endpoint | Parameter | Respons (terverifikasi 2026-12-09) | Sampel |
|---|---|---|---|
| `POST /auth/handshake` | header `X-Enc-Ver: 2`, body terenkripsi | 200, `session_id` + `server_public_key`, sesi ±24 jam | — |
| `GET /series/trending` | `page, limit` | 200, array series kaya field (`id, url, judul, cover, studio, sinopsis, score, type, status, rilis, genre[], total_episode, rank, watchers, views, …`) | `data/samples/api_v1_trending.json` |
| `GET /series/ongoing` | `page, limit` | 200, array ringkas (`id, url, judul, cover, last_ch, last_up`) + `meta` (total 286 item saat probe) | `data/samples/api_v1_ongoing.json` |
| `GET /series/movie` | `page, limit` | 200, array ringkas sama seperti ongoing + `meta` | `data/samples/api_v1_movie.json` |
| `GET /series/recommendation` | `page, limit` | 200, array series kaya field (termasuk `titleAlt, titleSynonyms, trailer` pada sebagian item) | `data/samples/api_v1_recommendation.json` |
| `GET /home-banners` | — | 200, array banner (2 item saat probe: `id, title, placement, series_id, media_type, media_url, poster_url, link, audience, starts_at, ends_at`) | `data/samples/api_v1_home_banners.json` |
| `GET /series` | `search, genre, type, status, studio, sort, page, limit` | 200 untuk semua filter yang diuji (`search=naruto`, `genre=Action`, `type=Movie`, `status=Ongoing`, `studio=MAPPA`, `sort=asc`); array series + `meta` | `data/samples/api_v1_series_search.json` |
| `GET /anime-list` | — | 200, seluruh katalog dalam satu respons: **4.815 judul** (`id, url, judul, cover`) saat probe — selisih 3 dari 4.818 di API lama, katalog berubah antarwaktu | `data/samples/api_v1_anime_list.json` |
| `GET /series/{id atau slug}` | — | 200, detail series (`… genre[], total_episode, episodes[], related[]`); sampel uji 170 episode | `data/samples/api_v1_series_detail.json` |
| `GET /episodes` | `series_id` | 200, array episode (`id, series_id, episode, url, reso, reso_label, stream[], thumbnail, title, time`); `stream[]` per resolusi berisi `video_data[]` (`provide, reso, data, size`) — nilai tautan tersimpan apa adanya di sampel | `data/samples/api_v1_episodes.json` |
| `GET /episodes/lookup` | `url=<kode episode>` | 200, metadata satu episode tanpa `stream` (`episode, id, series, series_id, thumbnail, title, url`) | `data/samples/api_v1_episodes_lookup.json` |

### Batasan terverifikasi

- `sort` hanya menerima `asc`/`desc`; nilai lain (`sort=score`)
  dibalas **HTTP 400** `BAD_REQUEST` "Invalid sort parameter" ✅.
- Route `/series/<apa pun>` bersifat catch-all: slug yang tidak ada
  tetap dibalas 200 dengan objek series (bukan 404), jadi bentuk
  respons kosong bukan penanda endpoint valid ✅.
- Jadwal tayang tidak punya endpoint terpisah di API baru 📄;
  data ongoing tersedia lewat `/series/ongoing` (API lama punya
  `jadwal.php`).
- Daftar genre bawaan aplikasi disebut 48 genre di gist 📄,
  sedangkan `genrelist.php` API lama mengembalikan 37 genre ✅.
  Angka 48 belum terverifikasi dari endpoint (API baru tidak
  mengekspos daftar genre); perbedaan ini dicatat apa adanya —
  kemungkinan daftar genre aplikasi lebih baru daripada taksonomi
  API lama.
- Sampel `api_v1_*.json` disimpan apa adanya sesuai aturan sampel
  baru: diambil ulang utuh pada 2026-12-09 (daftar satu halaman
  penuh `limit=100`; katalog, detail series, dan episode lengkap;
  nilai tautan stream apa adanya tanpa penyamaran); tidak ada
  video diunduh.

## 3. Terverifikasi live — host pendukung

| Host/path | Bukti | Catatan |
|---|---|---|
| `GET https://api.animeverse.id/assets/rank_frames/manifest.json` | ✅ 🔍 | Manifest bingkai peringkat (LEGEND, MYTHIC, SSR, SS, S, …) berisi nama berkas WebP + ukuran + sha256; basis `https://api.animeverse.id/assets/rank_frames/` |
| `GET https://go.animeverse.id/series.php?...` | ✅ 🔍 | Host deep link berbagi (terdaftar di manifest: scheme https, host `go.animeverse.id`, pathPrefix `/series.php`). Menjawab 200 dengan teks "Series dengan ID = 0 tidak ditemukan." untuk parameter `url=` maupun `id=` yang dicoba — skema parameter persisnya tidak terkonfirmasi dari luar |

## 4. Ditemukan di APK, belum teruji 🔍

| Host/path | Sumber di APK | Dugaan fungsi |
|---|---|---|
| `https://api.animeverse.id` (basis) | String `libapp.so` | Basis API baru — jalur katalognya kini terpetakan dan terverifikasi live, lihat bagian 2 (`/api/v1`); jalur sosial/rank lain mungkin masih dirangkai dinamis di kode Dart |
| `model/leaderboard.php`, `eventKontribusiReward.php` | Fragmen string `libapp.so` | Leaderboard & reward kontribusi; diuji di bawah `/api/v1.1.9/` dan di akar `api.animeverse.id` → 404/503, basis persisnya belum ketemu |
| `profile.php` | Fragmen string `libapp.so` | Profil pengguna — permukaan member, sengaja tidak diuji |
| `https://voice.animeverse.id/engine/` + `/engine/call.html` | String `libapp.so` | Halaman WebRTC untuk voice room & panggilan |
| `wss://voice.animeverse.id` | String `libapp.so` | WebSocket signaling voice/LIVE |
| `https://voice.animeverse.id/games/{gaple,ludo,onu,ulartangga,werewolf}/index.html` | String `libapp.so` | 5 game web untuk Family |
| `https://animekita.org/qris.php?code=` | String `libapp.so` | Pembayaran QRIS premium |
| `https://pay.animekita.org/` | 📄 dokumen sniffing | Halaman tarif premium (1 bln Rp8.000 … 12 bln Rp150.000 per dokumen pihak ketiga) |
| `https://otakudesu.lol/anime/`, `/genres/` | String `libapp.so` | Pola tautan sumber data (katalog bergaya Otakudesu) |

## 5. Host stream & aset (dari respons live) ✅

| Host | Peran |
|---|---|
| `s3.animeverse.id` | Penyimpanan MP4 episode, tautan langsung per resolusi (contoh terekam di `data/samples/chapter_episode.json`) |
| `pixeldrain.com/api/file/...` | Cermin unduh/stream per episode (kolom `provide` membedakan penyedia: 871 = S3 sendiri, 99 = Pixeldrain pada sampel) |
| `assets.animekita.org/cover/...` | Sampul series yang diunggah backend sendiri |
| `cdn.myanimelist.net`, `i0.wp.com/myanimelist.net` | Sampul dari MyAnimeList untuk sebagian besar katalog |

## 6. Butuh auth — dicatat, tidak diuji 🚫

Permukaan ini terlihat dari listing Play Store (changelog 1.3.5/1.3.6),
manifest, dan struktur paket Dart di APK. Semuanya berjalan di atas
**Firebase Auth + Firestore + FCM** (project `animelovers-v3`) dan
sengaja **tidak** diakses proyek ini:

- Login Google (Google Sign-In; plugin `firebase_auth` 📄) & profil
  pengguna, username `@`, level/rank, bingkai avatar
- Chat pribadi (stiker buatan sendiri, kunci PIN, pesan suara, video
  note), chat global, dan **Chat Family**
- Story & LIVE (filter wajah, gift, voice room, panggilan —
  `VoiceRoomService` + `CallFcmService`/`CallFcmReceiver` di manifest)
- Komentar episode, like/dislike (tulis), bookmark/subscribe/playlist,
  riwayat tonton (baca untuk publik hanya hitungan like/dislike yang
  ikut terbaca di `chapter.php`)
- Premium/VIP: Play Billing (`com.android.vending.BILLING`) + QRIS

Konfigurasi Firebase publik dari `resources.arsc` (tersimpan di
`data/raw/firebase_config.json`): project `animelovers-v3`, app id
`1:437467247983:android:822a80415a268cf34b249a`, sender
`437467247983`, bucket `animelovers-v3.appspot.com`. Tidak ada
`firebase_database_url` tertanam (tidak memakai Realtime Database).

## 7. SDK & komponen pihak ketiga (dari manifest/DEX) 🔍

| Komponen | Bukti |
|---|---|
| Google AdMob | Meta-data `com.google.android.gms.ads.APPLICATION_ID = ca-app-pub-4601885102785377~2448459192`; activity/service AdMob; host `googleads.g.doubleclick.net`, `fundingchoicesmessages.google.com` (UMP) |
| Unity Ads | `com.unity3d.services.ads.*` activities + `AdsSdkInitializer`; host `gateway.unityads.unity3d.com` |
| OM SDK (verifikasi iklan) | `assets/ad-viewer/omid-session-client-v1.js`, `omsdk-v1.js` |
| Firebase Analytics & FCM | Plugin FlutterFire di manifest; host `app-measurement.com`, `firebaseinstallations.googleapis.com`; `firebase_analytics_collection_enabled=false` & messaging auto-init nonaktif secara bawaan |
| Google Play Billing 8.0.0 | Meta-data billingclient + `ProxyBillingActivity` |
| ExoPlayer / Media3 | String DASH/HLS/TTML di DEX (`dashif.org`, `aomedia.org`) |
| AppLovin, ironSource | Masing-masing 1 sebutan di DEX — kemungkinan referensi adapter mediasi, **belum** terkonfirmasi terintegrasi |

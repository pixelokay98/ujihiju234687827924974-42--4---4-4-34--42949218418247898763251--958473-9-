# AnimeLovers V3 — Dokumentasi Permukaan Data

Proyek audit permukaan data **AnimeLovers V3 - Nonton Anime**
(`com.aniverseid.animelovers`, developer **Aniverse ID** / AniVerseID),
dibuat 2026-12-09 mengikuti pola proyek audit aplikasi sebelumnya
(Alight Motion, GetContact). Aplikasi ini aplikasi streaming anime
subtitle Indonesia berbasis **Flutter** dengan backend campuran:
API PHP klasik untuk katalog, **Firebase** untuk akun dan fitur sosial,
dan host terpisah untuk voice/LIVE.

**Batasan audit:** tanpa akun, tanpa login, tanpa melewati autentikasi.
Yang diuji hanya permukaan publik katalog/konten. Fitur member — chat
pribadi, Family, story, LIVE, voice room — hanya dicatat keberadaannya
dari listing Play Store, manifest, dan struktur aplikasi; isinya tidak
diuji dan tidak diakses.

## Identitas aplikasi

| Aspek | Nilai |
|---|---|
| Nama | AnimeLovers V3 - Nonton Anime |
| Package | `com.aniverseid.animelovers` |
| Versi di Play Store (2026-12-09) | **1.3.6** (versionCode 67), diperbarui 3 Des 2026 |
| Versi APK yang dibedah | **1.3.1** (versionCode 58), minSdk 24, targetSdk 36 |
| Rating Play | 4,6 dari ±210 ribu penilaian; 1 jt+ unduhan |
| Developer | Aniverse ID (kontak publik Play: Hidayati sofia, Malang, Jawa Timur; email animeloversidv2@gmail.com) |
| Situs | `animekita.org` (kebijakan privasi di `animekita.org/privacy.html`), `animelovers.id` |
| Sertifikat penanda | SHA-1 `59:6D:CE:DC:33:E7:24:F5:F4:90:7D:C9:61:3E:93:38:88:14:FA:47` (sama di semua mirror) |

## Sumber APK

Mirror besar tidak terjangkau dari server ini (APKPure/APKCombo/
Uptodown/APKMirror/APKFab: koneksi diputus atau 403/410 — pola blokir
IP yang sama seperti Jikan/Komiku). Yang berhasil:

| Berkas | Sumber | Ukuran | SHA-256 |
|---|---|---|---|
| `apk/animelovers_v3_13636.xapk` | 13636.com (`download.13636.com/download/and/2590/` → CDN `down.7huang.org`), berkas aslinya bundel APKPure | 35.485.235 byte | `507ca5fcfe5efc724563d9f18b761025da831f9061191ae7281ba6ac6eabb4fb` |

XAPK berisi APK dasar (9,5 MB) + split `config.arm64_v8a` (25,8 MB,
berisi `libapp.so` Flutter) + split densitas/bahasa. Manifest APK
membawa cap distribusi Play (`com.android.stamp.source =
https://play.google.com/store`), jadi ini build Play asli yang
dibungkus ulang mirror. Versi 1.3.6 belum berhasil diunduh dari mirror
mana pun per 2026-12-09 (APKCube & Aptoide memajang 1.3.6 tetapi berkas
binernya tidak terjangkau dari server ini); bedah statis memakai 1.3.1
dan seluruh endpoint katalog di bawah diverifikasi live terhadap
backend produksi yang sama.

## Arsitektur backend (ringkas)

| Lapisan | Host | Fungsi |
|---|---|---|
| Katalog anime | `apps.animekita.org/api/v1.1.9` (PHP) | Daftar/search/detail/episode/sumber stream — **publik tanpa auth** |
| Aset sampul | `assets.animekita.org`, `cdn.myanimelist.net` | Gambar cover |
| Stream video | `s3.animeverse.id` (MP4 langsung), `pixeldrain.com` (cermin) | Sumber video per episode dari `chapter.php` |
| API baru | `api.animeverse.id/api/v1` | Katalog/detail/episode/stream dengan sesi terenkripsi anonim — **terverifikasi live 2026-12-09** (lihat ENDPOINTS.md bagian 2); aset rank frame juga di host ini |
| Voice & LIVE | `voice.animeverse.id` (`/engine/call.html`, `wss://`) + game Family (gaple, ludo, onu, ular tangga, werewolf) | WebRTC untuk voice room/LIVE — permukaan member, tidak diuji |
| Deep link | `go.animeverse.id/series.php` | Tautan berbagi series (terdaftar di manifest) |
| Pembayaran | `pay.animekita.org`, `animekita.org/qris.php?code=`, Google Play Billing 8.0.0 | Premium (QRIS, Alfamart, Play Billing terlihat dari aset & manifest) |
| Akun & sosial | Firebase project **`animelovers-v3`** | Auth, Firestore, FCM, Storage (`animelovers-v3.appspot.com`), Analytics |

Konfigurasi Firebase publik bawaan APK (terekstrak dari
`resources.arsc`, tersimpan utuh di `data/raw/firebase_config.json`):
project `animelovers-v3`, app id `1:437467247983:android:822a80415a268cf34b249a`,
sender `437467247983`, bucket `animelovers-v3.appspot.com`, API key
klien `AIzaSyAa8NV8-OkyaUrj7JcfUhvRb72y1hf6kio`. Tidak ada URL
Realtime Database yang tertanam; data sosial berjalan di Firestore
(sesuai dokumentasi sniffing pihak ketiga; registrar FlutterFire yang
terlihat di manifest: Core, Analytics, Messaging, Installations,
ditambah komponen Google Sign-In).

SDK pihak ketiga yang terkonfirmasi dari manifest/DEX: **Google
AdMob** (app id `ca-app-pub-4601885102785377~2448459192`, + UMP
consent), **Unity Ads** (activity & inisialisasi di manifest), Google
Play Billing, Google Sign-In, ExoPlayer/Media3 (DASH/HLS), OM SDK
untuk verifikasi iklan (`assets/ad-viewer/`). Nama AppLovin dan
ironSource muncul masing-masing sekali di DEX — indikasi referensi
adapter mediasi, bukan integrasi yang terkonfirmasi.

## Isi

| Berkas | Isi |
|---|---|
| `ENDPOINTS.md` | Peta endpoint per host, dikelompokkan: terverifikasi live / ditemukan di APK belum teruji / butuh auth |
| `apk/animelovers_v3_13636.xapk` | XAPK 1.3.1 sumber bedah statis |
| `probe_api.py`, `probe_api2.py`, `probe_fragments.py` | Skrip probe live (katalog, versi API, fragmen path) |
| `animelovers_scraper.py` | Scraper katalog resumable (dedupe per slug/episode, jeda 1,1 dtk, berhenti bila 429) |
| `data/raw/` | Respons mentah probe, `manifest_parsed.txt` (hasil parse AndroidManifest), `firebase_config.json`, dokumen API sniffing pihak ketiga |
| `data/samples/` | Sampel JSON per endpoint (10 berkas API lama + 10 berkas `api_v1_*` API baru; berkas `api_v1_*` disimpan apa adanya tanpa potongan dan tanpa penyamaran, diambil ulang utuh 2026-12-09) |
| `data/catalog.jsonl` | **4.818 judul** katalog (satu baris per judul) — hasil fase katalog scraper |
| `data/series_details.jsonl` | Detail series hasil run bukti scraper (3 judul) |

## Status (2026-12-09)

| Permukaan | Status | Hasil verifikasi |
|---|---|---|
| API katalog `apps.animekita.org/api/v1.1.9` | ✅ Terbuka penuh | 9/9 endpoint hidup (HTTP 200, JSON); total katalog **4.818 judul** dari `anime-list.php`; basis versi `v1.1.8` juga hidup |
| Detail & episode | ✅ Terbuka | `series.php` memberi metadata + daftar episode; sampel 8 series: 1–52 episode per judul |
| Sumber stream | ✅ Terbuka | `chapter.php` memberi tautan MP4 langsung `s3.animeverse.id` + cermin Pixeldrain, plus hitungan like/dislike |
| `api.animeverse.id/api/v1` | ✅ Terbuka (sesi anonim) | Handshake X25519+HKDF lalu 11 endpoint katalog/detail/episode terverifikasi live 2026-12-09; katalog 4.815 judul dari `anime-list`; tanpa sesi dibalas 428 |
| `voice.animeverse.id` | 📄 Tercatat | Engine panggilan + 5 game Family terlihat di APK; permukaan member, tidak diuji |
| `go.animeverse.id` | ⚠️ Terbatas | Host deep link hidup; skema parameter persisnya tidak terkonfirmasi dari luar |
| Firebase (Auth/Firestore/chat) | 🚫 Di luar cakupan | Hanya konfigurasi publik yang dicatat; tidak ada akun dibuat, tidak ada data member diakses |
| APK 1.3.6 | ❌ Belum terunduh | Semua jalur mirror untuk versi terbaru gagal dari server ini; bedah memakai 1.3.1 |

## Panen katalog (belum diluncurkan penuh)

`animelovers_scraper.py` sudah terbukti jalan: fase katalog menulis
4.818 judul dan fase detail resumable (3 judul pada run bukti).
Estimasi panen penuh pada jeda 1,1 detik:

- Katalog + detail semua series: 4.818 request ≈ **±2 jam**
- Ditambah sumber stream per episode: total episode diperkirakan
  ±50–100 ribu (sampel kecil: rata-rata ±14–22 episode/judul) ≈
  **±1 hari** — fase ini opsional lewat `--with-chapters`

Menunggu keputusan user untuk meluncurkan panen penuh.

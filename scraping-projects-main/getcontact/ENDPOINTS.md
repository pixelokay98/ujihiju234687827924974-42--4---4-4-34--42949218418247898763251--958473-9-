# GetContact — Peta Host & Endpoint

Dipetakan 2026-12-05. GetContact tidak punya API publik terdokumentasi;
permukaannya terbagi antara situs web (PHP + satu aplikasi Next.js),
panel pendamping, dan API aplikasi mobile terenkripsi. Setiap entri
ditandai jenis buktinya:

- ✅ = diverifikasi dengan request nyata dari proyek ini (2026-12-05)
- 🔍 = terbaca dari bundle/halaman produksi resmi GetContact
- 📄 = dari tulisan reverse-engineering publik (DeepWiki atas
  `giienew/getcontact-api-client` & `kovinevmv/getcontact`; tinjauan
  keamanan GitHub `xdreizein666/getcontact-cli` #2) — tidak dibuktikan
  sendiri oleh proyek ini

Catatan probe lengkap per host tersimpan di `data/raw/host_probes.json`.

## Situs resmi — `getcontact.com` ✅

Basis: `https://getcontact.com`, nginx + aplikasi PHP (cookie sesi
bergaya PHP), aset statis dari CDN `https://web.cdngtc.com`. 25 locale
di awalan path (`/en/`, `/id/`, `/tr/`, …); halaman bahasa Inggris:

| Path | Isi |
|---|---|
| `GET /` | Beranda produk (sample: `data/raw/homepage.html`) |
| `GET /{locale}/features` | Fitur: identifikasi penelepon, blokir spam, tag |
| `GET /{locale}/premium` / `premium.getcontact.com` | Premium & tarif (lihat di bawah) |
| `GET /number-lookup` | Aplikasi web Number Lookup (bagian berikutnya) |
| `GET /{locale}/manage` | Kelola profil privasi: visibilitas nomor, penghapusan data (sample: `data/raw/manage.html`) |
| `GET /{locale}/send-report` | Formulir laporan masalah/nomor |
| `GET /{locale}/stories` | Testimoni "Success Stories" |
| `GET /{locale}/about`, `/{locale}/contact` | Perusahaan (Getverify LDA) & kontak |
| `GET /{locale}/privacy-overview`, `/privacy`, `/{locale}/terms`, `/{locale}/purchases-policy` | Dokumen legal |
| `GET /web/popup-store?store=android\|ios\|huawei` | Popup unduh aplikasi |

Tautan keluar penting dari beranda: aplikasi Android
`app.source.getcontact` (Play), iOS id `1010631459`, Huawei AppGallery
C101040735, **eSIM** (`esim.io`), blog (`blog.getcontact.com` → 302 ke
`/en/` ✅), FAQ (`getcontact.faq.desk360.com` ✅ 200, platform Desk360),
dukungan (`support.getcontact.com`).

## Help center — `support.getcontact.com` ✅

| Path | Hasil |
|---|---|
| `GET /` | 302 → `/hc` (help center bergaya Zendesk) |
| `GET /api/v2/help_center/categories.json` | 301 — bukan JSON terbuka seperti Zendesk standar dari lingkungan ini; tidak diteruskan lebih jauh |

## Number Lookup web — `getcontact.com/number-lookup` ✅🔍

Aplikasi Next.js (Turbopack) yang di-mount di jalur `/number-lookup`
situs utama; chunk JS dilayani dari CDN khusus
`https://lkp-cdn.getcontact.com/_next/static/chunks/*` ✅.

Konfigurasi produksi yang terbaca dari bundle 🔍:

- `NEXT_PUBLIC_API_BASE_URL = https://lookupapi.getcontact.com/`
- `NEXT_PUBLIC_APP_URL = https://getcontact.com/number-lookup`
- Nama aplikasi: "Getcontact Web"; locale default `en`, negara default `US`
- Analitik internal: `POST /api/json-event` (pada origin aplikasi lookup)

Host terkait:

| Host/path | Hasil |
|---|---|
| `GET https://lookup.getcontact.com/` | 301 → `https://getcontact.com/number-lookup/` (alias lama) ✅ |
| `GET https://lookupapi.getcontact.com/` | 403 nginx polos untuk klien tanpa konteks ✅ |
| `GET /number-lookup/{locale}/p/{nomor}` | Halaman hasil per nomor; untuk nomor user sendiri: GET langsung → 404 shell, render browser → semua nilai ter-blur ✅ |

Konstruksi lookup (terbaca dari 19 chunk produksi di
`data/raw/lookup_chunks/`; ringkasan `data/raw/web_lookup_api_findings.json`) 🔍✅:

- Formulir memakai hook `usePhoneSearch`: validasi libphonenumber →
  normalisasi E.164 → `phoneToUrlSlug(e) = "/p/" + e.replace(/^\+/, "")`
  → `router.push()`. **Tidak ada panggilan API dari formulir** — murni
  navigasi ke `/{locale}/p/{digit}`.
- Rute hasil adalah App Router `[locale]/p/[phoneNumber]`; datanya
  dimuat dari `NEXT_PUBLIC_API_BASE_URL` (`lookupapi.getcontact.com`)
  oleh komponen server/chunk khusus halaman hasil yang **tidak ada di
  bundle landing** — path persis request-nya tidak terbit di kode publik.
- Bundle memuat `NEXT_PUBLIC_TURNSTILE_SITE_KEY`
  (`0x4AAAAAADRwj-…`, Cloudflare Turnstile) 🔍 — captcha adalah bagian
  alur web.
- Percobaan eksekusi untuk nomor user sendiri ✅: GET biasa → **404**
  (shell error 84.876 byte); GET RSC prefetch → 200 hanya kerangka
  rute; GET RSC navigasi penuh → 500; render browser nyata → halaman
  tampil tetapi **seluruh nilai ter-blur** di balik gerbang unduh
  aplikasi (sample `data/samples/web_lookup_own_number.json`).
- Analitik first-party halaman: `POST /api/json-event` (origin yang
  sama, form-urlencoded) 🔍.

## Panel web — `web.getcontact.com` ✅

| Path | Hasil |
|---|---|
| `GET /` | 200 — halaman pairing "Getcontact Web" (sample: `data/raw/web_panel.html`) |
| `GET /en/` | 302 → `/` |

Mekanik sesi: pairing **kode QR** dari aplikasi mobile (aplikasi →
Settings → Getcontact Web → pindai), syarat aplikasi Android ≥ 4.3.0 /
iOS ≥ 3.0.4 (tertulis di halamannya). Tidak ada login kata sandi/OTP di
web; tanpa pairing tidak ada endpoint data yang terekspos ke proyek ini.

## Premium — `premium.getcontact.com` ✅

| Path | Isi |
|---|---|
| `GET /en/` | Landing Premium + paket & tarif (sample: `data/raw/premium_en.html`, ringkasan `data/samples/premium_plans.json`) |
| `POST /track-event` | Endpoint analitik first-party (tertulis di JS halaman: `location.host + '/track-event'`) 🔍 |
| Login web | Tautan "Getcontact Login" untuk mengelola langganan (dari halaman yang sama) |

Harga terpublikasi saat audit (USD, halaman EN): Starter $6,99/minggu;
$7,99/bulan; tahunan $5,59/bulan (total $67,12). Tarif kuota: Tariff 1
(100 pencarian + 10 lihat-tag) $15,80/bln; Tariff 2 (200 + 20)
$28,70/bln; Tariff 3 mulai 300 pencarian/bln.

## API aplikasi mobile — `pbssrv-centralevents.com` ✅📄

Host API aplikasi Android/iOS — kini **terbukti langsung** oleh proyek
ini sebagai basis API yang hidup (registrasi + sesi berjalan di sini);
data registri domain dari tinjauan keamanan publik 📄 (Google Cloud,
terdaftar 2018-12-08 via GoDaddy, NS AWS Route53, sertifikat wildcard
Google Trust Services). Awalan versi yang berjalan: `/v2.8`.

### Verifikasi proyek ini (tanpa kredensial) ✅

| Request | Hasil |
|---|---|
| `GET /` | 403 — `{"meta":{"requestId":"dshv-REQ-…","httpStatusCode":403,"errorMessage":"Authentication failed.","errorCode":"403001"}}` |
| `POST /v2.8/search`, body `{}` | 403 — envelope yang sama (sample: `data/raw/pbssrv_search_unauth.json`) |

Artinya: gerbang autentikasi menjawab dalam JSON plaintext (meta tidak
dienkripsi); tidak ada data aplikasi apa pun yang bisa diambil tanpa
kredensial per-instalasi.

### Mekanik — TERBUKTI dengan klien yang jalan ✅

Implementasi acuan: gist publik yang disediakan user (oleh
*ayashiiiyo*), disimpan sebagai `getcontact.mjs` di proyek ini.

- **Enkripsi**: body request & respons = JSON terenkripsi
  **AES-256-ECB** (kunci = `finalKey` sesi, hex 64 karakter),
  di-Base64-kan dalam amplop `{"data": "…"}`.
- **Header wajib**: `x-token`, `x-client-device-id`, `x-req-timestamp`,
  `x-encrypted: 1`, `x-os`, `x-app-version`, `x-lang`, `x-country-code`,
  dan `x-req-signature` = Base64(HMAC-SHA256(kunci HMAC bawaan
  aplikasi, `"{timestamp}-{body-plaintext}"`)).
- **Asal kredensial (jalur programatis, terbukti)**: `POST
  /v2.8/register` dengan `peerKey` Diffie-Hellman (p = 900719898367,
  g = 7) → 201 `{token, serverKey}`; `finalKey` = SHA-256(rahasia
  bersama DH). Kepemilikan nomor dibuktikan lewat **VerifyKit**
  (`api.verifykit.com` `/v2.0/init|country|start|check`, amplop
  terenkripsi yang sama): server menerbitkan tautan wa.me ke nomor
  WhatsApp resmi GetContact berisi kode; pemilik nomor mengirim pesan
  itu, lalu `POST /v2.8/verifykit-result` mengesahkan sesi. (Jalur
  aplikasi resmi menerbitkan kredensial yang sama di perangkat setelah
  verifikasi nomor di dalam aplikasi 📄.)
- **Kode error**: `403001` autentikasi gagal ✅, **`404003` "Page not
  found"** untuk path tak dikenal (dengan sesi valid) ✅, `403003`
  kuota habis 📄, `403004` captcha (dijawab via `/v2.8/verify-code`) 📄,
  `403024` token belum terverifikasi 📄, `403025` sesi kedaluwarsa 📄.

### Endpoint terverifikasi dengan sesi user sendiri ✅

Semua `POST`, payload standar memuat `token`; target lookup satu-satunya
nomor user sendiri.

| Path | Payload kunci | Hasil |
|---|---|---|
| `/v2.8/register` | `peerKey`, data perangkat | 201: `token` + `serverKey` |
| `/v2.8/init-basic`, `/ad-settings`, `/init-intro`, `/country`, `/validation-start` | data perangkat / `token` | Rangkaian inisialisasi pasca-registrasi, semua menjawab |
| `/v2.8/verifykit-result` | `sessionId`, `token` | `validationDate` — sesi sah |
| `/v2.8/search` | `phoneNumber`, `countryCode`, `source` | Result RAW 57 field: profil ringkas, `spamInfo.degree`, komentar, `subscriptionInfo`, dll. Untuk nomor sendiri: `spamInfo = {type: null, degree: "none"}`, komentar 0, `searchedHimself: true`. `source` `search`/`profile` identik selain stempel waktu `t` |
| `/v2.8/number-detail` | `phoneNumber`, `countryCode`, `source` | `tags` (64, dengan hitungan), `deletedTags`, `subscriptionInfo`. `source: "profile"` → tag bertanda `removable: true, askReason: true`; `source: "search"` → `false` |
| `/v2.8/subscription` | `token` | `subscriptionInfo`: tier gratis, kuota search 200 (sisa 200 — lookup nomor sendiri tak memotong kuota), numberDetail 0/0, `renewDate` 2026-12-31 |
| `/v2.8/profile` | `token` | **Ditemukan proyek ini.** Profil akun sendiri utuh (nama, email, foto, `tagCount`, `commentCount`, `opaqueId`) + blok `settings` lengkap + `premiumType: "free"` — sample `data/samples/profile_own_account.json` |
| `/v2.8/spam-info` | `token`, `phoneNumber`, `countryCode` | **Ditemukan proyek ini.** Statistik spam agregat negara akun (ID): `spamCountFor24Hour` "64,425", `dailyCallSpam` "95,437", `allTimesCallSpam` "1,769,026,025", `cleared: false` — sample `data/samples/spam_info_own_number.json` |

### Probe kandidat lain (read-only, sesi valid) ✅

30 path kandidat diprobe via `probe.mjs` (hasil mentah
`data/raw/probe_*.json`, ringkasan `data/raw/probe_summary.json`):

- **404 `404003` "Page not found" (27)**: `my-profile`, `account`,
  `user`, `user-info`, `get-profile`, `profile-info`, `my-tags`,
  `tags`, `tag-list`, `my-tag-list`, `number-info`,
  `number-statistics`, `report-count`, `search-count`, `spam-score`,
  `settings`, `devices`, `sessions`, `device-list`, `premium`,
  `subscription-detail`, `products`, `tag-views`, `profile-views`,
  `who-searched`, `search-history`, `getcontact-web`.
- **200 text/html (1)**: `/v2.8/statistics` — membalas halaman HTML
  situs GetContact (fallback web host, dicek mentah via
  `check_statistics.mjs`); **bukan** route API.
- Statistik per nomor ala halaman web (jumlah pencarian, laporan
  pengguna, total panggilan, region) tidak disajikan endpoint API mana
  pun yang terjangkau: `search` hanya memberi derajat spam.

## Host `api.getcontact.com` ✅

Semua path yang dicoba (`/`, `/v1`, `/api`, `/swagger`, `/health`)
membalas **403 seragam** dari lingkungan ini — konsisten dengan gerbang
WAF/CDN; menurut tulisan RE publik host ini bukan basis API aplikasi
(yang benar `pbssrv-centralevents.com`).

## Subdomain lain yang diprobe ✅

Tidak terhubung/tidak ada dari lingkungan ini: `app.`, `panel.`,
`business.`, `developer.`, `developers.`, `portal.`, `help.`,
`verify.` — mendukung temuan negatif bahwa **tidak ada portal
developer/bisnis publik**.

## Store ✅

| Permukaan | Endpoint | Hasil |
|---|---|---|
| App Store | `GET https://itunes.apple.com/lookup?id=1010631459&country=us` | 200 — JSON lengkap (sample utuh `data/raw/itunes_lookup_us.json`): v8.12.0, rating 4,3841 (61.906, US), seller GETVERIFY LDA, bundle `com.kontakt.getcontact`, rilis pertama 2016-04-06, gratis + IAP |
| Google Play | `GET https://play.google.com/store/apps/details?id=app.source.getcontact&hl=en&gl=US` | 200 — listing (sample `data/raw/play_listing.html`): developer "GETVERIFY, LDA (ZONA FRANCA DA MADEIRA)", diperbarui 14 Okt 2026, ada iklan + IAP; skor/unduhan/versi tidak terekstrak andal dari payload di lingkungan ini |

## Yang TIDAK ada (terverifikasi negatif)

- API developer/bisnis resmi berdokumentasi publik (portal, kunci API,
  atau halaman harga B2B) — tidak ditemukan di situs resmi maupun
  pencarian web; produk "bisnis" GetContact hanyalah tampilan nomor
  bisnis terverifikasi di dalam aplikasi konsumen.
- Login web berbasis kata sandi/OTP — panel web hanya pairing QR.
- Data lookup web yang terbaca dari luar aplikasi — halaman hasil
  terproteksi bot/Turnstile untuk klien non-browser dan nilainya
  ter-blur bahkan saat dirender browser; path request `lookupapi`
  persisnya tidak terbit di bundle publik.
- Data aplikasi tanpa kredensial sesi — gerbang `403001` terverifikasi
  menutup semua jalur anonim di API aplikasi; kredensial hanya lahir
  dari registrasi + verifikasi kepemilikan nomor.
- Statistik spam per nomor via API — tidak ada; API hanya memberi
  derajat spam per nomor (`search`) dan agregat negara (`spam-info`).
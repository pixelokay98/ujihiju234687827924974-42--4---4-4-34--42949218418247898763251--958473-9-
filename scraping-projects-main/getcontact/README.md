# GetContact — Dokumentasi Permukaan Data & API

Proyek dokumentasi **GetContact** (aplikasi identifikasi penelepon &
pemblokir spam oleh **Getverify LDA**), dibuat 2026-12-05 mengikuti pola
proyek scraping sebelumnya: petakan semua permukaan data yang
terverifikasi, ambil sample yang bisa diambil **tanpa akun**, dan
dokumentasikan sisanya apa adanya.

Berbeda dengan MangaDex, GetContact adalah layanan **berbasis akun nomor
HP**: identitasnya nomor telepon yang diverifikasi, dan hampir semua
data (lookup nama, tag, skor spam) berada di balik API aplikasi mobile
yang terenkripsi. Proyek ini berjalan dua tahap:

1. **Audit tanpa akun** — permukaan publik dipetakan dan dinding
   autentikasi API aplikasi dibuktikan (403 `403001`).
2. **Penyelesaian dengan sesi user sendiri** — user menyediakan gist
   publik berisi implementasi klien API GetContact (oleh *ayashiiiyo*,
   gist GitHub publik) dan nomor HP miliknya sendiri. Klien itu
   mendaftarkan "perangkat" baru secara programatis, dan verifikasi
   kepemilikan nomor dilakukan user sendiri dengan mengirim pesan
   WhatsApp VerifyKit dari nomornya. Dengan sesi terverifikasi itu,
   semua permukaan data yang terjangkau dipetakan dan dieksekusi —
   **hanya untuk nomor user sendiri**. Kredensial sesi tersimpan lokal
   di `.session/` dan tidak pernah masuk dokumentasi/sample.

## Legenda bukti

- ✅ **Terverifikasi request** — dibuktikan dengan panggilan nyata dari
  lingkungan proyek pada 2026-12-05.
- 🔍 **Inspeksi kode resmi** — terbaca dari bundle/halaman produksi milik
  GetContact sendiri.
- 📄 **Tulisan publik** — dari dokumentasi klien reverse-engineering
  publik (DeepWiki atas repo GitHub `giienew/getcontact-api-client` dan
  `kovinevmv/getcontact`, plus tinjauan keamanan di GitHub
  `xdreizein666/getcontact-cli` issue #2). Bukan dibuktikan sendiri.

## Isi

| Berkas | Isi |
|---|---|
| `ENDPOINTS.md` | Peta host + endpoint: situs, aplikasi web lookup, panel web, API aplikasi mobile, store |
| `getcontact.mjs` | Klien API (dari gist publik user, path sesi disesuaikan): registrasi DH, VerifyKit, `search`, `getTags`, `getQuota`, `gtcCall` |
| `run_auth.mjs` | CLI: `init` (registrasi + tautan verifikasi), `check` (konfirmasi), `lookup` (search + tag + kuota) |
| `probe.mjs` | Probe read-only 30 endpoint kandidat + panggilan RAW endpoint dikenal; hasil di `data/raw/probe_*.json` |
| `data/raw/` | HTML homepage/lookup/manage/premium/panel web, JSON lookup iTunes utuh, respons 403 tanpa-auth `pbssrv`, catatan probe semua host, 19 chunk JS Number Lookup + temuan API web, hasil probe endpoint |
| `data/samples/` | Versi ringkas: field iTunes, field Play listing, paket Premium/tarif, lookup web (ter-blur), lookup API nomor sendiri, profil akun, statistik spam, hasil search RAW |

## Peta permukaan — ringkasan status

| Permukaan | Status | Bukti |
|---|---|---|
| Situs resmi `getcontact.com` | ✅ Terbuka (konten publik) | Request langsung: 200, nginx + aplikasi PHP, 25 locale |
| Number Lookup web `getcontact.com/number-lookup` | ⚠️ Konstruksi terbaca; eksekusi data terhalang gerbang bot/Turnstile & nilai ter-blur | Form = navigasi murni ke `/{locale}/p/{nomor}` 🔍; GET langsung 404, render browser ter-blur ✅ |
| Panel web `web.getcontact.com` | 🔒 Pairing QR dari aplikasi | Halaman pairing terambil utuh; tanpa pairing tidak ada data ✅ |
| Premium `premium.getcontact.com` | ✅ Landing + tarif terbuka; langganan butuh login | Harga & kuota tarif terpublikasi ✅ |
| Help center `support.getcontact.com` + FAQ Desk360 | ✅ Halaman ada; API help-center tidak terbuka polos | 302 → `/hc`; API v2 → 301 ✅ |
| API aplikasi mobile `pbssrv-centralevents.com` | ✅ **Terbuka dengan sesi terverifikasi user sendiri** | Tanpa-auth: 403 `403001` ✅; dengan sesi: 12 path terbukti jalan, 30 kandidat diprobe (2 penemuan baru: `profile`, `spam-info`) ✅ |
| `api.getcontact.com` | 🔒 403 seragam dari lingkungan ini | Probe 5 path: semua 403 ✅ |
| API developer/bisnis resmi | ❌ **Tidak ditemukan** | Tidak ada portal developer, subdomain developer tidak ada, tidak ada tautan dokumentasi API di situs ✅ (negatif) |
| Google Play + App Store | ✅ Metadata publik | iTunes Lookup utuh; Play listing sebagian ✅ |

## Temuan per permukaan

### 1. Situs resmi

Halaman utama (165 KB) menautkan: `/en/features`, `/en/about`,
`/en/stories`, `/en/contact`, **`/en/manage`** (kelola profil privasi —
halaman untuk mengatur visibilitas nomor & penghapusan data),
`/en/send-report`, `/en/privacy-overview`, `/en/terms`, `/privacy`,
`/en/purchases-policy`, dan 25 locale. Produk sampingan yang dipromosikan:
**Getcontact eSIM** (tautan keluar ke esim.io) dan **Getcontact Web**.
Aset statis dari CDN `web.cdngtc.com`. ✅

### 2. Number Lookup (web)

Aplikasi Next.js terpisah di jalur `/number-lookup` (aset di
`lkp-cdn.getcontact.com`). Dari bundle produksinya terbaca konfigurasi:
`NEXT_PUBLIC_API_BASE_URL = https://lookupapi.getcontact.com/` dan nama
aplikasi "Getcontact Web" 🔍. Host `lookup.getcontact.com` adalah alias
lama → 301 ke `/number-lookup/` ✅.

Konstruksi lookup-nya kini terbaca penuh dari chunk produksi
(19 chunk di `data/raw/lookup_chunks/`, temuan dirangkum di
`data/raw/web_lookup_api_findings.json`) 🔍✅:

- Formulir pencarian (hook `usePhoneSearch`) **tidak memanggil API sama
  sekali**: nomor divalidasi (libphonenumber), dinormalisasi ke E.164,
  lalu `phoneToUrlSlug` membentuk `/p/{digit-tanpa-plus}` dan browser
  cukup *berpindah halaman* ke `/number-lookup/{locale}/p/{nomor}`.
- Data halaman hasil dimuat dari `lookupapi.getcontact.com` oleh
  komponen server/chunk khusus halaman hasil (tidak ada di bundle
  landing); path persisnya tidak terbit di kode publik.
- Halaman hasil **terproteksi untuk klien non-browser**: GET langsung
  (UA browser sekalipun) membalas shell error **404**, request RSC
  prefetch hanya memberi kerangka rute, dan bundle memuat kunci situs
  **Cloudflare Turnstile** (`NEXT_PUBLIC_TURNSTILE_SITE_KEY`) — ada
  captcha dalam alur web-nya ✅.
- Saat dirender browser nyata (satu-satunya eksekusi web proyek ini,
  untuk nomor user sendiri), **semua nilai detail tampil ter-blur** di
  balik gerbang "unduh aplikasi" — nama, tag, operator, statistik, semua
  tidak terbaca (sample `web_lookup_own_number.json`) ✅.

Kesimpulan: jalur web tidak menghasilkan data dari lingkungan ini;
jalur API aplikasi dengan sesi sendiri adalah satu-satunya jalur data
yang terbukti (bagian 6).

### 3. Getcontact Web (panel)

`web.getcontact.com` (judul "Getcontact Web") adalah panel pendamping
bergaya WhatsApp Web: halaman utamanya hanya instruksi membuka aplikasi
→ Settings → Getcontact Web → pindai QR di layar (syarat aplikasi
Android ≥ 4.3.0 / iOS ≥ 3.0.4) ✅. Tidak ada login kata sandi; sesi web
lahir dari pairing aplikasi. Tanpa pairing, **tidak ada data apa pun**
yang terekspos.

### 4. Premium & tarif (publik)

Dari `premium.getcontact.com/en/` ✅ (sample `premium_plans.json`):
paket Starter **$6,99/minggu**, **$7,99/bulan**, tahunan **$5,59/bulan**
(total $67,12) — fitur: bebas iklan, melihat siapa yang melihat tag-mu,
siapa yang mencari nomormu, mode privat, lencana Premium. Di atas itu ada
"Tariffs" berbasis kuota pencarian bulanan: Tariff 1 = 100 pencarian +
10 lihat-tag **$15,80/bln**, Tariff 2 = 200 + 20 **$28,70/bln**, Tariff 3
mulai 300 pencarian (teks lengkap di sample). Situs premium juga punya
login web untuk mengelola langganan.

### 5. Dukungan

`support.getcontact.com` me-redirect ke `/hc` (help center bergaya
Zendesk); jalur API v2 help-center-nya membalas 301 dari sini, bukan
JSON terbuka seperti Zendesk standar ✅. FAQ kedua dihosting di
`getcontact.faq.desk360.com` (platform Desk360, shell JS) ✅.

### 6. API aplikasi mobile — mekanik keamanan

Host API aplikasi **bukan** `api.getcontact.com`, melainkan
**`pbssrv-centralevents.com`** (Google Cloud; domain terdaftar 2018,
wildcard cert Google Trust Services — rincian dari tinjauan keamanan
publik 📄). Versi API berjalan di awalan path `/v2.8`.

Terverifikasi langsung oleh proyek ini ✅: `GET /` dan
`POST /v2.8/search` dengan body kosong, tanpa header apa pun, membalas
**HTTP 403** dengan envelope JSON *plaintext* (bagian meta tidak
dienkripsi):

```json
{"meta":{"requestId":"kqgm-REQ-…","httpStatusCode":403,
         "errorMessage":"Authentication failed.","errorCode":"403001"}}
```

#### Alur autentikasi — TERBUKTI end-to-end ✅

Implementasi klien berasal dari **gist publik yang disediakan user**
(oleh *ayashiiiyo*; berkas `getcontact.mjs` di proyek ini, path sesi
disesuaikan). Seluruh alur dijalankan nyata pada 2026-12-05 untuk nomor
user sendiri:

1. **Registrasi perangkat**: `POST /v2.8/register` (body plaintext,
   `x-encrypted: 0`) membawa `peerKey` Diffie-Hellman (p = 900719898367,
   g = 7) → server membalas **201** berisi `token` + `serverKey`.
   `finalKey` = SHA-256 dari rahasia bersama DH (string desimal).
2. **Inisialisasi**: `/v2.8/init-basic`, `/ad-settings`, `/init-intro`,
   `/country`, `/validation-start` — semua menjawab normal.
3. **Verifikasi kepemilikan nomor (VerifyKit)**: `api.verifykit.com`
   `/v2.0/init` → `/country` → `/start` menghasilkan **tautan WhatsApp**
   (wa.me ke nomor resmi GetContact dengan pesan berkode terisi
   otomatis). User mengirim pesan itu dari nomornya sendiri;
   `/v2.0/check` lalu memberi `sessionId`, dan
   `POST /v2.8/verifykit-result` mengesahkan sesi (`validationDate`).
   Tidak ada OTP SMS dan tidak ada login di aplikasi — verifikasinya
   murni pesan WhatsApp keluar.
4. **Sesi aktif**: kredensial (`token`, `finalKey`, `clientDeviceId`)
   tersimpan lokal di `.session/` (di luar dokumentasi & sample).

Mekanik setiap panggilan sesudahnya ✅: body = JSON terenkripsi
**AES-256-ECB** dengan `finalKey` sesi, di-Base64-kan sebagai
`{"data": "…"}`; header `x-token`, `x-client-device-id`,
`x-req-timestamp`, `x-encrypted: 1`, dan `x-req-signature` =
Base64(HMAC-SHA256(kunci HMAC bawaan aplikasi, `"{timestamp}-{body}"`)).
Respons terenkripsi dengan cara yang sama dan didekripsi klien.

#### Endpoint terverifikasi dengan sesi ✅

| Endpoint | Hasil untuk akun/nomor user |
|---|---|
| `POST /v2.8/search` | RAW 57 field result. Nomor sendiri: displayName terisi, `tagCount` 64, **`spamInfo.degree = "none"`** (tidak terflag spam), komentar 0, `searchedHimself: true`, `hasAccount: true`, `subscriptionInfo` tertanam. `source` `search` vs `profile` identik kecuali stempel waktu |
| `POST /v2.8/number-detail` | 64 tag lengkap dengan hitungan (sample `lookup_own_number_api.json`); `deletedTags` kosong. Perbedaan `source`: `profile` → tiap tag `removable: true, askReason: true`; `search` → keduanya `false` |
| `POST /v2.8/subscription` | Tier gratis: kuota search **200, sisa tetap 200** setelah semua lookup nomor sendiri (lookup nomor sendiri tidak memakan kuota); kuota numberDetail 0/0; reset **2026-12-31** |
| `POST /v2.8/profile` | **Baru ditemukan proyek ini.** Profil akun penuh: nama, email akun, foto profil, `tagCount`, `commentCount`, `opaqueId`, `premiumType: "free"`, plus seluruh blok `settings` (preferensi notifikasi & flag fitur) — sample `profile_own_account.json` (`desk360Key` di-redaksi) |
| `POST /v2.8/spam-info` | **Baru ditemukan proyek ini.** Statistik spam **level negara** (bukan per nomor): Indonesia — spam 24 jam **64.425**, panggilan spam harian **95.437**, total sepanjang waktu **1.769.026.025** — sample `spam_info_own_number.json` |

Field statistik per nomor yang disebut halaman web (JUMLAH PENCARIAN,
LAPORAN PENGGUNA, TOTAL PANGGILAN, REGION) **tidak muncul** di respons
API mana pun yang terjangkau sesi ini: `search` hanya memberi derajat
spam (`degree`), dan `spam-info` bersifat agregat negara. Kemungkinan
besar statistik per nomor itu memang hanya dirender server-side untuk
web (dan di-blur), bukan disajikan API aplikasi.

#### Probe endpoint kandidat (30 path, read-only) ✅

Selain dua penemuan di atas, 27 kandidat membalas seragam **HTTP 404,
errorCode `404003` "Page not found"** — sinyal tidak-ada yang bersih:
`my-profile`, `account`, `user`, `user-info`, `get-profile`,
`profile-info`, `my-tags`, `tags`, `tag-list`, `my-tag-list`,
`number-info`, `number-statistics`, `report-count`, `search-count`,
`spam-score`, `settings`, `devices`, `sessions`, `device-list`,
`premium`, `subscription-detail`, `products`, `tag-views`,
`profile-views`, `who-searched`, `search-history`, `getcontact-web`.
Satu pengecualian: `/v2.8/statistics` membalas **200 text/html** —
halaman situs GetContact (fallback web host), bukan route API.
Hasil mentah per endpoint: `data/raw/probe_*.json` + `probe_summary.json`.

Kode error yang kini terverifikasi: `403001` autentikasi gagal (tanpa
kredensial) ✅, `404003` path tidak ditemukan (dengan kredensial) ✅.
Dari dokumentasi klien 📄: `403003` kuota habis, `403004` captcha
(dijawab via `/v2.8/verify-code`), `403024` token belum terverifikasi,
`403025` sesi kedaluwarsa/`finalKey` tidak cocok.

### 7. API bisnis/developer resmi — tidak ada

Pencarian di situs resmi + web tidak menemukan portal developer, dokumen
API publik, atau produk API verifikasi dari GetContact ✅ (negatif):
subdomain `developer(s).getcontact.com` tidak ada, dan hasil pencarian
"verification API" mengarah ke perusahaan lain. Yang ada hanyalah
fitur *di dalam aplikasi*: nomor bisnis terverifikasi tampil dengan
detail bisnis pada kartu penelepon (blog resmi). Produk B2C lainnya:
Premium (di atas) dan eSIM.

### 8. Store

- **Apple** (✅ sample utuh `itunes_lookup_us.json`): "Getcontact: Spam
  Caller ID", seller **GETVERIFY LDA**, bundle `com.kontakt.getcontact`
  (dari data lookup), versi iOS **8.12.0** (rilis 2026-10-16 di lookup
  US), rating **4,3841** dari **61.906** penilaian (US), gratis + IAP,
  18 bahasa, pertama rilis 2016-04-06.
- **Google Play** (✅ `play_listing_fields.json`): paket
  `app.source.getcontact`, listing 200, developer tertera
  **"GETVERIFY, LDA (ZONA FRANCA DA MADEIRA)"** (Zona Franca Madeira,
  Portugal), "Updated on Oct 14, 2026", mengandung iklan + pembelian
  dalam aplikasi. Skor agregat/jumlah unduhan/versi Android **tidak
  terekstrak andal** dari payload HTML di lingkungan ini — pola yang
  sama seperti proyek Alight Motion.

## Status penyelesaian

Proyek ini **tuntas** untuk semua permukaan yang terjangkau secara sah:

- Permukaan publik: terpetakan dan tersample semua.
- API aplikasi: alur autentikasi terbukti end-to-end dan **seluruh
  endpoint yang bisa ditemukan dengan probing terkurasi sudah
  diputuskan statusnya** — 12 path jalan (register, 5 inisialisasi,
  verifykit-result, search, number-detail, subscription, profile,
  spam-info), 27 kandidat terbukti tidak ada (`404003`), 1 terbukti
  fallback web (`statistics`). Keluarga fitur yang path-nya tidak terbit di sumber
  mana pun dan tidak menanggapi tebakan terkurasi (kelola tag,
  siapa-melihat-saya, perangkat/sesi, pairing web via API) dicatat
  sebagai **tidak terjangkau**, bukan diklaim tidak ada di server.
- Lookup web: konstruksi terbaca penuh; eksekusi data terhalang gerbang
  bot/Turnstile dan nilai ter-blur — didokumentasikan sebagai dinding,
  dengan bukti percobaannya.
- Sesi di `.session/` tetap aktif untuk pemakaian user sendiri
  (kuota search 200/bulan); tidak ada langkah lanjutan yang menunggu
  kecuali user meminta lookup lain atas nomornya sendiri.

## Rate limit & etika

- Semua panggilan berjalan <2 req/detik; total panggilan proyek ini
  kecil (inventaris situs + probe host + sample store + ±50 panggilan
  API bersesi).
- **Satu-satunya nomor yang pernah dikirim ke endpoint lookup adalah
  nomor user sendiri** (web maupun API). Tidak ada lookup nomor pihak
  ketiga, dalam jumlah berapa pun.
- Semua probe bersesi bersifat **read-only**: tidak ada unggah kontak,
  edit tag, laporan spam, atau mutasi data crowdsourced apa pun.
  (Respons `number-detail` source `profile` memang menandai tag nomor
  sendiri sebagai `removable` — tidak ada yang dihapus.)
- Kredensial sesi (`token`, `finalKey`, `clientDeviceId`) hanya ada di
  `.session/`; tidak disalin ke dokumentasi/sample (sample probe lolos
  redaksi otomatis untuk nilai-nilai itu), dan tidak dibagikan ke pihak
  ketiga. `desk360Key` pada sample profil ikut di-redaksi.

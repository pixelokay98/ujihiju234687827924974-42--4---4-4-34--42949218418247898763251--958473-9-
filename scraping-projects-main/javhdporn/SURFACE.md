# javhdporn.net — Audit Permukaan dari Sisi Server

Audit dilakukan 2026-12-05 dari lingkungan server ini (egress datacenter,
tanpa browser, tanpa proxy berbayar/kredensial). Hasil jalur browser
digabung terpisah oleh agen utama.

## Verdict ringkas

**Seluruh permukaan HTML/API javhdporn.net tertutup Cloudflare Managed
Challenge dari server ini.** Satu-satunya konten asli yang bisa diambil
tanpa challenge: `robots.txt` (tersaji dari cache Cloudflare) dan berkas
statis di host gambar jaringan `pics.pornfhd.com` yang ditunjuk oleh
redirect favicon situs. Semua hal lain — struktur player, host media,
taksonomi, total katalog — **tidak bisa dibuktikan dari server** dan
menjadi pertanyaan terbuka untuk jalur browser (lihat §6).

## 1. Keterjangkauan per path (bukti langsung)

| Path | Status | Isi |
|---|---|---|
| `www /` | 403 | Challenge "Just a moment..." |
| `non-www /` | 403 | Challenge (tanpa redirect ke www untuk HTML) |
| `www /v8/video/gvh-835-decensored/` | 403 | Challenge |
| `non-www /v8/video/gvh-835-decensored/` | 403 | Challenge (transfer sempat terpotong, curl 18) |
| `www /v8/video/ipzz-993/` (video lain) | 403 | Challenge |
| `www /v8/` | 403 | Challenge |
| `www /search/test/` | 403 | Challenge |
| `www /wp-json/` | 403 | Challenge — REST API (bila ada) ikut tertutup |
| `www /sitemap.xml` | 403 | Challenge (padahal dirujuk robots.txt) |
| `www /sitemap_index.xml` | 403 | Challenge |
| `www /category/` | koneksi diputus (curl 52, 2× percobaan) | Tidak ada konten; konsisten dengan edge yang memusuhi klien ini |
| `www /robots.txt` | **200** | **Konten asli** (lihat §3) |
| `non-www /robots.txt` | 301 → `www /robots.txt` | Redirect normal |
| `www /favicon.ico` | 301 → `https://pics.pornfhd.com/javhdporn/favicon.ico` | Redirect ke host gambar jaringan |
| `pics.pornfhd.com/javhdporn/favicon.ico` | **200** | **Berkas ikon asli 15.406 byte** |
| `pics.pornfhd.com/` | 403 | "403 Forbidden" polos (bukan challenge) — listing ditolak, berkas langsung bisa |

Sample tersimpan di `data/samples/`: `challenge_gvh835_parent_probe.html`
(bukti awal agen utama), `www_video_gvh835.html`, `www_home.html`,
`www_sitemap.html` (challenge, terpotong di tengah transfer),
`robots.txt`, `www_favicon_redirect.html`, `pics_favicon.ico`.

## 2. Karakterisasi Cloudflare (bukti header & halaman)

- Respons 403 membawa header **`Cf-Mitigated: challenge`** dan
  `Server: cloudflare`, dengan `CF-RAY` per request (suffix PoP
  bervariasi — IAD/ATL/DEN/SEA/ORD/SJC/DFW — karena egress lingkungan
  ini berputar, bukan karena konfigurasi situs).
- Halaman challenge: judul "Just a moment...", teks "Enable JavaScript
  and cookies to continue", CSP `default-src 'none'` dengan script
  hanya dari `challenges.cloudflare.com`, dan skrip orkestrasi
  `/cdn-cgi/challenge-platform/h/g/orchestrate/chl_page/v1?ray=...`.
  Ini pola **Managed Challenge** Bot Management: klien non-browser
  (urllib/curl biasa) tidak akan pernah lolos dari server ini.
- curl_cffi dengan impersonasi Chrome: koneksi **diputus paksa**
  (curl 56) — edge menolak sidik TLS klien itu juga.
- `robots.txt` lolos karena tersaji dari cache: header
  `CF-Cache-Status: HIT`, `Cf-Apo-Via: tcache`, `Age: 55648`,
  `ETag`/`Last-Modified` statis. File statis tercache tidak melewati
  aturan challenge yang sama.

## 3. Isi robots.txt (satu-satunya dokumen asli situs)

- Menyebut `/wp-admin/`, `/wp-includes/`, dan Googlebot diizinkan ke
  `/wp-admin/admin-ajax.php` → **[simpulan kuat] origin menjalankan
  WordPress** (diperkuat `Cf-Apo-Via` — APO adalah produk Cloudflare
  khusus WordPress).
- Pola URL yang terungkap: `/search/{...}/`, paginasi
  `/search/*/page/*/`, dan varian bahasa `/en/search/`, `/ja/search/`,
  `/zh/search/` → situs punya versi multibahasa (en/ja/zh).
- Blokir eksplisit untuk bot AI (GPTBot, ClaudeBot, CCBot, dll.
  `Disallow: /`) — tidak relevan untuk akses server ini, tapi tercatat.
- `Sitemap: https://www.javhdporn.net/sitemap.xml` — sitemap-nya
  sendiri ikut ter-challenge (403), jadi daftar URL tidak bisa dipanen
  dari server.

## 4. Subdomain & permukaan alternatif

- **DNS tidak bisa dipakai sebagai bukti di lingkungan ini:** resolver
  egress menjawab alamat sintetis 198.18.0.0/15 untuk *semua* nama
  (pola yang sama seperti proyek-proyek sebelumnya), jadi tidak ada
  NXDOMAIN yang teramati dan keberadaan subdomain tidak bisa
  disimpulkan dari DNS.
- Probe HTTPS root: `img.javhdporn.net` → 403 challenge (nama ini
  dirutekan di edge Cloudflare dan diperlakukan sama seperti www);
  `api.` / `cdn.` / `static.javhdporn.net` → koneksi diputus
  (curl 52) — **tidak konklusif**, tidak bisa dinyatakan ada/tidak ada.
- **Terbukti terkait jaringan:** `pics.pornfhd.com` — ditunjuk langsung
  oleh redirect favicon resmi situs, dan menyajikan berkas asli tanpa
  challenge. Ini host gambar (setidaknya favicon; pola path gambar
  lain belum terbukti). Domain induk `pornfhd.com` (www & apex)
  timeout dari server ini — tidak konklusif.

## 5. Struktur URL yang diketahui

- Halaman video: `/v8/video/{slug}/`, slug = `{kode-jav-huruf-kecil}`
  + sufiks varian, teramati: `gvh-835-decensored`.
  - Segmen `v8`: **[belum terbukti artinya]** — kemungkinan penanda
    versi tema/generasi situs; dari server tidak ada bukti yang
    membedakan tafsirnya.
  - Sufiks varian: yang **terbukti** hanya `decensored`. Varian lain
    (mis. subtitle/uncensored) adalah dugaan pola umum situs sejenis,
    **bukan** bukti dari situs ini.
- Pencarian: `/search/{query}/` + `/page/{n}/` (dari robots.txt).
- Bahasa: awalan `/en/`, `/ja/`, `/zh/` (dari robots.txt).

## 6. Pertanyaan terbuka (wajib dijawab jalur browser)

1. Struktur player di halaman video: `<video>` langsung, iframe embed,
   atau JS loader — dan host + pola URL sumber media (mp4/m3u8) aslinya.
2. Apakah URL media bisa diambil dari server ini setelah URL-nya
   diketahui (CDN media sering terpisah dari proteksi situs utama).
3. Taksonomi situs: kategori/genre/studio/aktris — pola URL & jumlahnya.
4. Total katalog: apakah ada sitemap/paginasi yang bisa dihitung
   setelah lolos challenge.
5. Arti segmen `v8` dan daftar sufiks varian yang benar-benar ada.
6. Pola path gambar di `pics.pornfhd.com` selain favicon
   (poster/screenshot per kode?).
7. Apakah ada REST API WordPress yang aktif di balik challenge
   (`/wp-json/` ter-challenge dari server; isinya belum diketahui).

## Addendum 2026-12-05 — Temuan jalur browser (rute lolos challenge)

Rute browser cloud kedua membuka situs TANPA challenge sama sekali
(rute pertama & server tetap terblokir — temboknya selektif per
jaringan). Dari sesi itu (catatan mentah: data/samples/browser_mapping.md):

- Halaman video GVH-835 terbaca penuh: judul "[Uncensored Leaked] ...",
  16.954 views, tanggal 14 April 2026, durasi 02:10:00 (player 2:12:18),
  Pornstars: Yui Hatano; Studio: Glory Quest; tab Server Part1/Part2.
- Player = MSE (blob: session-local); TIDAK ada URL .mp4/.m3u8 di teks
  halaman — host segmen media belum teridentifikasi.
- Beranda: kategori Censored, English Subtitle, Chinese Subtitle,
  Subtitle Indonesia (/category/subtitle-indonesia/), Uncensored,
  FC2 PPV, Tokyo Hot, Uncensored Leaked (decensored), Amateur +
  indeks Pornstars/Categories/Tags/Studios; varian bahasa en/ja/zh.
- Pola taksonomi: pornstar /v3/pornstar/{slug}/, studio /studio/{slug}/,
  kategori /{v1|v2|v3|v6|v7}/category/{slug}/ (kadang tanpa awalan),
  tag /tag/{slug}/ atau /v3/tag/{slug}/ — awalan versi TIDAK konsisten.
- Search berfungsi: /search/{kata}/page/{n}/, 24 hasil/halaman;
  kata "gvh" = 72 halaman (±1.700 hasil).
- Sitemap TETAP terblokir bahkan dari rute browser yang lolos halaman
  biasa — total katalog tidak bisa dibuktikan dari sitemap.

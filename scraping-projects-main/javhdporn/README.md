# javhdporn — Audit Permukaan

Audit dilakukan 2026-12-05. Peta lengkap di `SURFACE.md` (sisi server)
+ addendum jalur browser; berkas ini ringkasan + panduan pakainya.

## Ringkasan verdict

javhdporn.net (streaming JAV, jaringan pornfhd) memasang **Cloudflare
Managed Challenge** yang menutup hampir semua jalur dari lingkungan
ini — tapi temboknya **selektif per jaringan**: satu rute browser cloud
membuka situs tanpa challenge sama sekali, sementara server dan rute
browser lain terblokir total. Origin-nya WordPress (dari robots.txt),
tapi `/wp-json/` tidak terjangkau dari sini, jadi tidak ada API yang
bisa dipakai — permukaan datanya adalah HTML halamannya sendiri,
hanya bisa dibaca lewat klien sekelas browser yang lolos.

## Yang menjawab dari server (hanya dua)

- `GET /robots.txt` — 200 dari cache Cloudflare: menyebut wp-admin/
  wp-includes/admin-ajax.php (origin WordPress), pola
  `/search/{q}/page/{n}/`, varian bahasa `/en/ /ja/ /zh/`, dan
  `Sitemap: /sitemap.xml`.
- Host gambar jaringan `pics.pornfhd.com` — berkas langsung bisa
  (favicon terbukti 200); root-nya 403 polos.
- Sisanya (/, halaman video, kategori, /wp-json/, sitemap): 403
  challenge dengan header `Cf-Mitigated: challenge`, atau koneksi
  diputus. Bukti tersimpan sebagai sample.

## Yang terbaca dari jalur browser (terverifikasi)

- **Halaman video** `/v8/video/{kode}-{varian}/`: judul, views,
  tanggal, durasi, pornstars, studio, tab server Part1/Part2.
  Contoh terverifikasi penuh: GVH-835 (Yui Hatano, Glory Quest).
- **Player = MSE (blob)** — tidak ada URL .mp4/.m3u8 di halaman;
  host segmen medianya belum teridentifikasi.
- **Kategori utama:** Censored, English Subtitle, Chinese Subtitle,
  **Subtitle Indonesia** (`/category/subtitle-indonesia/`),
  Uncensored, FC2 PPV, Tokyo Hot, Uncensored Leaked/Decensored,
  Amateur; indeks Pornstars/Categories/Tags/Studios.
- **Pola URL taksonomi:** pornstar `/v3/pornstar/{slug}/`, studio
  `/studio/{slug}/`, kategori `/{v1|v2|v3|v6|v7}/category/{slug}/`
  (kadang tanpa awalan versi), tag `/tag/{slug}/` atau
  `/v3/tag/{slug}/` — awalan versi **tidak konsisten**, ikuti tautan
  dari halaman, jangan menyusun URL dari pola.
- **Pencarian berfungsi:** `/search/{kata}/page/{n}/`, 24 hasil per
  halaman (kata "gvh": 72 halaman, ±1.700 hasil).

## Yang tidak terbukti (jujur)

- **Total katalog** — sitemap terblokir dari semua rute yang dicoba
  (termasuk rute browser yang lolos halaman biasa); tidak ada angka
  yang bisa dipertanggungjawabkan.
- Isi `/wp-json/` (origin WP, tapi tertutup challenge dari sini).
- Host/URL segmen streaming player MSE.
- Arti segmen `v8` dan daftar lengkap sufiks varian video
  (yang terbukti baru `decensored`).

## Panduan Pakai Cepat (untuk proyek berikutnya)

1. **Jangan mulai dari server** — semua path penting ter-challenge;
   yang terbuka hanya robots.txt (cache) dan host gambar
   `pics.pornfhd.com`. Akses baca harus lewat browser/klien yang
   lolos Managed Challenge, dan keberhasilannya tergantung jaringan.
2. **Enumerasi** — telusuri kategori dari beranda + paginasi
   `/page/{n}/`; pencarian per prefix kode (`/search/gvh/`) efektif
   untuk keluarga kode tertentu (24 hasil/halaman).
3. **Metadata video** — parse HTML halaman video (judul, views,
   tanggal, durasi, pornstar, studio, tags) — polanya terlihat di
   sample catatan browser.
4. **Gambar** — poster/thumbnail dilayani jaringan `pics.pornfhd.com`
   (pola path persisnya belum dipetakan).

## Sample

Di `data/samples/`: halaman challenge (bukti blokir), robots.txt
(dua varian), redirect favicon, catatan pemetaan browser
(`browser_mapping.md`). Berkas `pics_favicon.ico` (biner) hanya
tersimpan lokal, tidak ikut ke repo Git.

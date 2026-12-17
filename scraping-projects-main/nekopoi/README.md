# Nekopoi — Audit Permukaan Data

Audit dilakukan 2026-12-05 dari lingkungan server ini, tanpa akun/cookie.
Peta teknis lengkap + pola parsing persis ada di `SURFACE.md`; berkas ini
ringkasan + panduan pakainya.

## Ringkasan verdict

Nekopoi (nekopoi.care, "AV Hentai Subtitle Indonesia") adalah WordPress
dengan **dua lapisan data**:

1. **WP REST standar** (`/wp-json/wp/v2/`) — terbuka: posts 9.558,
   pages 10, media 13.608, search berfungsi. Tapi `content.rendered`
   post hanya berisi blok info teks — **tidak ada** stream, unduhan,
   atau gambar di dalamnya.
2. **API kustom plugin** — di sinilah data sebenarnya. Namespace-nya
   berupa string acak yang tercantum terbuka di indeks `/wp-json/`:
   `/wp-json/F2fLJczDN8brzwYZ10yLkHopWiajORxHM7teaUIuJK3rAYx3RNAu44AXcTM7b191lMNRuNSDMg9sswLfIHH1Mb/api/`
   Semua GET, tanpa auth, selalu 200. **Namespace ini bisa berubah**
   (string acak) — selalu baca dari indeks `/wp-json/` dulu.

## Model data (penting)

- **WP post = satu episode/video.** Seri **bukan** WP post: metadata
  seri hanya ada di API kustom `/series?id=` (info_meta lengkap:
  aliases, status, tayang, produser, genre, durasi, skor + daftar
  episode). ID seri dan ID post berbagi ruang nomor yang sama.
- **Total seri tidak diekspos endpoint mana pun** — hanya bisa dihitung
  dengan menelusuri `/post2` per post dan mengumpulkan `series.id`
  unik. `/alllist` ada tapi parameter efektifnya belum terkonfirmasi.
- Kategori hanya 7: Hentai 2.887, 3D Hentai 2.564, JAV 2.295,
  2D Animation 2.042, JAV Cosplay 292, JAV Subtitle Indonesia 115,
  Info 21. Tags 496 istilah; "genre" resmi situs = 78 genre kurasi
  dari API kustom `/genres` (term_id identik dengan tags WP).

## Isi API kustom (terverifikasi)

- `/all` — enumerasi katalog penuh: 200 post/halaman × 48 halaman
  (= 9.558), jalur sensus termurah.
- `/post2?id=` — bentuk terlengkap per post: stream + daftar unduh
  terstruktur. `/post?id=` versi ringkasnya (stream string tunggal).
- `/series?id=` — metadata seri + episode-episodenya.
- `/search?q=` — pencarian (parameternya `q`; `search=`/`keyword=`
  diabaikan).
- `/recent` — carousel 10 seri + post tergrup per kategori.
- `/genres` — 78 genre kanonik. `/comingsoon` — jadwal rilis (string
  HTML).

## Streaming & unduh

- Streaming: embed `playmogo.com/e/{id}`.
- Unduh: terstruktur per resolusi (360/480/720/1080), tiap resolusi
  5 host bernama — Mp4Upload, Pixeldrain, GoFile, Buzz, Mirror —
  semuanya dibungkus shortlink `ouo.io` (URL asli di balik redirect).
- Gambar: API kustom memakai host mirror
  `p.3z094n2681i06q8k14w31cu4q80d5p.com` untuk path
  `/wp-content/uploads/` yang sama dengan media WP.

## Ditutup / kosong

Settings & users/me & menus 401; komentar total **0** situs-wide
(comment_status post = closed); `/sitemap.xml` 404. Users publik
mengekspos 2 akun penulis.

## Panduan Pakai Cepat (untuk proyek berikutnya)

1. **Temukan namespace API kustom** — `GET /wp-json/`, cari route
   berawalan acak berakhiran `/api/...`; jangan hardcode string-nya.
2. **Sensus katalog** — paginasi `/all` (200/hal, 48 hal) untuk semua
   ID post; atau WP REST `/wp/v2/posts?per_page=100` (X-WP-Total).
3. **Detail per video** — `/post2?id=` (stream + unduh terstruktur,
   tanpa parsing HTML). Blok info teks (genre/produser/durasi/ukuran
   per resolusi) bila perlu di-parse dari `content.rendered` WP —
   polanya stabil sejak 2016, didokumentasikan di SURFACE.md §4.
4. **Seri** — dari tiap post, ambil `series.id`, lalu `/series?id=`
   untuk metadata + daftar episode; total seri = hitungan unik crawl.
5. **Genre** — pakai daftar kanonik `/genres` (78), bukan 496 tags.
6. **Etika** — audit berjalan pada jeda ±1,2 detik tanpa satu pun 429.

## Sample

44 berkas di `data/samples/`: indeks WP + types + taxonomies, sample
post lintas era, respons semua endpoint API kustom terverifikasi,
daftar kategori/tags/genre, dan bukti endpoint tertutup.

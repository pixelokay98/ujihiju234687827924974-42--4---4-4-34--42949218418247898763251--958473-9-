# SURFACE.md — Peta Permukaan Data JavSubID (javsubid.asia)

Audit: 2026-12-05, dari server ini, tanpa akun/cookie. Semua angka dari
panggilan nyata; sample mentah di `data/samples/` (28 berkas). Jeda audit
±1 detik/request; tidak ada 429/403 yang ditemui di domain utama.

## 0. Verdict ringkas

JavSubID adalah WordPress (tema bernama **themevideo**) dengan **dua
lapisan data**, dan berbeda dari Nekopoi di satu hal penting:
**`content.rendered` WP praktis kosong** — hanya paragraf sinopsis
(kadang kosong sama sekali), tanpa blok info, tanpa iframe, tanpa link.
Semua metadata video disimpan tema di post-meta (tidak diekspos
`wp/v2`) dan disajikan utuh oleh **API kustom tema `themevideo/v1`**:
kode JAV, label, aktris, studio, seri, genre, tanggal rilis, durasi,
views, stream, download, trailer, screenshot — semua terstruktur JSON.
**Tidak ada parsing HTML yang diperlukan untuk data video.**

Sensus termurah: `GET /wp-json/themevideo/v1/videos?per_page=100`
→ 61 halaman × 100 item, tiap item sudah memuat hampir semua field
(kecuali `synopsis`, `raw_content`, `screenshots`, `gallery`,
`related` yang hanya ada di endpoint detail).

## 1. Indeks `/wp-json/`

- 200, name `JavSubID`, **243 routes**.
- Namespace: `wp/v2` (116), `rankmath/v1` (67, SEO — mayoritas admin),
  `themevideo/v1` (17), `monsterinsights/v1` (9), `wp-site-health/v1`
  (8), `wp-abilities/v1` (6), `wp-block-editor/v1` (4), `oembed/1.0`
  (3), `videoscraper/v1` (2), `iawp` (2), `post-views-counter` (4),
  `mcp` (3), root (1).
- Server: Cloudflare di depan, PHP/8.2.36. Header total WP diekspos
  huruf kecil: `x-wp-total`, `x-wp-totalpages`.

### Post types (`/wp-json/wp/v2/types`) + total

| Type | rest_base | Total | Status anonim |
|---|---|---|---|
| post | posts | **6.077** | 200 |
| page | pages | 13 | 200 |
| attachment | media | 6.366 | 200 |
| nav_menu_item | menu-items | — | 401 |
| wp_block | blocks | 0 | 200 |
| wp_template | templates | — | 401 |
| wp_template_part | template-parts | — | 401 |
| wp_global_styles | global-styles | — | 404 |
| wp_navigation | navigation | 1 | 200 |
| wp_font_family | font-families | — | 401 |
| rm_content_editor | rm_content_editor | 0 | 200 (tipe dari RankMath) |

### Taksonomi WP (`/wp-json/wp/v2/taxonomies`)

Hanya bawaan WordPress — **tidak ada taksonomi kustom aktris/studio/
label yang terdaftar di REST**:

| Taksonomi | rest_base | Total istilah |
|---|---|---|
| category | categories | **4** |
| post_tag | tags | **3.869** |
| nav_menu | menus | 401 |
| wp_pattern_category | wp_pattern_category | 0 |

Kategori (4, dengan count): `Sub Indo` (id 14) **3.401**, `Reduce
Mosaic` (id 874) **2.346**, `Raw` (id 979) **329**, `Uncategorized`
(id 1) **1**. Jumlah = 6.077 — tiap post tepat satu kategori.

Aktris/studio/label/seri **bukan** taksonomi WP: mereka himpunan
istilah yang dikelola tema, terekspos lewat API `themevideo/v1` dan
URL rewrite frontend: `/actress/{slug}/`, `/studio/{slug}/`,
`/code/{slug}/` (label & kode), `/category/{slug}/`, `/tag/{slug}/`.

## 2. API kustom `themevideo/v1` (inti data)

Base: `/wp-json/themevideo/v1`. Semua GET, tanpa auth, selalu 200
untuk baca. Respons dibungkus `{success, ...}`. Endpoint-nya bahkan
terdaftar rapi di `/stats` (`endpoints`, api_version 1.1).

| Route | Parameter | Respons | Default per_page |
|---|---|---|---|
| `/stats` | — | total_videos 6.077, total_actresses 1.943, total_studios 275, total_genres 4, total_tags 3.869, total_labels 2.120 + daftar endpoints | — |
| `/videos` | `?page=&per_page=` | `{page, per_page, total_posts, total_pages, data:[item]}` | 20 (maks teruji 100 → 61 hal) |
| `/video/{id}` | id **atau slug atau kode** (mis. `/video/IPZZ-993` → 200) | `{data: item-lengkap}` | — |
| `/latest` | `?page=&per_page=` | sama seperti `/videos`, urutan terbaru | 1 |
| `/popular` | `?page=&per_page=` | sama, urutan views (total_posts terbaca 6.076) | 1 |
| `/random` | `?page=&per_page=` | sama, acak | 1 |
| `/search` | `?q=` **wajib** (`keyword=` → 400 `missing_keyword`), `page`, `per_page` | sama seperti `/videos` | 1 |
| `/genres` | — | `{count: 4, data:[{id,name,slug,count,url}]}` = 4 kategori WP | semua |
| `/genre/{slug}` | `?page=&per_page=` | daftar video per kategori | 1 (param dihormati) |
| `/actresses` | — | `{count: 1.869, data:[...]}` semua sekaligus | semua |
| `/actress/{slug}` | `?page=&per_page=` | daftar video per aktris | 1 (param dihormati) |
| `/studios` | — | `{count: 275, data:[...]}` | semua |
| `/studio/{slug}` | `?page=&per_page=` | daftar video per studio | 1 |
| `/labels` | — | `{count: 2.118, data:[...]}` — campuran prefix (mis. `JUR`, count 307) dan kode penuh | semua |
| `/label/{slug}` | `?page=&per_page=` | daftar video per label/kode | 1 |
| `/tags` | — | `{count: 3.858, data:[...]}` | semua |

Catatan selisih angka (apa adanya): `/stats` melaporkan actresses
1.943 & labels 2.120, sedangkan endpoint daftarnya mengembalikan
1.869 & 2.118; tags 3.869 (stats & WP) vs 3.858 (daftar). Dugaan:
stats menghitung semua istilah termasuk yang kosong/tak terpakai,
daftar hanya yang terpakai. Pakai angka endpoint daftar untuk sensus
istilah, angka stats untuk headline situs.

Namespace kustom lain yang teramati (bukan jalur data baca):
`videoscraper/v1/import-post` (POST — endpoint tulis/impor, tidak
dipanggil), `iawp` (statistik views; `iawp_total_views` juga muncul
sebagai meta post), `post-views-counter` (hitung views; GET
`get-post-views/{id}` ada), `rankmath/v1` (SEO), `monsterinsights/v1`
(analitik), `mcp` (adapter MCP WP).

### Skema item video

Item daftar (`/videos` dll.) dan detail (`/video/{id}`) memakai skema
yang sama; detail menambah `synopsis`, `raw_content`, `screenshots`,
`gallery`, `related`. Field:

```
id, title, slug, permalink, code ("IPZZ-993"), label ("IPZZ" — prefix kode),
release, release_date ("2026-12-04"), duration ("02:00:00"), views,
views_formatted, monthly_views, country ("JP"), quality ("HD"),
genre (string), genres: [{id,name,slug,count,url}]      -> kategori WP
keyword (string), keywords: [{...}]                     -> tags WP
actress, actress_name, actresses: [{id,name,slug,count,url}]
studio, studios: [{...}], series, series_name, series_list: [{...}],
director (sering ""), labels: [{...}]                   -> istilah /code/
thumbnail, poster, source ("javhd"),
streams:   [{name, url, direct_url, is_direct, is_hls}],
downloads: [{name, url}],
safelink_url, has_trailer, trailer: {available, url, provider, is_hls},
published_at, modified_at,
-- detail saja: synopsis (HTML), raw_content (teks), screenshots: [url],
   gallery: [url], related: [item ringkas]
```

### Host streaming / unduh / gambar (dari sample detail IPZZ-993)

- **Stream (embed, `is_direct=false`, `is_hls=false`):**
  `mycloudz.cc/v/{id}`, `streamtape.net/e/{id}`, `lulustream.fit/e/{id}`
  — field `streams[].name`: Mycloudz, Streamtape, Lulustream.
- **Download:** host yang sama: `streamtape.net/v/{id}`,
  `mycloudz.cc/d/{id}`, `lulustream.fit/e/{id}` (nama `DL: <host>`).
- **Safelink:** tautan unduh di frontend dibungkus
  `https://javsubid.asia/safelink/{slug}`.
- **Trailer:** HLS DMM/Fanza lewat proxy tema:
  `javsubid.asia/wp-content/themes/themevideo/inc/trailer-proxy.php?path=hlsvideo%2Ffreepv%2F...%2Fplaylist.m3u8`,
  provider `DMM/Fanza`.
- **Poster/cover:** `www.javdatabase.com/covers/full/...` (bukan
  media WP lokal — media WP 6.366 berkas mayoritas bukan cover video).
- **Screenshot:** `pics.dmm.co.jp/digital/video/{kode}/...jp-N.jpg`
  (10 per video pada sample).

## 3. WP REST standar — isi post & pola konten

Field post standar lengkap (id, date, slug, title, content, excerpt,
author, featured_media, categories[1], tags[], meta, _links). Meta
yang terekspos hanya `_monsterinsights_skip_tracking`,
`iawp_total_views`, `footnotes` — metadata video tema **tidak**
terekspos di sini.

**Pola `content.rendered` (3 sample terverifikasi: terbaru, terlama,
kategori lain + 1 Raw):**

- Hanya `<p>{sinopsis bahasa Indonesia}</p>` (289–637 char pada
  sample anime-nya; sample kategori Raw: **kosong, 0 char**).
- **Tidak ada** blok info berkode/berlabel, **tidak ada** iframe,
  **tidak ada** `<a>`, **tidak ada** `<img>`, tidak ada shortcode.
- `excerpt.rendered` = potongan sinopsis yang sama.
- Judul mengikuti pola: `{KODE} {judul terjemahan Indonesia}` —
  kode JAV bisa dipanen dari awal `title.rendered` dengan regex
  `^([A-Z]+-\d+)` (judul lama kadang menambahkan `[Sub Indo]`).
- Post terlama dalam indeks: id 26, 2026-07-14 (`MIMK-191`) — arsip
  situs mulai Juli 2026; id post tertinggi teramati 14.791 untuk
  6.077 post (id tidak rapat).

### Endpoint standar: terbuka vs tertutup

| Endpoint | Status | Catatan |
|---|---|---|
| `/wp/v2/posts`, `/pages`, `/media` | 200 | total 6.077 / 13 / 6.366 |
| `/wp/v2/search?search=` | 200 | berfungsi (type post) |
| `/wp/v2/users` | 200 | 1 user: id 1 `Produk` |
| `/wp/v2/comments` | 200 | total hanya **3** di seluruh situs |
| `/wp/v2/categories`, `/tags` | 200 | 4 / 3.869 istilah |
| `/wp/v2/statuses` | 200 | (standar) |
| `/wp/v2/settings` | 401 | ditutup anonim |
| `/wp/v2/users/me` | — | tidak diuji terpisah; settings & menus 401 |
| `/wp/v2/menus`, `/menu-items`, `/templates`, `/template-parts`, `/font-families` | 401 | ditutup |
| `/wp/v2/global-styles` | 404 | tidak ada |

## 4. Skala & model data

- **1 post = 1 video = 1 kode JAV.** Terverifikasi pada sample:
  pencarian kode spesifik (`NGOD-372`, `ROE-595`, `IPZZ-993`)
  mengembalikan `total_posts=1`; pada 200 item sample, 199 kode
  unik + 2 post ber-`code` kosong. Jadi **±6.077 video unik**
  (sedikit di bawahnya bila ada post tanpa kode/duplikat langka).
- Tidak ada konsep seri/episode di level post; `series_list` hanyalah
  pengelompokan judul seri JAV dari metadata DMM, bukan episode.
- Pecahan kategori: Sub Indo 3.401 (56%), Reduce Mosaic 2.346 (39%),
  Raw 329 (5%), Uncategorized 1.
- Istilah: aktris 1.869 terpakai (headline stats 1.943), studio 275,
  label/kode 2.118, tags 3.858 terpakai (3.869 total WP).
- Views per video tersedia (`views`, `monthly_views`) — endpoint
  `/popular` mengurutkan berdasarkannya.

## 5. Mirror/kembaran teramati

- `javsubid.bar` — hidup, tapi `GET /wp-json/` → **401** (REST tidak
  terbuka dari jalur ini).
- `javsubidn.tv` — hidup, `GET /wp-json/` → 200, name `JAV SUB INDO`,
  **tanpa** namespace `themevideo/v1` (instalasi/tema berbeda).
- Hanya `javsubid.asia` yang bernama WP `JavSubID` dan memiliki API
  themevideo — audit dan jalur sensus berlaku untuk domain ini.

## 6. Jalur panen yang disarankan (untuk proyek berikutnya)

1. Sensus video: `themevideo/v1/videos?per_page=100` × 61 halaman.
2. Detail (sinopsis/screenshot/related) hanya bila perlu:
   `themevideo/v1/video/{code}` per video.
3. Istilah: satu panggilan masing-masing ke `/actresses`,
   `/studios`, `/labels`, `/tags`, `/genres`.
4. Jangan parse HTML halaman/post — tidak ada data tambahan di sana.

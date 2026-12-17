# Peta Endpoint Cosplaytele

Basis: `https://cosplaytele.com` (WordPress 7.2, REST index memuat 250
rute dari 13 namespace) dan pratinjau publik Telegram `t.me`.
Semua endpoint di bawah publik tanpa autentikasi kecuali yang ditandai
terkunci. Status verifikasi per 2026-12-09.

## Terverifikasi live — WP REST (wp/v2)

| Endpoint | Parameter | Respons | Total |
|---|---|---|---|
| `GET /wp-json/` | — | Indeks REST: nama situs, namespace, 250 rute | — |
| `GET /wp-json/wp/v2/posts` | `page`, `per_page` (maks 100), `slug`, `search`, `categories`, `tags`, `orderby`, `_embed` | Array post: `id, date, slug, status, type, link, title.rendered, content.rendered, excerpt.rendered, author, featured_media, comment_status, categories[], tags[], meta, _links`. Header `x-wp-total`, `x-wp-totalpages`, `Link: rel=next` | **5.742** |
| `GET /wp-json/wp/v2/posts?slug=<slug>` | — | Post tunggal dalam array; `content.rendered` memuat galeri `<img>` + tautan unduh (lihat Pola Unduhan) | — |
| `GET /wp-json/wp/v2/posts/<id>` | — | Objek post yang sama (pola standar WP; id contoh 535890) | — |
| `GET /wp-json/wp/v2/search` | `search`, `per_page`, `page` | Array hasil ringkas `id, title, url, type, subtype` (uji "Arlecchino": total 8) | per kueri |
| `GET /wp-json/wp/v2/categories` | `per_page`, `orderby=count`, `include` | `id, count, name, slug, taxonomy, parent, link` | **656** |
| `GET /wp-json/wp/v2/categories/<id>` | — | Satu kategori (contoh id 1023 = Machi馬吉, count 27) | — |
| `GET /wp-json/wp/v2/tags` | sama seperti categories | `id, count, name, slug` | **342** |
| `GET /wp-json/wp/v2/media` | `per_page`, `page` | Lampiran: `id, media_details, source_url, mime_type` | **398.747** |
| `GET /wp-json/wp/v2/media/<id>` | — | Satu media (contoh 536001: image/webp, `source_url` ke `wp-content/uploads/…_result.webp`; `media_details.sizes` kosong) | — |
| `GET /wp-json/wp/v2/pages` | `per_page` | 10 halaman statis (lihat daftar di bawah) | **10** |
| `GET /wp-json/wp/v2/users` | `per_page` | 1 author publik: id 1, slug `yanhanna`, nama "Sophia" | **1** |
| `GET /wp-json/wp/v2/comments` | — | 200 tetapi total **0** — komentar dinonaktifkan situs-wide | 0 |
| `GET /wp-json/wp/v2/types` | — | Post type terdaftar: `post`, `page`, `attachment`, `blocks` (UX Blocks Flatsome), sisanya bawaan WP | — |
| `GET /wp-json/wp/v2/taxonomies` | — | `category`, `post_tag`, `nav_menu`, `wp_pattern_category` | — |

Halaman statis (`pages`): `24-hours`, `3-day`, `7-day` (daftar post
berdasarkan umur), `best-cosplayer`, `explore-categories`, `top-search`,
`privacy-policy`, `footer-page`, `membership-profile`,
`membership-registration` (dua terakhir: permukaan membership, dicatat
saja).

## Terverifikasi live — plugin & permukaan web

| Endpoint | Keterangan |
|---|---|
| `GET /wp-json/wordpress-popular-posts/v1/popular-posts?limit=5` | 200, array 5 post populer; parameter `limit` bekerja (tanpa limit respons ±356 KB) |
| `GET /wp-json/oembed/1.0/embed?url=<url post>` | 200, oEmbed standar (judul, author, HTML embed) |
| `GET /feed/` | RSS 2.0, channel "Cosplaytele", ≥12 item teramati dalam 400 KB pertama |
| `GET /sitemap_index.xml` | Indeks sitemap Yoast: 6 berkas post + page + blocks + category + post_tag |
| `GET /wp-sitemap.xml` | 301 → `/sitemap_index.xml` |
| `GET /post-sitemap[.xml\|2..6.xml]` | Total 5.282 `<loc>` (5.281 post + 1 homepage) dan 354.948 `<image:loc>`; tiap berkas ±8–11 MB |
| `GET /<slug>/` | Halaman post (permalink polos tanpa prefix tanggal/kategori) |
| `GET /category/<slug>/`, `GET /tag/<slug>/` | Arsip taksonomi HTML (pola tautan terverifikasi dari konten post) |

## Terverifikasi live — Telegram (pratinjau publik)

| Permukaan | Keterangan |
|---|---|
| `GET https://t.me/s/cosplaytele2` | Pratinjau web publik kanal "Cosplaytele", **167K subscribers**. Memuat ±20 pesan terbaru (7 berteks pada pengambilan sampel; sisanya album foto) |
| `GET https://t.me/s/cosplaytele2?before=<id>` | Paginasi mundur terverifikasi: `?before=9542` → post 9518–9539 |
| Pola pesan | `data-post="cosplaytele2/<id>"`; teks: "<Cosplayer> cosplay <Karakter> – <Franchise>" + tautan `https://cosplaytele.com/<slug>/` + `@cosplaytele2`; ada `views` per pesan (contoh 14.9K–30.9K) dan waktu terbit |
| Foto pesan | CDN Telegram: `https://cdn5.telesco.pe/file/<token>` (57 URL foto pada satu halaman pratinjau) |
| `GET https://t.me/cosplaytele2` | Halaman info kanal, 200 |

## Pola unduhan di dalam konten post

Dari `content.rendered` post contoh (id 535890, 103 foto):

- Galeri: `<img src="https://cosplaytele.com/wp-content/uploads/2026/12/Machi-Demon-Sister-<n>_result.webp">` — gambar di-host sendiri, format WebP, penomoran urut.
- Unduh set penuh: `https://gofile.io/d/H1oVbXBM` dan
  `https://sorafolder.com/d/tNB5fUpJyUwCbxZS26EAEG` (satu tautan per
  layanan per post; token berbeda tiap post).
- Tautan Telegram di konten: `https://t.me/+pBuazQxpdOQzNjM1`
  (invite — lihat Terkunci).

## Ditemukan tapi belum teruji / tidak aktif

- `yoast/v1` — rute `get_head` terdaftar di indeks tetapi **teruji 404**
  untuk URL homepage maupun URL post (kemungkinan dinonaktifkan Yoast).
- `contextual-related-posts/v1` — namespace terdaftar, belum diuji.
- `litespeed/v1`, `litespeed/v3` — rute cache/CDN plugin (ping, echo,
  cdn_status, dll.), belum diuji; sebagian bersifat utilitas server.
- `font-awesome/v1`, `ajax-search-lite` — namespace terdaftar; rute
  ajax-search-lite didominasi fungsi admin (options/maintenance/
  statistics). Pencarian situs publik berjalan lewat form tema, bukan
  rute ini yang diuji.
- `wp-site-health/v1`, `wp-block-editor/v1`, `wp-abilities/v1` —
  namespace bawaan WP 7.2, belum diuji (umumnya butuh autentikasi).
- Rute tulis WP standar (POST/PUT/DELETE pada posts/media/dll.) —
  tidak diuji, di luar batas audit baca publik.

## Terkunci — hanya dicatat, tidak diuji

- `GET /wp-json/wp/v2/settings`, `/plugins`, `/themes`, `/users/me`,
  application-passwords — memerlukan autentikasi admin.
- Halaman `membership-registration` dan `membership-profile` —
  permukaan pendaftaran/profil member situs.
- Invite grup/kanal Telegram privat `https://t.me/+pBuazQxpdOQzNjM1`
  yang tertanam di konten post — bergabung memerlukan persetujuan/
  aplikasi Telegram dan akun; tidak diikuti.
- Komentar: `comment_status: closed` pada post dan REST comments
  total 0 — tidak ada permukaan komentar publik.

## Sampel

16 berkas di `data/samples/`: `wp_rest_index.json`, `posts_list.json`,
`post_detail.json`, `posts_search.json`, `categories_list.json`,
`category_by_id.json`, `tags_list.json`, `media_list.json`,
`media_by_id.json`, `pages_list.json`, `users_list.json`,
`popular_posts.json`, `oembed_post.json`, `telegram_preview.json`
(ekstraksi terstruktur pratinjau publik; HTML mentah di `data/raw/`),
`feed_rss.xml`, `sitemap_index.xml`. Semua respons disimpan apa adanya
termasuk URL media, sesuai aturan sampel baru.

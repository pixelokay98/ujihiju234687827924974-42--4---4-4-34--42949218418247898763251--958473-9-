# Scraper komiku.org — semua data yang bisa didapatkan

Mengambil seluruh data komiku.org dari **semua** sumber yang ditemukan, bukan cuma HTML.
Terakhir diperbarui: 3 Desember 2026, 09:45 WIB (status proses ada di bagian Status).

## Peta sumber data

| # | Sumber | Isi | Jumlah / catatan |
|---|---|---|---|
| 1 | Sitemap custom `komiku.org/sitemapL5yutt5/series/` | URL semua series | 8.204 |
| 2 | Sitemap custom `komiku.org/sitemapL5yutt5/chapter/` | URL chapter | hanya 15.000 (terbaru) — jangan jadikan sumber utama chapter |
| 3 | WP REST API `komiku.org/wp-json/wp/v2/posts` | **semua chapter**: id, tanggal, slug, judul, URL, tag_id | **439.696** (4.397 halaman @100) |
| 4 | WP REST API taxonomies | genre (213), genreutama (21), tipe (4), statusmanga (6), ratemanga (4), series (29), tags (12.369) | tags = pemetaan tag_id → slug series |
| 5 | WP REST API — 71 route GET | semua route tanpa parameter dari index `/wp-json/` (166 route total terdaftar) | 38 berhasil, 33 ditolak (401 admin / 400 / 404) → `data/endpoints/` |
| 6 | Halaman series (HTML) | judul, judul alternatif, tipe, tema, genre, status, rating, cara baca, sinopsis, cover, `series_id` + chapter yang ditampilkan | 8.204 halaman |
| 7 | Halaman chapter (HTML `#Baca_Komik`) | URL semua gambar isi komik (`img.komiku.org`) + opsi download | per chapter — **belum dijalankan penuh** (439 ribu halaman) |
| 8 | Analytics `analytics.komiku.org` | `/api/active` (user online), `/api/popular` (peringkat 4 periode × series/chapter), `/api/views?idSeries=` / `?idChapter=` (views + peringkat per item) | JSON, tanpa auth |
| 9 | API Komiku Plus `plus.komiku.org/api/mobile/v1.0` | `comment/list` + `reply/list` (komentar & balasan per chapter, akses tamu), `preview/series|chapter` | komentar butuh `series_id` + `chapter_id` (= ID post WP) |
| 10 | API Plus — member (butuh token) | `account/details`, `bookmark/list` | data akun pribadi pemilik token, lihat bagian Auth |
| 11 | Sitemap WP `komiku.org/sitemap.xml` | index 249 sub-sitemap (220 post, 5 manga, 20 taksonomi, 1 users, dll) | index tersimpan; **isi sub-sitemap 403 Cloudflare** (host `secure.komikid.org`), isinya duplikat sumber 1–4 |
| 12 | RSS `komiku.org/feed/` | 10 chapter terbaru | tersimpan di `data/feed.xml` |

### Yang terbukti TIDAK bisa diambil
- **Riwayat baca**: hanya tersimpan di `localStorage` browser pengunjung (`idpost_<seriesId>`, `bc_`, `fav_`, `favorit`) — server tidak menyimpannya, tidak ada endpoint-nya.
- **Bookmark lebih dari 100**: `bookmark/list` mengabaikan semua parameter paginasi (sudah diuji `page`/`offset`/`limit`) dan selalu mengembalikan 100 bookmark terbaru yang sama dengan `next_page` selalu 2 (bug server; UI web resmi pun tidak memaginasi).
- **Route REST admin** (33 route): `settings`, `plugins`, `themes`, `widgets`, `wp-site-health/*`, dll → 401.
- **`/wp-json/wp/v2/manga`**: post type `manga` terdaftar di `/types` tapi route-nya 404 (tidak `show_in_rest`).
- **oEmbed**: 404 bahkan untuk URL chapter yang valid.
- **Gambar di API**: field `content` post kosong — gambar hanya ada di HTML chapter (sumber 7).

### Catatan pemetaan (penting untuk menggabungkan data)
- Halaman series hanya menampilkan **sebagian** chapter (mis. Bastard: 12 di halaman, 88+ di API). Daftar chapter lengkap **wajib** dari sumber 3.
- `chapter_id` (API Plus & analytics) = ID post WordPress di `chapters_api.jsonl`.
- `series_id` = atribut `data-series-id` di halaman series = ID post type manga = `idSeries` di analytics.
- Rantai gabung komentar: `chapters_api.tag_ids` → `tax_tags.json` (tag_id → slug series) → `series.jsonl` (slug → series_id).

## Auth (endpoint member API Plus)
1. Login Google di komiku.org lewat Firebase Auth → dapat `open_id` (UID) + `id_token` (Firebase JWT).
2. `POST /api/mobile/v1.0/auth/third-party/sso` dengan body `{"provider_id":"google.com","open_id":"...","id_token":"..."}` dan header dasar `x-package-name: id.komiku.plus`, `x-fcm-token: null`, `x-version-code: 5`.
3. Respons: `data.account.code` = **`x-member-code`**, `data.mobile_token` = **`x-mobile-token`** (JWT, berlaku 30 hari). Browser menyimpannya di localStorage dengan nama key yang sama.
4. Panggilan terautentikasi memakai header `x-member-code` + `x-mobile-token` + header dasar di atas.
5. `fetch_member.py` membaca kredensial dari **stdin** (JSON `{"code": "...", "token": "..."}`), tidak pernah menyimpannya ke file. Token = kredensial akun, perlakukan seperti kata sandi.

## Script

| Script | Fungsi |
|---|---|
| `komiku_scraper.py` | Scraper utama: `urls` (sitemap), `api` (semua chapter + taksonomi), `series` (detail semua series), `chapters` (URL gambar per chapter, opsi `--download-images`), `all` |
| `dump_all_endpoints.py` | Memanggil semua 71 route GET REST API → `data/endpoints/*.json` + `manifest.csv` (+ daftar 84 route berparameter di `templated_routes.txt`) |
| `dump_extra.py` | Sitemap tree WP (index + status tiap sub-sitemap) + analytics (`active`, `popunder`, `popular` 8 kombinasi, `views` per series) |
| `dump_comments.py` | Komentar + balasan + reaksi per chapter dari API Plus (akses tamu) → `data/comments/comments.jsonl` (hanya chapter yang punya komentar/reaksi) |
| `fetch_member.py` | Data member milik sendiri: `account/details` + `bookmark/list` → `data/member/` |
| `probe_bookmark_pages.py` | Bukti pengujian paginasi bookmark (semua parameter diabaikan server) |

Semua script **resumable** (progres di file `*.done`), memakai retry + delay. Jangan paralel agresif — hormati server & robots.txt.

```bash
cd komiku-scraper
.venv/bin/python komiku_scraper.py api        # chapter + taksonomi
.venv/bin/python komiku_scraper.py series     # detail series
.venv/bin/python dump_all_endpoints.py        # semua route REST
.venv/bin/python dump_extra.py all            # sitemap + analytics
.venv/bin/python dump_comments.py             # komentar (ideal setelah api+series selesai)
.venv/bin/python fetch_member.py < kredensial.json   # akun + bookmark sendiri
.venv/bin/python komiku_scraper.py chapters   # URL gambar (BERAT: 439 ribu halaman)
```

## Output (`data/`)
- `chapters_api.jsonl` — semua chapter dari API (sumber utama) · `series.jsonl` / `series.csv` — detail series · `chapters.csv` — chapter dari halaman series
- `chapter_images.jsonl` — URL gambar per chapter (dari mode `chapters`)
- `tax_*.json` — taksonomi lengkap · `urls_series.txt`, `urls_chapters_sitemap.txt`
- `endpoints/` — dump 71 route REST + `manifest.csv` + `_index.json` + `templated_routes.txt`
- `sitemaps/` — `sitemap_index.xml` + `manifest.csv` (status 249 sub-sitemap)
- `analytics/` — `active.json`, `popunder.js`, `popular_<periode>_<scope>.json`, `views_series.jsonl`
- `comments/comments.jsonl` — komentar per chapter · `member/` — `account_details.json`, `bookmarks.json`, `bookmarks.csv`
- `feed.xml` — RSS terbaru

## Status (3 Des 2026, 09:45 WIB)
- ✅ Dump 71 route REST selesai (38 OK) · taksonomi lengkap · data member selesai (akun + 100 bookmark)
- 🔄 API chapter: **174.000 / 439.696** (halaman 1.740/4.397) — setelah itu fase series otomatis
- 🔄 Analytics `popular`: 1/8 kombinasi selesai (daily/series 2.774 item); `views` per series mengantre di script yang sama
- ⏳ Komentar per chapter: mengantre, mulai otomatis setelah API + series selesai (butuh peta series lengkap)
- ⏸️ URL gambar per chapter: belum dijalankan (keputusan terpisah — 439 ribu request, berhari-hari; download semua gambar bisa mencapai TB, tidak disarankan)
- 📦 Rencana: setelah semua scraping selesai, proyek ini diupload ke **repository GitHub private** (kode + dokumentasi di repo, data besar sebagai arsip Release)

## Estimasi full run
- API chapter: ±4.397 request ≈ 1–2 jam · Series: 8.204 request ≈ 2–4 jam · Komentar: 439 ribu request ke API Plus ≈ setara API chapter · Analytics views: ±8 ribu request.

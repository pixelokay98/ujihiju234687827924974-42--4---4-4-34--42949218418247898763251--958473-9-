# Scraper Shinigami — s1.shinigami.mx via api.shinigami.io

Situsnya SPA di belakang Cloudflare (request langsung ke webnya dari server ini ditolak 403),
tapi data datang dari API terpisah yang **terbuka dan bisa diakses langsung**:
`https://api.shinigami.io`. Endpoint ditemukan dari source code ekstensi Mihon/Keiyoushi
(github.com/keiyoushi/extensions-source, `src/id/shinigami/Shinigami.kt`).

## Endpoint (semua terverifikasi 3 Des 2026)

| Endpoint | Isi |
|---|---|
| `GET /v1/manga/list?offset&limit&sort=popularity\|latest&q` | daftar series: judul, judul alternatif, bookmark_count, view, cover, deskripsi, dll |
| `GET /v1/manga/detail/{manga_id}` | detail series + taksonomi (Author, Artist, Genre, Format) + rating |
| `GET /v1/chapter/{manga_id}/list?cursor&limit=100` | daftar chapter per series (paginasi cursor) |
| `GET /v1/chapter/detail/{chapter_id}` | `base_url` + `chapter.path` + daftar nama file = URL semua gambar |
| `GET /v1/taxonomy/list?type=...` | 8 tipe: genre, theme, author, artist, format, types, category, subformat |

Endpoint lain yang terverifikasi ada (probe 3 Des 2026):
- `GET /` → `{"message":"welcome to an izanami api"}` (nama backend: Izanami)
- `GET /v1/announcement/list` → 200 (saat dicek datanya kosong) — tersimpan di `data/announcement.json`
- `GET /v1/manga/top` → peringkat series (cursor) — lengkap 1.629 item di `data/manga_top.json`
- `GET /v1/manga/recommendation/lists` → daftar rekomendasi — `data/manga_recommendations.json`
- `GET /v1/chapter/comment/list` → endpoint lama, BUKAN yang dipakai SPA (selalu `data: null`)

## API Komentar (ditemukan dari bundle JS SPA, diambil via proxy residential)
SPA dimuat dari `s1.shinigami.mx/assets/index-*.js`. Di dalamnya:
- Base API utama: `https://api.shinigami.io/v1` · Base komentar: `https://api.shinigami.io/comment/api/v2`
- `GET /comment/api/v2/comments?page_key&offset&limit&sort_by` — format page_key:
  chapter = `manga:{manga_id}:chapter:{chapter_id}`, series = `manga:{manga_id}`, komunitas = `post:{id}`
- `GET /comment/api/v2/stats/page_comment_info?page_keys=` — jumlah komentar per page_key
- Route SPA lain di bundle: `/manga/top`, `/manga/recommendation/lists`, `/user/me`, `/user/detail`,
  `/users/leaderboard`, `/votes/comment/batch`, `/chapter/add-view`, `/history/add|remove`, `/bookmark/add|remove|get-by-manga/{id}`
- Dump komentar: `dump_comments.py` → `data/comments/comments.jsonl`
- Keluarga member (ada, butuh header `Authorization`, 401 tanpa token): `GET /v1/bookmark/list`, `GET /v1/history/list` (riwayat baca server-side!), `GET /v1/user/{username}/profile`
- Terbukti TIDAK ada: `/docs`, `/openapi.json`, `/v1/home`, `/v1/banner/list`, `/v1/manga/search` (search = `manga/list?q=`), `/v1/manga/popular`, `/v1/config`

Header cukup `Accept: application/json` (+ `DNT: 1`, `Sec-GPC: 1` seperti ekstensi).
ID memakai UUID: web `/series/{uuid}` dan `/chapter/{uuid}` sama dengan ID di API.
Gambar di `cdn.shinigami.gg/chapter/manga_{seriesUUID}/chapter_{chapterUUID}/page-*.jpg`.

## Jalan

```bash
.venv/bin/python shinigami_scraper.py all   # taxonomy -> list -> detail -> chapters -> pages
```

Resumable via `data/*.done`. Output di `data/`: `tax_*.json`, `series.jsonl`,
`series_detail.jsonl`, `chapters.jsonl`, `chapter_pages.jsonl`.
Full run pertama dimulai 3 Des 2026 09:56 WIB (log: `full_run.log`).

## Status: SELESAI (3 Des 2026)

Semua fase tuntas terverifikasi:

| Data | Jumlah |
|---|---|
| Taksonomi (8 tipe, termasuk author 2.412) | lengkap |
| Series (`series.jsonl`) + detail (`series_detail.jsonl`) | 1.000 |
| Chapter (`chapters.jsonl`) | 95.122 |
| Daftar URL gambar per chapter (`chapter_pages.jsonl`) | 95.122 |
| Chapter berkomentar (`comments/comments.jsonl`) | 51.547 |
| `manga_top.json` | 1.629 |
| Member: bookmark 113, riwayat baca 169 (`data/member/`) | lengkap |

## Tambahan setelah full run (semua 3 Des 2026)

| Data | Jumlah |
|---|---|
| Series "tersembunyi" (ada di `manga/top`, tidak di katalog; detail endpoint masih melayani) — `data/hidden/` | 629 series, 60.281 chapter, 60.281 daftar gambar, komentar dari 16.103 page |
| Payload lengkap detail chapter (`chapter_details_full.jsonl`, utama + hidden; termasuk `dims`, `base_url_low`, `view_count`, thumbnail, prev/next) | 155.403 |
| Komentar level series (`comments/series_comments.jsonl`) | 13.966 dari 981 series |
| Varian top: `manga_top_daily.json` 1.407, `manga_top_weekly.json` 1.623, `manga_top_trending.json` 1.626 | lengkap |
| Komunitas (`data/community/`): 1.159 post forum + komentarnya, kategori, rooms, stickers, leaderboard user & season, achievements, definisi 41 badge | lengkap |
| Similar per series (`similar.jsonl`, di arsip rilis) | 1.629 series |
| Reviews (`reviews.jsonl`, di arsip rilis) | 8.364 dari 974 series |
| Komentator teratas per series (`top_posters.jsonl`, di arsip rilis) | 1.629 series |
| Hitungan reaksi per page (`reactions.jsonl`, di arsip rilis) | 158.191 page |
| Daftar rekomendasi terkurasi (`recommendation_lists.json`) | 2 list |

Script tambahannya: `fetch_hidden.py`, `fetch_community.py`, `fetch_extras.py`,
`dump_series_comments.py`, `enrich_chapters.py`, `fetch_interactions.py`.

## Audit kedua (3 Des 2026) — temuan lain

- Kunci `scope` untuk `/comment/api/v2/stats/top_posters` akhirnya pecah: `scope=manga:{manga_id}`.
- `/comment/api/v2/pages/reactions?page_key=` memberi hitungan 6 tipe reaksi per chapter/series/post.
- `/comment/api/v2/badge-definitions` — katalog 41 badge (`data/community/badge_definitions.json`).
- **Perbaikan data:** `config_base.json` & `config_overrides.json` yang tersimpan pada run
  pertama ternyata halaman error Cloudflare; sudah diganti config asli dari
  `config.shinigami.gg` (base: 3 feature flag; overrides: info revisi).
- Config staging hanya stub dan `api-dev.shinigami.io` mirror basi — tidak diambil.
- Masih terkunci auth (butuh login segar, belum diambil): pesan chat
  `/comment/api/v2/rooms/{id}/messages`, `/v1/notifications/komik`, `/v1/payments`,
  `/v1/payments/options`, `/v1/user/borders`, `/v1/user/me`, `/v1/posts/me`, inbox,
  `/comment/api/v2/users/suggest`, `/comment/api/v2/chat/tickets`.

## Data member

Login lewat WorkOS AuthKit (`portal.shinigami.io`); sesi = JWT di localStorage
`auth-storage` (`state.token`, umur ±30 menit) + `workos:refresh-token`.
`fetch_member.py` membaca token dari stdin (tidak pernah disimpan) dan mengambil
`GET /v1/bookmark/list` + `GET /v1/history/list` — keduanya berpaginasi **cursor**
(`meta.next_cursor`); parameter `offset` diabaikan server. Berbeda dengan komiku,
riwayat baca Shinigami tersimpan di server.

## Arsip data besar

File besar (total ±1,7 GB) tidak masuk git — tersedia sebagai aset rilis
**shinigami-data** di repository ini (`shinigami-data.zip`, 14 file: chapters,
chapter_pages, chapter_details_full, comments chapter + series, similar, reviews,
reactions, top_posters, dan seluruh set data/hidden/).

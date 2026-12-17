# Arctic Shift API — Peta Lengkap (pemetaan menyeluruh, terverifikasi ulang 2026-12-05)

Sumber resmi: repo GitHub `ArthurHeitmann/arctic_shift` (nama repo kini memakai
garis bawah; `api/README.md` di branch `master`) dan halaman API
`https://arctic-shift.photon-reddit.com`. Disusun 2026-12-05, diverifikasi ulang
baris demi baris terhadap README API resmi pada pemetaan menyeluruh.

**Total: 20 endpoint** — 4 ID lookup, 2 search, 1 comments tree, 2 agregasi,
4 subreddits (search/rules/wikis/wikis-list), 5 users (search, 3 interaksi,
aggregate flairs), 1 short links, 1 time series. (Audit awal menyebut 18 —
itu salah hitung; daftar endpointnya sendiri sudah lengkap dan kini dihitung ulang.)

- Base URL: `https://arctic-shift.photon-reddit.com`
- Status: `https://status.arctic-shift.photon-reddit.com` · Search UI: `/search`
- **Tanpa autentikasi sama sekali** — tidak ada API key, tidak ada akun.
- Gratis, tanpa jaminan uptime/performa. Untuk data masif, penulis menyarankan
  monthly dumps (torrent .zst), bukan API.

## Cakupan data

- Dump arsip membentang **Juni 2005 (awal Reddit) → sekarang**, dirilis bulanan
  (seri dump .zst terkonfirmasi 2005-06 s/d bulan berjalan).
- API mengarsipkan post/komentar **saat dibuat** (nyaris real-time; sample
  2026-12-05 berisi post berumur hitungan menit), lalu `score`/`num_comments`
  difinalkan setelah ±36 jam agar sama dengan dump .zst. Sebelum itu score bisa
  tampil 1/0.
- Metadata subreddit & agregat user hanya diperbarui **sesekali** (infrequent);
  field `_meta` lebih sering diperbarui.

## Rate limit & error

- Tidak ada angka resmi; panduan: "beberapa request per detik" aman.
- Pelanggaran → 429, dengan header `X-RateLimit-Remaining` dan
  `X-RateLimit-Reset` / `X-RateLimit-Reset-At`.
- Query berat bisa `422 {"error":"Timeout. Maybe slow down a bit"}` —
  perkecil `limit`, persempit filter, atau ulangi (database perlu "pemanasan";
  terkonfirmasi saat pengambilan sample proyek ini: retry berhasil).

## Konvensi parameter

- `after`/`before` (Date): epoch detik, epoch milidetik, ISO 8601 parsial
  (`2020-01-01`), atau offset relatif (`2d`, `3m`, `1year`, `10s`).
- ID: base36, boleh berp prefiks `t3_`/`t1_`. Prefiks `u/` dan `r/` pada
  author/subreddit diabaikan.
- Boolean: `true/1/yes/y` dan `false/0/no/n`.
- `fields`: daftar field dipisah koma untuk memperkecil respons (posts & comments:
  author, author_fullname, author_flair_text, created_utc, distinguished, id,
  retrieved_on, subreddit, subreddit_id, score; posts +: crosspost_parent,
  link_flair_text, num_comments, over_18, post_hint, selftext, spoiler, title, url;
  comments +: body, link_id, parent_id; subreddits: created_utc, description,
  public_description, display_name, id, over18, retrieved_on, subscribers, title,
  _meta).
- `md2html=true`: menambahkan field `selftext_html`/`body_html` hasil render markdown.
- Keyword search: pada posts = pencocokan kata sederhana (cepat); pada comments =
  PostgreSQL FTS (`websearch_to_tsquery`: `Word1 Word2` = AND, `"…"` frasa,
  `OR`, `-Word` eksklusi). Parameter keyword (`title`, `selftext`, `query`,
  `body`, `link_flair_text`, `author_flair_text`) **wajib** disertai scope
  (`author`/`subreddit`, untuk comments juga `link_id`/`parent_id`) dan tidak
  didukung untuk user/subreddit yang sangat aktif.

## Endpoint

### ID lookup — `ids` (koma, maks 500), `md2html`, `fields`

| Endpoint | Isi |
|---|---|
| GET `/api/posts/ids` | Post berdasarkan ID |
| GET `/api/comments/ids` | Komentar berdasarkan ID |
| GET `/api/subreddits/ids` | Subreddit berdasarkan ID |
| GET `/api/users/ids` | User berdasarkan ID (lihat catatan di README upstream) |

### Posts & comments search — `/api/posts/search`, `/api/comments/search`

Parameter umum: `author`, `subreddit`, `author_flair_text` (keyword), `after`,
`before`, `limit` int 1–100 atau `"auto"` (100–1000 tergantung kapasitas server;
default 25), `sort` `asc|desc` (berdasarkan created_utc), `md2html`, `fields`,
`format` = `json|rss|jsonfeed` (default `json` — respons bisa berbentuk feed RSS
atau JSON Feed, bukan hanya JSON mentah).

Khusus posts: `crosspost_parent_id`, `over_18`, `spoiler`, `title` (keyword),
`selftext` (keyword), `link_flair_text` (keyword), `query` (keyword di title +
selftext), `url` (prefix match), `url_exact` (bool, default false).

Khusus comments: `body` (keyword), `link_id` (ID post), `parent_id` (ID komentar
induk; kosong = komentar top-level saja).

Paging panen: pakai `sort=desc` + `before=<created_utc item terakhir>` berulang
(maks 100/halaman; atau `limit=auto`).

### Comments tree — GET `/api/comments/tree`

Pohon komentar seperti tampilan Reddit. `link_id` (wajib), `parent_id` (opsional),
`limit` 1–25000 (default 50; 9999 ≈ semua), `start_breadth` (default 4),
`start_depth` (default 4), `md2html`. Komentar berlebih dilipat sebagai
`"kind":"more"` dengan `children` berisi ID.

### Aggregations — `/api/posts/search/aggregate`, `/api/comments/search/aggregate`

Semua parameter filter search berlaku. `aggregate` = `created_utc|author|subreddit`;
`frequency` (interval, wajib bila aggregate=created_utc); `limit` (kosong = tanpa
batas); `min_count`; `sort` (default `asc` untuk aggregate=created_utc, `desc`
untuk lainnya; `min_count` tidak dipakai untuk aggregate=created_utc).
User/subreddit sangat aktif berisiko timeout — terkonfirmasi di lapangan
2026-12-05: agregasi bulanan r/indonesia (subreddit besar) kena 422 dua kali
berturut-turut, sementara agregasi tahunan per author (spez) berhasil normal.

### Subreddits

| Endpoint | Parameter |
|---|---|
| GET `/api/subreddits/search` | `subreddit` (nama persis), `subreddit_prefix`, `after`, `before`, `min_subscribers`, `max_subscribers`, `over18`, `limit` 1–1000 (default 25), `sort` asc/desc (default desc), `sort_type` `created_utc\|subscribers\|subreddit` (default subscribers), `fields` |
| GET `/api/subreddits/ids` | lihat ID lookup |
| GET `/api/subreddits/rules` | `subreddits` (koma, maks 1000 nama) |
| GET `/api/subreddits/wikis` | `paths` (koma, maks 100), `subreddit`, `limit` (default & maks 100) |
| GET `/api/subreddits/wikis/list` | `subreddit` — daftar path wiki satu subreddit |

⚠️ Parameter pencarian subreddit adalah `subreddit` / `subreddit_prefix` —
**bukan** `name` (server menolak: "Unknown query parameter: 'name'").

### Users

Endpoint users hanya berisi data agregat (nama, id, jumlah post/komentar,
post/komentar pertama & terakhir, karma) dan jarang diperbarui; `id` bisa `null`
untuk user yang lama tidak aktif.

| Endpoint | Parameter |
|---|---|
| GET `/api/users/search` | `author`, `author_prefix`, `min_num_posts`, `min_num_comments`, `active_since` (tanggal aktivitas pertama), `min_karma`, `limit` 1–1000 (default 25), `sort` asc/desc (default desc), `sort_type` `author\|total_karma` (default total_karma) |
| GET `/api/users/ids` | lihat ID lookup |
| GET `/api/users/interactions/users` | `author` (wajib), `subreddit`, `after`, `before`, `min_count`, `limit` (default 100; kosong = tanpa batas) — agregat interaksi antar-user |
| GET `/api/users/interactions/users/list` | sama — daftar interaksi individual |
| GET `/api/users/interactions/subreddits` | `author` (wajib), `weight_posts` (default 1.0), `weight_comments` (default 1.0), `after`, `before`, `min_count`, `limit` — subreddit tempat user aktif |
| GET `/api/users/aggregate_flairs` | `author` (wajib) — agregat author_flair_text per subreddit |

Interaksi terhitung bila: author berkomentar di bawah post/komentar user lain,
atau ada yang membalas post/komentar author. User sangat aktif (bot) berisiko timeout.

### Short links — GET `/api/short_links`

`paths` (koma, case-sensitive, maks 1000) — menyelesaikan link pendek
(`/r/<sub>/s/…`, `/u/<user>/s/…`) menjadi link penuh.

### Time series — GET `/api/time_series`

`key` (wajib), `precision` (`year|quarter|month|week|day|hour|minute`), `after`,
`before`. Key tersedia: `global/posts/count`, `global/comments/count`,
`global/posts/sum_score`, `global/comments/sum_score`,
`global/{posts,comments}/sum_retrieved_after_seconds`,
`r/<subreddit>/posts/count`, `r/<subreddit>/comments/count`,
`r/<subreddit>/{posts,comments}/sum_score`, `r/<subreddit>/subscribers`.
Data mungkin belum 100% akurat dan bisa terlambat beberapa jam/hari.

## Di luar API — dumps & isi repo (dari repo resmi)

- **Monthly dumps**: seluruh arsip tersedia sebagai torrent .zst di Academic
  Torrents, diindeks di `download_links.md` repo — per bulan s/d bulan terbaru,
  plus satu torrent gabungan 2005-06 s/d 2024-12. Format lama `zst_blocks`
  dihentikan setelah 2024-03; file s/d 2024-03 sudah diformat ulang dengan
  sumber data tambahan. Untuk panen masif, penulis menyarankan dumps ini,
  bukan API.
- Repo juga menyediakan skema JSON & interface TypeScript yang digenerasi
  otomatis dari dumps, dan skrip pembantu (Python ≥ 3.10) untuk memproses
  dumps secara lokal.
- Web tools pendamping: Search UI di `/search` dan halaman status
  `status.arctic-shift.photon-reddit.com`.

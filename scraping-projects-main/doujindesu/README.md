# Doujindesu Scraper

Mengambil seluruh data Doujindesu (doujin.desu.xxx) lewat API yang dipakai
SPA-nya sendiri.

## Enkripsi respons API

Semua respons API berbentuk `{"_enc_resp_": "<hex>"}` — terenkripsi cipher XOR
stream buatan sendiri. Mekanismenya dibaca dari bundle JS situs:

- Kunci 32 karakter diturunkan dari salt tetap + *bucket jam*
  (`Date.now()/3600000`): hash string gaya Java atas `salt + "_" + bucket`,
  lalu LCG (`1664525`/`1013904223`) menghasilkan karakter kunci.
- Dekripsi per byte: `plain = cipher ^ key[x mod 32] ^ (x*13) ^ state`,
  dengan `state` awal 42 dan diperbarui `state = (state + cipher) mod 256`.
- Klien mencoba bucket sekarang, −1, dan +1 jam (menoleransi beda jam
  klien/server). Direplikasi persis di `doujindesu_scraper.py` (Python murni,
  hanya stdlib).

## Peta endpoint

| Endpoint | Isi |
|---|---|
| `GET /api/manga?limit&offset` | Katalog (10.770 judul; total di header `x-total-count`; parameter `page` diabaikan server) |
| `GET /api/manga/{slug}` | Detail series + chapter tertanam |
| `GET /api/chapters/{id}` | Detail chapter + `content_urls` (URL gambar halaman) |
| `GET /api/manga/{id}/comments`, `GET /api/chapters/{id}/comments` | Komentar, berpaginasi (`total` + `hasMore`) |
| `GET /api/manga/{id}/reactions`, `GET /api/chapters/{id}/reactions` | Hitungan reaksi bernama (Like, Love, dst.) |
| `GET /api/terms?taxonomy={genre\|author\|character\|group\|series}` | Seluruh taksonomi dalam satu panggilan (page/limit diabaikan) |
| `GET /api/genres` | Genre + jumlah manga per genre |
| `GET /api/leaderboard?period={daily\|weekly\|monthly\|all_time}` | Leaderboard XP pengguna |

Rute `/api/reader/*`, `/api/auth/*`, `/api/user/*` digerbang header
`X-App-Secret` (kredensial aplikasi yang tertanam di bundle JS publik) +
`x-device-id`; data member diambil lewat cuplikan konsol di browser pengguna
yang sedang login (token tidak pernah keluar dari browser).

## Skrip & fase

`doujindesu_scraper.py` — fase `taxonomy | list | detail | pages | comments |
reactions`. Worker paralel lewat `DD_WORKERS` (bawaan 6). Semua fase
resumable via file `.done`; fetch gagal tidak ditandai selesai.
`dd.py` adalah klien kecil untuk eksplorasi manual.

## Data (`data/`)

- `taxonomy_{genre,author,character,group,series}.json` — 152 genre, 7.104
  author, 2.284 character, 3.235 group, 437 series.
- `genres.json`, `leaderboard_{period}.json`
- `manga_list.jsonl`, `manga_detail.jsonl` — 10.770 judul (9.782 doujinshi,
  707 manhwa, 281 manga).
- `chapters.jsonl`, `chapter_pages.jsonl` — chapter + URL gambar per chapter.
- `comments_manga.jsonl`, `comments_chapters.jsonl`, `reactions.jsonl`
- `member/` — akun "wilaaa": profil, 0 bookmark, 22 riwayat baca. Koleksi
  bersifat khusus VIP (akun bukan VIP, jadi tidak ada datanya).

## Status akhir — SELESAI PENUH (4 Desember 2026)

Seluruh fase tuntas:
- Taksonomi lengkap (genre 152, author 7.104, character 2.284, group 3.235, series 437)
- Katalog 10.770 judul; detail 10.768 (2 judul memang tidak punya detail di API)
- Daftar chapter + halaman gambar: 55.600/55.600
- Komentar series 10.770/10.770 dan komentar chapter 55.600/55.600
- Reaksi series + chapter: 66.370/66.370 (0 gagal)
- Data member akun 'wilaaa': 0 bookmark, 22 riwayat baca (koleksi VIP-only, akun bukan VIP)

Data besar ada di arsip rilis `doujindesu-data`.

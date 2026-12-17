# Scraper AniList — graphql.anilist.co

Scraper metadata anime & manga dari [AniList](https://anilist.co) melalui
GraphQL API resminya. Data media publik tidak membutuhkan token/kredensial.
Peta endpoint/query ada di [ENDPOINTS.md](ENDPOINTS.md).

## Peta sumber data

- Satu endpoint GraphQL: `POST https://graphql.anilist.co`
  (body JSON `{query, variables}`).
- Query yang dipakai: `Page(page, perPage) { media(type, id_in, sort: ID) }`,
  terpisah untuk `ANIME` dan `MANGA`, maks 50 entri per halaman.
- Page dibatasi kedalaman 5.000 entri, jadi panen berjalan per batch
  rentang id dari 1 sampai id maksimum per tipe; pagination di dalam
  batch mengandalkan `pageInfo.hasNextPage`.
- Field per entri antara lain: `id`, `idMal` (ID MyAnimeList), `title`
  (romaji/english/native), `format`, `status`, `description`, tanggal rilis,
  `season`/`seasonYear`, `episodes`/`chapters`/`volumes`, `genres`, `tags`,
  `averageScore`, `popularity`, `favourites`, `isAdult`, `siteUrl`,
  `coverImage`, `bannerImage`, `studios`, `relations`, dan `updatedAt`.

## Script

Butuh Python 3.10+ (hanya pustaka standar, tanpa dependensi tambahan).

```bash
python3 anilist_scraper.py                  # anime + manga, lanjut dari progres terakhir
python3 anilist_scraper.py --type anime     # anime saja
python3 anilist_scraper.py --type manga     # manga saja
python3 anilist_scraper.py --max-pages 2    # uji coba: 2 halaman per tipe
python3 -m unittest test_anilist_scraper -v # uji lokal (server tiruan)
```

Opsi lain: `--per-page` (maks 50), `--delay` (jeda antar-request, detik),
`--start-id` (mulai dari batch id tertentu), `--data-dir` (folder output).

## Output (`data/`)

| File | Isi |
|---|---|
| `anime.jsonl` | Satu baris JSON per entri anime |
| `manga.jsonl` | Satu baris JSON per entri manga |
| `state.json` | Progres: batch id & halaman berikutnya, id maksimum, total entri per tipe |
| `anime.done` / `manga.done` | Penanda tipe tersebut sudah tuntas di-scrape |

Resumable: aman dihentikan kapan saja. Jalankan lagi perintah yang sama, ia
melanjutkan dari batch/halaman terakhir di `state.json`, dan entri yang sudah ada
di file `.jsonl` tidak ditulis ulang (dedupe per `id`). Untuk scrape ulang
dari awal, hapus `data/<type>.done` dan `data/<type>.jsonl` (serta entri
tipe itu di `state.json`), atau pakai `--start-id 1`.

Data besar (`data/*.jsonl`) tidak masuk git; diterbitkan sebagai arsip di
GitHub Releases, mengikuti konvensi repo.

## Rate limit & etika

AniList membatasi 90 request/menit (30/menit saat API dalam keadaan
*degraded*). Jeda bawaan 2,1 detik antar-request menjaga laju di bawah
30/menit, dengan User-Agent deskriptif. Jika tetap kena `429`, scraper
menunggu sesuai header `Retry-After`/`X-RateLimit-Reset` lalu melanjutkan
sendiri. Kredensial tidak pernah ditulis ke repo.

## Status (9 Des 2026)

Scraper siap dan lulus uji lokal melawan server GraphQL tiruan
(pagination, dedupe, resume, penanda `.done`). Percobaan panen full
9 Des 2026 dari server Muse ditolak AniList dengan `403` ("Your request
was blocked") sebelum satu halaman pun tersimpan, jadi belum ada data
hasil panen. Jalankan dari jaringan/IP lain, atau coba lagi setelah
blokirnya reda; status di tabel README root diperbarui setelah panen
pertama selesai.

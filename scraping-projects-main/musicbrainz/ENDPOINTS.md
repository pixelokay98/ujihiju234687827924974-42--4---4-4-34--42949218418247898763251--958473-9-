# MusicBrainz WS/2 — Peta Endpoint

Sumber: dokumentasi resmi MusicBrainz (musicbrainz.org/doc/MusicBrainz_API),
dicek 9 Des 2026. Terverifikasi live dari server ini pada tanggal yang sama:
`GET /ws/2/genre/all` (total 2.230 genre) dan search artist `query=*`
(total 3.064.443 artist) menjawab normal.

## Base URL & aturan main

- Base: `https://musicbrainz.org/ws/2/`, selalu tambahkan `fmt=json`
  (tanpa itu responsnya XML).
- Baca publik **tanpa API key**. Wajib `User-Agent` bermakna dengan kontak,
  mis. `nyx-projects-scraping-projects/1.0 (https://github.com/nyx-projects/scraping-projects)`;
  UA generik masuk pool anonim yang di-throttle.
- Rate limit: **maks 1 request/detik per IP**. Terlampaui = HTTP `503`
  (bukan 429) dengan `Retry-After`; IP bisa diblokir bila terus melanggar.
  Scraper memakai jeda bawaan 1,1 detik dan menghormati `Retry-After`.
- Pagination `limit` (bawaan 25, maks 100) + `offset` (mulai 0).
  Respons browse/search membawa total (`<entity>-count` / `count`).
- Data inti CC0; tag/rating/edit history CC BY-NC-SA. Pemakaian komersial
  web service butuh supporter plan MetaBrainz.

## Entitas

13 entitas inti: `area`, `artist`, `event`, `genre`, `instrument`,
`label`, `place`, `recording`, `release`, `release-group`, `series`,
`work`, `url`.

Non-inti: `rating`, `tag`, `collection` (data user, sebagian butuh auth).

## Tiga jenis request

| Jenis | Pola | Keterangan |
|---|---|---|
| Lookup | `GET /ws/2/<entity>/<MBID>?inc=<inc>&fmt=json` | Satu entitas per MBID |
| Browse | `GET /ws/2/<entity>?<linked-entity>=<MBID>&limit=&offset=&inc=&fmt=json` | Semua entitas yang terhubung ke satu entitas lain |
| Search | `GET /ws/2/<entity>?query=<Lucene>&limit=&offset=&fmt=json` | Pencarian Lucene/Solr, hasil berperingkat + `score` |

Pengecualian: `genre` tidak punya browse/search; gantinya
`GET /ws/2/genre/all?limit=&offset=` (alfabetis; `fmt=txt` untuk nama saja).

Lookup khusus:

- `GET /ws/2/isrc/<ISRC>` — recording per ISRC
- `GET /ws/2/iswc/<ISWC>` — work per ISWC
- `GET /ws/2/discid/<disc-id>` — release per Disc ID (termasuk CD stub)
- `GET /ws/2/url?resource=<URL>` — lookup entitas URL dari teks URL
  (bisa banyak parameter `resource=`, maks 100)
- `GET /ws/2/release/?barcode=<barcode>` — release per barcode

## Browse: entitas hasil → bisa di-browse dari

| Hasil | Dari |
|---|---|
| `area` | collection |
| `artist` | area, collection, recording, release, release-group, work |
| `collection` | area, artist, editor, event, label, place, recording, release, release-group, work |
| `event` | area, artist, collection, place |
| `instrument` | collection |
| `label` | area, collection, release |
| `place` | area, collection |
| `recording` | artist, collection, release, work |
| `release` | area, artist, collection, label, track, track_artist, recording, release-group |
| `release-group` | artist, collection, release |
| `series` | collection |
| `work` | artist, collection |

## `inc=` subquery (lookup & browse)

Digabung dengan `+`. Sub-entitas lookup dibatasi 25 item; untuk daftar
lengkap pakai browse.

- Umum: `aliases`, `annotation`, `tags`, `ratings`, `genres`
  (varian `user-tags`, `user-ratings`, `user-genres` butuh auth).
- Relasi: `area-rels`, `artist-rels`, `event-rels`, `instrument-rels`,
  `label-rels`, `place-rels`, `recording-rels`, `release-rels`,
  `release-group-rels`, `series-rels`, `url-rels`, `work-rels`
  (semua entitas kecuali genre).
- Per entitas, contoh: artist → `recordings`, `releases`,
  `release-groups`, `works`; label → `releases`; recording → `releases`,
  `release-groups`, `isrcs`, `artist-credits`; release → `collections`,
  `labels`, `recordings`, `release-groups`, `media`, `discids`,
  `artist-credits`; release-group → `releases`, `artist-credits`;
  collection → `user-collections` (termasuk privat, butuh auth).

## Endpoint yang dipakai scraper

Search per entitas (enumerasi `query=*` atau query Lucene terarah):

```
GET /ws/2/<entity>?query=<Lucene>&limit=100&offset=<n>&fmt=json
GET /ws/2/genre/all?limit=100&offset=<n>&fmt=json
```

Entitas yang dipanen: artist, release-group, release, recording, label,
work, area, place, event, instrument, series, genre. `url` tidak dipanen
(tidak bermakna berdiri sendiri), non-inti tidak dipanen (data user).

Catatan skala: artist saja 3.064.443 entri = ±30.645 halaman pada
limit 100 dan jeda 1,1 detik ≈ 9,4 jam; recording jauh lebih besar.
Untuk salinan penuh pakai dump resmi (di bawah), bukan API.

## Auth, submission, dan permukaan private

- OAuth2 di `musicbrainz.org/oauth2/authorize` + token endpoint;
  auth hanya untuk data user dan submission, bukan baca publik.
- Submission (butuh auth, scraper tidak memakai): `POST /ws/2/rating`,
  `POST /ws/2/tag`, `POST /ws/2/recording` (ISRC), barcode release,
  dan pengelolaan isi `collection` user.
- Private dalam arti data user: koleksi privat, `user-tags`/
  `user-ratings`/`user-genres`. Tidak ada API internal terpisah yang
  diketahui; server MusicBrainz sendiri open source.

## Cover Art Archive (layanan terkait)

Base `https://coverartarchive.org`, tanpa key, dikunci MBID:

- `GET /release/<MBID>` — daftar JSON semua artwork release
- `GET /release-group/<MBID>` — daftar JSON artwork release-group
- `GET /release/<MBID>/front` (juga `/back`, `/<image-id>`) — redirect gambar
- Sufiks `-250`, `-500`, `-1200` untuk thumbnail
- `404` = tidak ada artwork untuk MBID itu

## Dump & live data feed (MetaBrainz)

- Dump PostgreSQL dan JSON per entitas diterbitkan **dua kali seminggu**
  (area, artist, event, instrument, label, place, recording, release,
  release-group, series, work); ini jalur resmi salinan penuh.
- Live data feed (replication packet + incremental JSON dump per jam)
  di `metabrainz.org/api/musicbrainz/...` butuh access token dari profil
  MetaBrainz; token tidak pernah ditulis ke repo.

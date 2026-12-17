# Endpoint Coomer

Audit 9 Desember 2026. Sumber peta: bundle frontend resmi
(`assets/index-*.js`, rute dan panggilan `fetch` ke `/api/v1` dan `/api/v2`)
dan spesifikasi OpenAPI "Kemono API" versi 1.3.0 yang tertanam di chunk
dokumentasi (`assets/api-*.js`, halaman `/documentation/api`).
Total terpetakan: **60 operasi** (51 dari spesifikasi tertanam + 9 tambahan
yang hanya ada di panggilan frontend). ✅ = terverifikasi live tanpa login
pada 9 Desember 2026; 🔍 = ditemukan di kode/spesifikasi, belum diuji;
🔒 = permukaan akun/importer, dicatat keberadaannya saja.

## Catatan umum

- Base API: `https://coomer.st/api/v1` (admin: `/api/v2`).
- Frontend resmi mengirim header `Accept: text/css` pada semua panggilan
  API v1; tanpa header itu server menjawab **403** (terverifikasi live).
  Dengan header tersebut endpoint publik menjawab JSON (kadang gzip).
- Layanan kreator di Coomer: `onlyfans`, `fansly`, `candfans`
  (dari bundle frontend dan katalog live).
- `robots.txt`: `User-agent: *`, `Allow: /`. Tidak ada sitemap
  (`/sitemap.xml` menjawab halaman SPA yang sama dengan `/`).
- Sampel disimpan apa adanya sesuai aturan sampel baru
  2026-12-09: seluruh 22 sampel diambil ulang pada 9 Desember 2026
  dan kini memuat respons utuh tanpa disamarkan dan tanpa potongan
  jumlah item — termasuk URL media, path/nama file, judul/teks
  konten post, embed, isi komentar/pengumuman, username komentator,
  URL akun tertaut, dan field `file`/`attachments`/`previews`/
  `videos` lengkap. Riwayat: versi sampel sebelumnya pada hari
  yang sama dibatasi hingga 25 item per daftar dan nilai-nilai
  konten di atas disamarkan. Tidak ada berkas media yang diunduh;
  yang disimpan hanya respons API-nya.
- Katalog kreator terverifikasi live lewat `GET /api/v1/creators`:
  **220.004 kreator** (onlyfans 210.758, fansly 9.190, candfans 56),
  respons ±26,8 MB. Jalur kedua dari spesifikasi, `GET /api/v1/creators.txt`,
  menjawab **404**, jadi total katalog hanya terverifikasi satu jalur.
- `GET /api/v1/posts` melaporkan `true_count` 106.720.558 post,
  `count` dibatasi 50.000, halaman berisi 50 post.

## Terverifikasi live (publik, tanpa login)

| Metode | Path | Parameter | Bentuk respons | Sampel |
|---|---|---|---|---|
| GET | `/api/v1/creators` | — | array 220.004 kreator: `id, name, service, favorited, updated, indexed` | `creators.json` |
| GET | `/api/v1/posts` | `o` (offset), `q`, `tag` | `{count, true_count, posts[50]}` | `posts.json` |
| GET | `/api/v1/posts/popular` | `date`, `period` (`recent/day/week/month`), `o` | array 50 post | `posts_popular.json` |
| GET | `/api/v1/posts/tags` | — | array 2.000 `{tag, post_count}` | `posts_tags.json` |
| GET | `/api/v1/posts/random` | — | `{service, artist_id, post_id}` | `posts_random.json` |
| GET | `/api/v1/artists/random` | — | `{service, artist_id}` | `artists_random.json` |
| GET | `/api/v1/app_version` | — | hash commit (teks) | `app_version.json` |
| GET | `/api/v1/shares` | `o` | `{shares, total}` | `shares.json` |
| GET | `/api/v1/{service}/user/{creator_id}/profile` | — | `id, name, service, public_id, relation_id, indexed, updated, post_count, dm_count, share_count, chat_count` | `creator_profile.json` |
| GET | `/api/v1/{service}/user/{creator_id}/posts` | `o`, `q`, `tag` | array post (sampel respons utuh satu halaman) | `creator_posts.json` |
| GET | `/api/v1/{service}/user/{creator_id}/announcements` | — | array | `creator_announcements.json` |
| GET | `/api/v1/{service}/user/{creator_id}/links` | — | array akun tertaut | `creator_links.json` |
| GET | `/api/v1/{service}/user/{creator_id}/tags` | — | array | `creator_tags.json` |
| GET | `/api/v1/{service}/user/{creator_id}/recommended` | — | array (hanya di frontend, tidak di spesifikasi) | `creator_recommended.json` |
| GET | `/api/v1/{service}/user/{creator_id}/post/{post_id}` | — | `{post, attachments, previews, videos, props}` (sampel respons utuh apa adanya) | `post_detail.json` |
| GET | `/api/v1/{service}/post/{post_id}` | — | `{service, artist_id, post_id}` (lookup kreator pemilik post) | `post_detail_no_creator.json` |
| GET | `/api/v1/{service}/user/{creator_id}/post/{post_id}/comments` | — | array komentar (sampel respons utuh; saat pengambilan ulang tetap 0 komentar) | `post_comments.json` |
| GET | `/api/v1/{service}/user/{creator_id}/shares` | — | `{shares, total}` (sampel total 0) | `creator_shares.json` |
| GET | `/api/v1/{service}/user/{creator_id}/fancards` | — | array (sampel kosong untuk kreator onlyfans) | `creator_fancards.json` |
| GET | `/api/v1/{service}/user/{creator_id}/post/{post_id}/revisions` | — | **404** pada post uji (tidak ada revisi/endpoint tidak menjawab daftar) | `post_revisions.json` |
| GET | `/api/v1/account` | — | **401** tanpa login (penetapan batas) | `account_unauthorized.json` |
| GET | `/api/v1/creators.txt` | — | **404** (jalur spesifikasi sudah mati) | `creators_txt.json` |

## Ditemukan di kode/spesifikasi, belum diuji (publik)

| Metode | Path | Catatan |
|---|---|---|
| GET | `/api/v1/{service}/user/{creator_id}/post/{post_id}/revision/{revision_id}` | satu revisi; belum teruji — daftar revisi post uji menjawab 404, tidak ada revision_id nyata |
| GET | `/api/v1/{service}/user/{creator_id}/dms` | DM kreator; konten, sengaja tidak diuji (batas metadata) |
| GET | `/api/v1/share/{share_id}` | satu share; belum teruji — shares global dan per kreator total 0, tidak ada share_id nyata |
| GET | `/api/v1/dms` | daftar DM (`o`, `q`); konten, sengaja tidak diuji |
| GET | `/api/v1/discord/server/{server_id}` | hanya di frontend; belum teruji — tidak ada server_id nyata dari data publik |
| GET | `/api/v1/discord/channel/{channel_id}` | `o` offset; belum teruji — tidak ada channel_id nyata |
| GET | `/api/v1/discord/channel/lookup/{discord_server}` | lookup channel; belum teruji — tidak ada nama server nyata |
| GET | `/api/v1/search_hash/{file_hash}` | lookup file dari hash; tautan file, sengaja tidak diuji |
| GET | `/api/v2/file/{file_hash}` | info file; sengaja tidak diuji |
| GET | `/api/v1/importer/logs/{import_id}` | status impor; belum teruji — tidak ada import_id nyata, tidak menebak |

## Permukaan akun/importer (🔒 dicatat saja, tidak diuji)

- Auth: `POST /api/v1/authentication/register`, `POST /api/v1/authentication/login`,
  `POST /api/v1/authentication/logout`.
- Akun: `GET /api/v1/account` (401 tanpa login, terverifikasi),
  `POST /api/v1/account/change_password`, `POST /api/v1/account/change_username`
  (frontend saja), `GET /api/v1/account/notifications`,
  `GET|POST /api/v1/account/keys`, `GET /api/v1/account/favorites` (`type=artist|post`),
  `GET /api/v1/account/posts/upload`, `GET|POST /api/v1/account/review_dms`,
  `GET /api/v1/has_pending_dms`.
- Favorit: `POST|DELETE /api/v1/favorites/post/{service}/{creator_id}/{post_id}`,
  `POST|DELETE /api/v1/favorites/creator/{service}/{creator_id}`
  (DELETE hanya di frontend).
- Moderator/admin: `GET /api/v1/account/moderator/tasks/creator_links`,
  `POST /api/v1/account/moderator/creator_link_requests/{id}/approve|reject`,
  `GET /api/v2/account/administrator/accounts[/{page}]`,
  `GET|PATCH /api/v2/account/administrator/account/{account_id}`,
  `PUT /api/v2/account/flags/post`.
- Importer: `POST /api/v1/importer/submit` (mengirim kredensial layanan
  pihak ketiga; tidak dilakukan), `POST /api/v1/{service}/user/{creator_id}/links/new`
  (frontend POST; spesifikasi mencatat GET — selisih dicatat apa adanya),
  `POST /api/v1/{service}/user/{creator_id}/post/{post}/flag`.

## Halaman frontend (rute SPA)

`/`, `/artists`, `/artists/updated`, `/artists/random`, `/posts`,
`/posts/popular`, `/posts/tags`, `/posts/random`, `/dms`, `/shares`,
`/share/:share_id`, `/search_hash`, `/importer`, `/documentation/api`,
`/{service}/user/{creator_id}` dan subhalamannya, `/account/*`,
`/authentication/login|register`. Host media terpisah (`n1`–`n4.coomer.st`)
ada di bundle; tidak dipetakan isinya dan tidak diunduh.

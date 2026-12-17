# MangaDex API — Peta Endpoint (dari spesifikasi OpenAPI resmi)

Dipetakan 2026-12-04 dari spesifikasi OpenAPI resmi MangaDex
(`https://api.mangadex.org/docs/static/api.yaml`, OpenAPI 3.0.3, versi API
5.13.1; salinan lokal di `data/openapi.yaml`). Basis:
`https://api.mangadex.org` (server kedua: `https://api.mangadex.dev`).

Total **113 operasi** dalam 22 grup tag. Berbeda dengan Clash of Clans,
mayoritas endpoint baca bersifat **publik tanpa kunci/token apa pun**;
autentikasi (Bearer token dari login) hanya untuk aksi tulis dan data
milik akun. Kolom "Auth" di bawah mengikuti kolom `security` di spec,
dengan koreksi hasil uji live bila spec dan praktik berbeda (ditandai ★).

Sumber & verifikasi: daftar route adalah isi spec resmi apa adanya; 25
keluarga endpoint publik sudah diverifikasi dengan sample data nyata
(lihat `data/samples/` dan README.md). Endpoint auth-only **tidak
dieksekusi** — tidak ada kredensial yang dipakai atau disimpan proyek ini.

## Aturan umum

- ID semua entitas adalah UUID v4.
- Paginasi daftar: `limit` (integer, default 10, maks. 100) + `offset`
  (integer). Respons koleksi berbentuk
  `{"result":"ok","response":"collection","data":[...],"limit":..,"offset":..,"total":..}`.
- Ekspansi relasi: parameter `includes[]` (mis. `author`, `artist`,
  `cover_art`, `scanlation_group`, `user`, `manga`) menyisipkan objek
  terkait di field `relationships` tiap entitas.
- Urutan: parameter `order` sebagai objek query, mis.
  `order[publishAt]=desc`, `order[followedCount]=desc`.
- Filter waktu: `createdAtSince`, `updatedAtSince`, `publishAtSince`
  (format datetime `YYYY-MM-DDTHH:mm:ss`).
- `contentRating[]`: `safe`, `suggestive`, `erotica`, `pornographic`.
  Default daftar publik biasanya hanya `safe`+`suggestive`.
- Error baku: `{"result":"error","errors":[{"id","status","title","detail"}]}`.
- Rate limit: patuhi ±5 req/detik global (proyek ini memakai <3/detik);
  `/at-home/server/{chapterId}` lebih ketat dan hasilnya **tidak boleh
  di-cache >30 menit** menurut aturan MangaDex.

## Infrastructure (1)

### `GET /ping`
Healthcheck. Tanpa parameter. Auth: tidak.
- Respons 200: teks polos `pong` (bukan JSON; sample di `data/raw/ping.txt`).

## Manga (21)

### `GET /manga`
Daftar/cari manga. Auth: tidak. Sample: `manga_list`.
- Parameter kunci: `limit`, `offset`, `title` (string), `authorOrArtist`
  (UUID), `authors[]`, `artists[]` (array UUID), `year`, `includedTags[]`,
  `excludedTags[]` + `includedTagsMode`/`excludedTagsMode` (`AND`/`OR`),
  `status[]` (`ongoing`/`completed`/`hiatus`/`cancelled`),
  `originalLanguage[]`, `availableTranslatedLanguage[]`,
  `publicationDemographic[]` (`shounen`/`shoujo`/`josei`/`seinen`),
  `ids[]` (maks. 100), `contentRating[]`, `createdAtSince`,
  `updatedAtSince`, `order`, `includes[]`, `hasAvailableChapters` (`0`/`1`),
  `group` (UUID grup).

### `POST /manga`
Buat draft manga baru. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `GET /manga/{id}`
Satu manga. Auth: tidak. Sample: `manga_by_id`.
- Parameter: `id` (path, wajib), `includes[]`.

### `PUT /manga/{id}`
Perbarui manga. Auth: **wajib**. Body JSON (wajib menyertakan `version`).
Tidak dieksekusi.

### `DELETE /manga/{id}`
Hapus manga. Auth: **wajib**. Tidak dieksekusi.

### `GET /manga/{id}/feed`
Feed chapter satu manga (daftar chapter). Auth: tidak. Sample: `manga_feed`.
- Parameter kunci: `limit`, `offset`, `translatedLanguage[]`,
  `originalLanguage[]`, `contentRating[]`, `excludedGroups[]`,
  `excludedUploaders[]`, `includeFutureUpdates`, `includeEmptyPages`,
  `includeFuturePublishAt`, `includeExternalUrl`, `includeUnavailable`,
  `createdAtSince`, `updatedAtSince`, `publishAtSince`, `order`
  (mis. `order[volume]`, `order[chapter]`, `order[publishAt]`), `includes[]`.

### `GET /manga/{id}/aggregate`
Agregat volume→chapter satu manga (peta nomor chapter ke ID). Auth: tidak.
Sample: `manga_aggregate`.
- Parameter: `translatedLanguage[]`, `groups[]`, `includeUnavailable`.

### `GET /manga/{id}/recommendation`
Hingga 20 rekomendasi manga mirip. Auth: tidak. Sample: `manga_recommendation`.
- Parameter: `includes[]`, `order`, `contentRating[]`.

### `GET /manga/random`
Satu manga acak. Auth: tidak. Sample: `manga_random`.
- Parameter: `includes[]`, `contentRating[]`, `includedTags[]`,
  `includedTagsMode`, `excludedTags[]`, `excludedTagsMode`.

### `GET /manga/tag`
Daftar semua tag (genre, tema, format, konten). Auth: tidak.
Sample: `manga_tag_list` (77 tag saat pengambilan).
- Tanpa parameter.

### `GET /manga/{mangaId}/relation`
Daftar relasi antar-manga (prequel, sequel, spin-off, dll.). Auth: tidak.
Sample: `manga_relation_list`.
- Parameter: `mangaId` (path, wajib), `includes[]`.

### `POST /manga/{mangaId}/relation`
Buat relasi manga. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /manga/{mangaId}/relation/{id}`
Hapus relasi manga. Auth: **wajib**. Tidak dieksekusi.

### `POST /manga/{id}/follow`
Follow manga. Auth: **wajib**. Tidak dieksekusi.

### `DELETE /manga/{id}/follow`
Unfollow manga. Auth: **wajib**. Tidak dieksekusi.

### `GET /manga/status`
Semua status baca manga milik user login. Auth: **wajib**.
- Parameter: `status` (query, filter status). Tidak dieksekusi.

### `GET /manga/{id}/status`
Status baca satu manga milik user login. Auth: **wajib**. Tidak dieksekusi.

### `POST /manga/{id}/status`
Ubah status baca (`reading`, `on_hold`, `plan_to_read`, `dropped`,
`re_reading`, `completed`, atau null). Auth: **wajib**. Body JSON.
Tidak dieksekusi.

### `GET /manga/draft`
Daftar draft manga milik user login. Auth: **wajib**. Tidak dieksekusi.

### `GET /manga/draft/{id}`
Satu draft manga. Auth: **wajib**. Tidak dieksekusi.

### `POST /manga/draft/{id}/commit`
Kirim draft manga untuk dimoderasi. Auth: **wajib**. Tidak dieksekusi.

## Chapter (4)

### `GET /chapter`
Daftar/cari chapter lintas manga. Auth: tidak. Sample: `chapter_list`.
- Parameter kunci: `limit`, `offset`, `ids[]`, `title`, `groups[]`
  (UUID grup), `uploader` (UUID user), `manga` (UUID manga), `volume[]`,
  `chapter` (nomor), `translatedLanguage[]`, `originalLanguage[]`,
  `contentRating[]`, `excludedGroups[]`, `excludedUploaders[]`,
  `includeFutureUpdates`, `includeEmptyPages`, `includeFuturePublishAt`,
  `includeExternalUrl`, `externalUrl`, `excludeExternalUrl`,
  `includeUnavailable`, `createdAtSince`, `updatedAtSince`,
  `publishAtSince`, `order`, `includes[]`.

### `GET /chapter/{id}`
Satu chapter. Auth: tidak. Sample: `chapter_by_id`.
- Parameter: `id` (path, wajib), `includes[]`.

### `PUT /chapter/{id}`
Perbarui chapter. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /chapter/{id}`
Hapus chapter. Auth: **wajib**. Tidak dieksekusi.

## AtHome (1)

### `GET /at-home/server/{chapterId}`
Minta node MangaDex@Home untuk satu chapter: mengembalikan `baseUrl`,
`chapter.hash`, `chapter.data` (halaman kualitas penuh) dan
`chapter.dataSaver` (halaman terkompres). URL halaman dibentuk sebagai
`{baseUrl}/data/{hash}/{filename}` atau `{baseUrl}/data-saver/{hash}/{filename}`.
Auth: tidak. Sample: `at_home_server` (JSON saja — gambar halaman **tidak**
diunduh proyek ini).
- Parameter: `chapterId` (path, wajib), `forcePort443` (boolean, query).

## Cover (5)

### `GET /cover`
Daftar cover art. Auth: tidak. Sample: `cover_list`.
- Parameter kunci: `limit`, `offset`, `manga[]` (UUID manga), `ids[]`,
  `uploaders[]`, `locales[]`, `order` (mis. `order[volume]`), `includes[]`.
- URL gambar dibentuk dari `attributes.fileName`:
  `https://uploads.mangadex.org/covers/{mangaId}/{fileName}` (varian
  `.256.jpg` / `.512.jpg` untuk thumbnail).

### `GET /cover/{mangaOrCoverId}`
Satu cover (path menerima UUID cover atau UUID manga untuk cover utama).
Auth: tidak. Sample: `cover_by_id`.
- Parameter: `includes[]`.

### `POST /cover/{mangaOrCoverId}`
Upload cover (multipart). Auth: **wajib**. Tidak dieksekusi.

### `PUT /cover/{mangaOrCoverId}`
Edit cover. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /cover/{mangaOrCoverId}`
Hapus cover. Auth: **wajib**. Tidak dieksekusi.

## Author (5)

Author dan artist adalah entitas yang sama di MangaDex (tipe `author`);
kolom peran dibedakan dari relasi pada manga.

### `GET /author`
Daftar/cari author. Auth: tidak. Sample: `author_list`.
- Parameter kunci: `limit`, `offset`, `ids[]`, `name`, `order`, `includes[]`.

### `GET /author/{id}`
Satu author/artist. Auth: tidak. Sample: `author_by_id`, `artist_by_id`.
- Parameter: `id` (path, wajib), `includes[]` (mis. `manga`).

### `POST /author`
Buat author. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `PUT /author/{id}`
Perbarui author. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /author/{id}`
Hapus author. Auth: **wajib**. Tidak dieksekusi.

## ScanlationGroup (7)

### `GET /group`
Daftar/cari grup scanlation. Auth: tidak. Sample: `group_list`.
- Parameter kunci: `limit`, `offset`, `ids[]`, `name`, `focusedLanguage`,
  `includes[]`, `order`.

### `GET /group/{id}`
Satu grup. Auth: tidak. Sample: `group_by_id`.
- Parameter: `id` (path, wajib), `includes[]` (mis. `leader`, `members`).

### `POST /group`
Buat grup. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `PUT /group/{id}`
Perbarui grup. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /group/{id}`
Hapus grup. Auth: **wajib**. Tidak dieksekusi.

### `POST /group/{id}/follow`
Follow grup. Auth: **wajib**. Tidak dieksekusi.

### `DELETE /group/{id}/follow`
Unfollow grup. Auth: **wajib**. Tidak dieksekusi.

## User (5)

### `GET /user/{id}`
Profil publik satu user (username, roles, level). Auth: tidak.
Sample: `user_by_id`.
- Parameter: `id` (path, wajib).

### `GET /user`
Daftar/cari user. Auth: **wajib** (khusus staf/admin dalam praktiknya).
- Parameter: `limit`, `offset`, `ids[]`, `username`, `order`.
  Tidak dieksekusi.

### `GET /user/me`
Profil user yang sedang login. Auth: **wajib**. Tidak dieksekusi.

### `DELETE /user/{id}`
Hapus user. Auth: **wajib**. Tidak dieksekusi.

### `POST /user/delete/{code}`
Setujui penghapusan user dengan kode konfirmasi. Spec menandainya tanpa
auth (kode berperan sebagai kredensial). **Tidak dieksekusi** — bersifat
destruktif.

## CustomList (10)

### `GET /list/{id}`
Satu custom list publik. Auth: tidak (spec). Sample: **belum terambil** —
8 user yang terantai dari sample chapter/grup tidak memiliki list publik
(lihat README).
- Parameter: `id` (path, wajib).

### `GET /user/{id}/list`
Daftar custom list publik milik satu user. Auth: tidak.
Sample: `user_public_lists` (hasil kosong pada user terantai).
- Parameter: `limit`, `offset`.

### `GET /user/list`
Daftar custom list milik user login. Auth: **wajib**. Tidak dieksekusi.

### `POST /list`
Buat custom list. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `PUT /list/{id}`
Perbarui custom list. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /list/{id}`
Hapus custom list. Auth: **wajib**. Tidak dieksekusi.

### `POST /list/{id}/follow`
Follow custom list. Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /list/{id}/follow`
Unfollow custom list. Auth: **wajib**. Tidak dieksekusi.

### `POST /manga/{id}/list/{listId}`
Tambahkan manga ke custom list. Auth: **wajib**. Tidak dieksekusi.

### `DELETE /manga/{id}/list/{listId}`
Keluarkan manga dari custom list. Auth: **wajib**. Tidak dieksekusi.

## Feed (2)

### `GET /list/{id}/feed`
Feed chapter dari semua manga dalam satu custom list. Auth: tidak (spec).
Sample: **belum terambil** (alasan sama seperti `GET /list/{id}`).
- Parameter: sama seperti feed manga (`translatedLanguage[]`, `order`,
  `includes[]`, paginasi, dll.).

### `GET /user/follows/manga/feed`
Feed chapter dari manga yang difollow user login. Auth: **wajib**.
Tidak dieksekusi.

## Statistics (6) ★

Spec menandai keenamnya butuh auth, tetapi uji live 2026-12-04 membuktikan
semuanya menjawab **200 tanpa token** — spec tertinggal dari praktik.
Berisi rating rata-rata + distribusi skor (bayesian), jumlah follow,
komentar (thread forum), dan view per entitas.

### `GET /statistics/manga/{uuid}`
Statistik satu manga. Auth: spec wajib ★ praktik publik.
Sample: `statistics_manga`.

### `GET /statistics/manga`
Statistik banyak manga sekaligus. Auth: spec wajib ★ praktik publik.
Sample: `statistics_manga_batch`.
- Parameter: `manga[]` (query, wajib, array UUID).

### `GET /statistics/group/{uuid}`
Statistik satu grup scanlation. Auth: spec wajib ★ praktik publik.
Sample: `statistics_group`.

### `GET /statistics/group`
Statistik banyak grup. Auth: spec wajib ★ praktik publik.
- Parameter: `group[]` (query, wajib, array UUID).

### `GET /statistics/chapter/{uuid}`
Statistik satu chapter. Auth: spec wajib ★ praktik publik.
Sample: `statistics_chapter`.

### `GET /statistics/chapter`
Statistik banyak chapter. Auth: spec wajib ★ praktik publik.
- Parameter: `chapter[]` (query, wajib, array UUID).

## Rating (3)

### `GET /rating`
Rating manga milik user login. Auth: **wajib**.
- Parameter: `manga` (query, UUID). Tidak dieksekusi.

### `POST /rating/{mangaId}`
Buat/ubah rating (1–10). Auth: **wajib**. Body JSON. Tidak dieksekusi.

### `DELETE /rating/{mangaId}`
Hapus rating. Auth: **wajib**. Tidak dieksekusi.

## Report (3)

### `GET /report/reasons/{category}`
Daftar alasan laporan per kategori (`manga`, `chapter`, `comment`,
`author`, `scanlation_group`, `user`, dll.). Spec menandai auth ★ praktik
publik (terverifikasi 200 tanpa token untuk kategori `manga`).
Sample: `report_reasons_manga`.

### `GET /report`
Daftar laporan yang dibuat user login. Auth: **wajib**.
- Parameter: `limit`, `offset`, `category`, `reasonId`, `objectId`,
  `status`, `order`, `includes[]`. Tidak dieksekusi.

### `POST /report`
Buat laporan baru. Auth: **wajib**. Body JSON. Tidak dieksekusi.

## Follows (8) — semua Auth: **wajib**, tidak dieksekusi

### `GET /user/follows/manga`
Daftar manga yang difollow user login (`limit`, `offset`, `includes[]`).

### `GET /user/follows/manga/{id}`
Cek apakah user login memfollow manga ini.

### `GET /user/follows/group`
Daftar grup yang difollow user login (`limit`, `offset`, `includes[]`).

### `GET /user/follows/group/{id}`
Cek apakah user login memfollow grup ini.

### `GET /user/follows/user`
Daftar user yang difollow user login (`limit`, `offset`).

### `GET /user/follows/user/{id}`
Cek apakah user login memfollow user ini.

### `GET /user/follows/list`
Daftar custom list yang difollow user login (`limit`, `offset`).

### `GET /user/follows/list/{id}`
Cek apakah user login memfollow custom list ini.

## ReadMarker (4) — semua Auth: **wajib**, tidak dieksekusi

### `GET /manga/read`
Penanda chapter terbaca untuk banyak manga (`ids[]`, `grouped`).

### `GET /manga/{id}/read`
Penanda chapter terbaca untuk satu manga.

### `POST /manga/{id}/read`
Perbarui penanda terbaca secara batch (body JSON; query `updateHistory`).

### `GET /user/history`
Riwayat baca user login.

## Authentication (4)

### `POST /auth/login`
Login dengan username/email + password (body JSON) → `token.session`
(berlaku ±15 menit) + `token.refresh` (±30 hari). Ini endpoint penerbit
token; **tidak dieksekusi** (proyek ini tanpa kredensial).

### `POST /auth/refresh`
Tukar refresh token menjadi session token baru (body JSON).
**Tidak dieksekusi**.

### `GET /auth/check`
Cek himpunan izin (permissions) token saat ini. Auth: **wajib**.
Tidak dieksekusi.

### `POST /auth/logout`
Logout / cabut token. Auth: **wajib**. Tidak dieksekusi.

## ApiClient (7) — semua Auth: **wajib**, tidak dieksekusi

Kelola API client (OAuth) milik akun untuk aplikasi pihak ketiga.

### `GET /client`
Daftar API client sendiri (`limit`, `offset`, `state`, `name`,
`includes[]`, `order`).

### `POST /client`
Buat API client (body JSON).

### `GET /client/{id}`
Satu API client (`includes[]`).

### `POST /client/{id}`
Edit API client (body JSON).

### `DELETE /client/{id}`
Hapus API client (query `version`).

### `GET /client/{id}/secret`
Ambil secret API client.

### `POST /client/{id}/secret`
Regenerasi secret API client.

## Upload (9) — semua Auth: **wajib**, tidak dieksekusi

Alur upload chapter: mulai sesi → unggah gambar per file → commit dengan
metadata chapter → (atau abandon).

### `GET /upload`
Sesi upload user saat ini.

### `POST /upload/begin`
Mulai sesi upload baru (body JSON: daftar grup + manga).

### `POST /upload/begin/{chapterId}`
Mulai sesi edit untuk chapter yang sudah ada.

### `POST /upload/{uploadSessionId}`
Unggah gambar ke sesi (multipart, satu file per panggilan).

### `POST /upload/{uploadSessionId}/commit`
Commit sesi dan tetapkan data chapter (body JSON).

### `DELETE /upload/{uploadSessionId}`
Batalkan (abandon) sesi upload.

### `DELETE /upload/{uploadSessionId}/{uploadSessionFileId}`
Hapus satu gambar dari sesi.

### `DELETE /upload/{uploadSessionId}/batch`
Hapus sekumpulan gambar dari sesi (body JSON).

### `POST /upload/check-approval-required`
Cek apakah manga/locale tertentu butuh persetujuan moderator untuk user ini.

## Settings (5) — semua Auth: **wajib**, tidak dieksekusi

### `GET /settings`
Pengaturan user login.

### `POST /settings`
Buat/perbarui pengaturan user (body JSON).

### `GET /settings/template`
Template pengaturan versi terbaru.

### `POST /settings/template`
Buat template pengaturan baru.

### `GET /settings/template/{version}`
Template pengaturan menurut nomor versi (path `version`, wajib).

## Captcha (1)

### `POST /captcha/solve`
Kirim jawaban captcha (dibutuhkan saat aksi tertentu memicu tantangan).
Auth: **wajib**. Body JSON. Tidak dieksekusi.

## Forums (1)

### `POST /forums/thread`
Buat thread forum baru (dipakai untuk membuka thread komentar entitas).
Auth: **wajib**. Body JSON. Tidak dieksekusi.

## Legacy (1)

### `POST /legacy/mapping`
Petakan ID numerik lama (sistem pre-2021) ke UUID untuk `manga`, `chapter`,
`group`, `author`, `tag`, `user` (body JSON: `{"type": "...", "ids": [...]}`).
Spec menandainya publik. **Sample gagal**: dua kali percobaan tidak
menjawab dalam 60–90 detik dari lingkungan ini (layanan legacy sangat
lambat); tidak ada data yang disimpan untuk endpoint ini.

## Yang TIDAK ada di API ini

- Tidak ada endpoint unduh gambar halaman secara langsung selain pola URL
  MangaDex@Home di atas, dan tidak ada streaming/DRM (gambar chapter
  memang publik per desain MangaDex).
- Tidak ada endpoint pembayaran/premium — MangaDex gratis; tidak ada
  konsep langganan berbayar di API.
- Tidak ada notifikasi push/email di API publik; yang ada hanya feed.
- Komentar tidak punya endpoint REST sendiri — komentar hidup di forum
  (thread per entitas, lihat grup Forums dan field statistik
  `comments.replies`).

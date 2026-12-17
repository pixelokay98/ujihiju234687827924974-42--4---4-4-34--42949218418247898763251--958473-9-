# SURFACE — Peta Permukaan Nekopoi (nekopoi.care)

Audit: 2026-12-05 · Tanpa akun/cookie · Semua temuan dari respons nyata, sample di `data/samples/` (44 berkas).

## Ringkasan verdict

Nekopoi adalah **WordPress** (nama situs "NekoPoi", deskripsi "AV Hentai Subtitle
Indonesia") dengan dua lapisan data:

1. **WP REST API standar** (`/wp-json/wp/v2/`) — terbuka lebar untuk baca:
   9.558 post, 13.608 media, taksonomi lengkap. Tapi konten post WP **hanya
   berisi blok info teks** — tidak ada embed player, tidak ada link unduh,
   tidak ada gambar di dalam `content.rendered`.
2. **API kustom plugin** di namespace acak
   `/wp-json/F2fLJczDN8brzwYZ10yLkHopWiajORxHM7teaUIuJK3rAYx3RNAu44AXcTM7b191lMNRuNSDMg9sswLfIHH1Mb/api/`
   — **di sinilah data berharganya**: seri sebagai entitas terstruktur
   (metadata + daftar episode), URL streaming, dan link unduh per resolusi,
   semuanya JSON rapi. Kemungkinan besar API ini melayani aplikasi/mirror
   resmi situs. Namespace acak ini adalah satu-satunya "kunci" — tanpa tahu
   string-nya, API ini tidak tertebak (tapi tercantum terbuka di indeks
   `/wp-json/`).

**Strategi panen yang benar:** enumerasi via WP REST atau custom `/all`,
detail episode via custom `/post2`, metadata seri via custom `/series`.
Parsing HTML konten WP hanya perlu untuk blok info (sinopsis/genre/durasi/
ukuran) — dan sebagian besar itu pun sudah terstruktur di API kustom.

---

## 1. WP REST API standar

Indeks `/wp-json/`: **149 routes**, namespace: `oembed/1.0`, `aios/v1`
(onboarding plugin keamanan), `wp/v2`, `wp-site-health/v1`,
`wp-block-editor/v1`, `wp-abilities/v1`, + namespace kustom di §3.
`/sitemap.xml` → **404** (tidak ada sitemap XML).

### Post types (`/wp-json/wp/v2/types`) + total

Tidak ada custom post type publik — hanya bawaan WP:

| rest_base | Total (X-WP-Total) | Status anonim | Catatan |
|---|---|---|---|
| `posts` | **9.558** | 200 | Satu-satunya tipe konten nyata |
| `pages` | 10 | 200 | Lihat daftar di bawah |
| `media` | **13.608** | 200 | Attachment gambar |
| `blocks` | 0 | 200 | Kosong |
| `navigation` | 1 | 200 | — |
| `menu-items` | — | **401** | Butuh auth |
| `templates` | — | **401** | Butuh auth |
| `template-parts` | — | **401** | Butuh auth |
| `font-families` | — | **401** | Butuh auth |
| `global-styles` | — | **404** | — |

Pages (10): `hentai-list`, `jav-list`, `ongoing`, `popular-hentai`,
`genre-list`, `jadwal-new-hentai`, `2d-animation`, `privacy-policy`,
`ad-native-wide`, `2257-2`. Konten `content.rendered` halaman-halaman list
**kosong** (dirender template tema, bukan isi post).

### Taksonomi (`/wp-json/wp/v2/taxonomies`)

Hanya 4: `category`, `post_tag`, `nav_menu`, `wp_pattern_category`.
Tidak ada taksonomi kustom.

**Categories — 7 istilah** (hierarkis, semua parent=0):

| id | slug | count |
|---|---|---|
| 2 | `hentai` | 2.887 |
| 81 | `3d-hentai` | 2.564 |
| 4 | `jav` | 2.295 |
| 682 | `2d-animation` | 2.042 |
| 1 | `jav-cosplay` | 292 |
| 597 | `jav-sub-indo` | 115 |
| 3 | `info` | 21 |

Jumlah count (10.216) > total post karena satu post bisa multi-kategori.

**Tags — 496 istilah** (`post_tag`). Berisi campuran genre, nama aktris JAV,
dan nama karakter. Banyak tag dengan count=0 (sisa impor). Daftar lengkap:
`GET /wp-json/wp/v2/tags?per_page=100` (5 halaman).

**"Genre" versi situs = subset kurasi dari tags:** API kustom `/genres`
mengembalikan **78 genre** yang term_id-nya adalah term_id `post_tag`
(terverifikasi: id 39 = "Anal", 33 = "Big Oppai" — identik di `/genres`,
di `info_meta.genre` seri, dan di taksonomi tags).

### Uji endpoint standar lain

| Endpoint | Status | Hasil |
|---|---|---|
| `GET /wp/v2/search?search=naruto` | 200 | Berfungsi; hasil type/subtype `post` |
| `GET /wp/v2/media?per_page=100` | 200 | Terbuka penuh; `source_url` di `nekopoi.care/wp-content/uploads/...`, sizes: thumbnail/medium/medium_large/large/full |
| `GET /wp/v2/users` | 200 | **Terbuka** — 2 user: id 230462 `Nekopoi` (penulis semua post sample), id 230463 `neko poi` |
| `GET /wp/v2/users/me` | 401 | `rest_not_logged_in` |
| `GET /wp/v2/settings` | 401 | Ditutup untuk anonim |
| `GET /wp/v2/comments` | 200 | Terbuka tapi **total 0** di seluruh situs; `comment_status` post = `closed` |
| `GET /wp/v2/statuses` | 200 | Hanya `publish` yang terlihat anonim |
| `GET /wp/v2/menus` | 401 | Ditutup |
| `GET /oembed/1.0/embed?url=...` | 404 | oEmbed untuk URL root tidak tersedia |

Post fields standar: `id, date, slug, status, type, link, title.rendered,
content.rendered, excerpt.rendered, author, featured_media, comment_status,
categories[], tags[], meta{footnotes}`. `meta` kosong dari data berguna.
Semua post sample `tags: []` — penandaan genre TIDAK memakai field tags WP
melainkan teks di konten + relasi plugin (lihat §4).

---

## 2. Model data: post = episode, seri = entitas plugin

- **WP post = satu video/episode.** Pola judul: `[NEW Release] <Seri>
  Episode <N> Subtitle Indonesia`, `[L2D] ...`, `[3D] ...`, atau kode JAV
  (`91KCM-020 ...`). Slug episode: `<seri>-subtitle-indonesia-episode-<n>`.
- **Seri BUKAN WP post.** Contoh terverifikasi: seri "Otonari no Nie"
  id **68230** — `GET /wp/v2/posts/68230` → **404**, pencarian slug WP → 0
  hasil; tapi `GET <API kustom>/series?id=68230` → 200 terstruktur.
  ID seri berbagi ruang nomor dengan ID post (68230 berada di antara post
  68226 dan 68232) — konsisten dengan entitas yang dibuat plugin pada tabel
  sendiri/tipe tersembunyi yang tidak `show_in_rest`.
- Relasi dua arah tersedia di API kustom: `/series` memberi daftar episode
  (id post), `/post` memberi `series: {id, title, content}`.

### Skala (jujur)

- **Post (episode/video satuan): 9.558** — angka pasti dari X-WP-Total dan
  dikonfirmasi custom `/all` (`total: 9558`).
- **Seri: TIDAK ada endpoint penghitungnya.** `/alllist` (seharusnya daftar
  A–Z seri) merespons 200 tapi `total: 0` untuk parameter `letter=A/a/B/o`
  yang dicoba — nama/format parameter efektifnya belum terkonfirmasi.
  Jumlah seri hanya bisa dihitung dengan crawl `/post2` per post lalu
  mengumpulkan `series.id` unik. Batas bawah kasar: kategori anime
  (Hentai 2.887 + 3D 2.564 + 2D 2.042, tumpang-tindih) adalah episode;
  dengan rata-rata seri pendek (OVA 1–6 episode), seri anime kemungkinan
  berorde **ribuan** — ini estimasi, bukan angka terukur.
- JAV (2.295+292+115 post) umumnya video satuan berkode, bukan seri
  berepisode.

---

## 3. API kustom plugin (namespace acak)

Base: `/wp-json/F2fLJczDN8brzwYZ10yLkHopWiajORxHM7teaUIuJK3rAYx3RNAu44AXcTM7b191lMNRuNSDMg9sswLfIHH1Mb/api`
Semua GET, tanpa auth, respons selalu HTTP 200 (error pun 200 dengan
`{"error": "..."}`). Indeks namespace-nya sendiri terbuka
(`custom_root.json`).

| Route | Parameter | Respons | Terverifikasi |
|---|---|---|---|
| `/all` | `?page=N` | `{total: 9558, totalPages: 48, result: [{id, date, title, slug, image}]}` — **200 item/halaman** | ✅ page 1 & 2 |
| `/recent` | — | `{carousel: [10 seri terbaru {id, date, title, slug, image, description}], posts: [{category, data: [post ringkas]}]}` tergrup per kategori | ✅ |
| `/post?id=` | `id` post | Detail episode terstruktur (lihat §4) — `stream` berupa **string tunggal** (stream pertama) | ✅ id 68238 |
| `/post2?id=` | `id` post | Sama dengan `/post` kecuali `stream` berupa **list lengkap** `[{link}, ...]` dan `series`/`streamnote` sedikit berbeda — **pakai ini** | ✅ id 68238 |
| `/series?id=` | `id` seri | `{id, date, title, description, image, info_meta{...}, episode: [{id, date, title, image}]}` | ✅ id 68230 |
| `/search?q=` | `q` | `{total, totalPages, result: [post ringkas]}` — tanggal format "November 30, 2026". Parameter lain (`search=`, `keyword=`) **diabaikan** (mengembalikan daftar default) | ✅ `q=otonari` |
| `/genres` | — | `{total: 78, data: [{id, name}]}` | ✅ |
| `/genres/search` | ? | `?search=act` → total 0; parameter efektif belum terkonfirmasi | ⚠️ |
| `/comingsoon` | — | `{result: "<HTML jadwal rilis...>"}` — string HTML satu halaman jadwal (shortcode `[spoiler]` belum terrender) | ✅ |
| `/update` | ? | Tanpa parameter: `{total: 0, totalPages: 0, result: null}` — diduga sinkron inkremental (butuh parameter tanggal/id) | ⚠️ |
| `/alllist` | ? | `{"error": "List must have a letter"}` tanpa parameter; `?letter=A/a/B/o` → total 0 | ⚠️ |
| `/series` tanpa id | — | `{"error": "Series must have an id"}` | ✅ (pesan error) |

Catatan format: tanggal di `/all` = `"2026-11-30 18:48:53"`, di `/search`
dan `/series.episode` = `"November 30, 2026"`. Field `image` selalu URL
**150x150** kecuali di `/post` (ukuran penuh). Semua URL gambar diarahkan
ke host mirror **`p.3z094n2681i06q8k14w31cu4q80d5p.com`** dengan path
`/wp-content/uploads/...` yang sama seperti `source_url` media WP
(di nekopoi.care) — dua host, satu berkas.

---

## 4. Pola konten & parsing

### 4a. Di dalam WP `content.rendered` — HANYA blok info teks

Tidak ada iframe, tidak ada `<a>`, tidak ada `<img>`, tidak ada shortcode
di semua post sample (2016 maupun 2026). Pola blok info episode anime:

```html
<p><b>Sinopsis</b></p>
<p>{sinopsis}</p>
<p><strong>Genre :</strong> Anal , Big Oppai , ...</p>
<p><strong>Anime :</strong> {Judul Seri} (Subtitle Indonesia)</p>
<p><strong>Producers :</strong> {studio}</p>
<p><strong>Duration :</strong> 16 menit</p>
<p><strong>Size : 360P :</strong> 42mb <strong> | 480P :</strong> 66mb
  <strong>| 720P :</strong> 120mb <strong>| 1080 :</strong> 203mb</p>
<h3 ...>Catatan : Gunakan 'Stream 1' untuk ... 'Stream 2' ... 'Stream 3' ...</h3>
```

Varian JAV: baris `Original Title :`, `Nuclear Code : {kode}`,
`Actress :`, `Producers :`, `Duration :`, `Genre :` (diakhiri titik),
`Size : ...` — semua `<p data-blogger-escaped-style="...">`.
Varian lama (2016): pembungkus `<p class="separator"
data-blogger-escaped-style=...>`, label `<b>Sinopsis :</b>`, `<b>Genre : </b>`,
`<b>Anime : </b>`, dan catatan menyebut teks literal `MC [ouo]` (bukan
shortcode). Atribut `data-blogger-escaped-style` di mana-mana = warisan
migrasi dari Blogspot.

Regex yang cukup untuk parsing: tangkap teks setelah
`<strong>(Genre|Anime|Producers|Duration|Original Title|Nuclear Code|Actress)
\s*:</strong>` sampai `</p>`; ukuran per resolusi dari segmen
`Size :` dengan pola `(\d{3,4})P?\s*:\s*(\d+)mb`. Genre adalah daftar koma
(teks bebas — untuk genre kanonik pakai `info_meta.genre` dari `/series`
atau field `content` terstruktur dari `/post`).

### 4b. Di API kustom `/post` & `/post2` — sudah terstruktur

```json
{
  "id": 68238, "date": "2026-11-30 18:48:53",
  "title": "[NEW Release] Otonari no Nie Episode 2 Subtitle Indonesia",
  "slug": "otonari-no-nie-subtitle-indonesia-episode-2",
  "content": "<b>Sinopsis</b>\r\n\r\n... <strong>Genre :</strong> ...",
  "image": "https://p.3z094n2681i06q8k14w31cu4q80d5p.com/wp-content/uploads/2026/11/vlcsnap-....jpg",
  "series": {"id": 68230, "title": "Otonari no Nie", "content": "{sinopsis}"},
  "note": "", "streamnote": "",
  "stream": "https://playmogo.com/e/qsa8t8jd9r4o",            // /post: string
  "stream": [{"link": "https://playmogo.com/e/qsa8t8jd9r4o"},
             {"link": "https://playmogo.com/e/ev6h1ca2cvea"}], // /post2: list
  "download": [
    {"type": "360",  "links": [{"name": "Mp4Upload", "link": "https://ouo.io/Cuh2Cm"},
                               {"name": "Pixeldrain", "link": "https://ouo.io/VKG8n3t"},
                               {"name": "GoFile", "link": "https://ouo.io/0CeQ1oQ"},
                               {"name": "Buzz", "link": "https://ouo.io/DnaKec"},
                               {"name": "Mirror", "link": "https://ouo.io/YJxUUeR"}]},
    {"type": "480", "links": [ ...sama, 5 host... ]},
    {"type": "720", "links": [ ... ]},
    {"type": "1080", "links": [ ... ]}
  ]
}
```

**Host streaming teramati:** `playmogo.com` (jalur embed `/e/{id}`) —
kedua stream sample sama-sama host ini. Kesesuaian Stream 1/2/3 di
catatan konten ↔ urutan list `/post2.stream` adalah dugaan wajar
(belum diverifikasi ke halaman HTML frontend).

**Host unduh:** semua link dibungkus shortlink **`ouo.io`**; nama host
tujuan dinyatakan eksplisit di field `name`: **Mp4Upload, Pixeldrain,
GoFile, Buzz, Mirror** — konsisten 5 host × 4 resolusi (360/480/720/1080).
URL ouo.io adalah perantara iklan; URL berkas asli ada di baliknya
(perlu resolusi redirect bila dipanen — di luar audit ini).

### 4c. Di `/series` — metadata seri terstruktur penuh

```json
"info_meta": {
  "aliases": "お隣の贄", "episode": "2", "status": "Completed",
  "tayang": "Nov 27, 2026", "produser": "Antechinus",
  "genre": [{"term_id": 39, "name": "Anal", "slug": "anal"}, ...],
  "durasi": "16 Menit", "skor": "7.69"
},
"episode": [{"id": 68232, "date": "November 30, 2026", "title": "... Episode 1 ...", "image": "...150x150.jpg"}, ...]
```

---

## 5. Yang bisa dipanen terstruktur vs harus parse HTML

| Data | Sumber terstruktur | Perlu parse HTML? |
|---|---|---|
| Daftar semua post | WP `/posts?per_page=100` (96 hal.) atau custom `/all?page=` (48 hal. × 200) | Tidak |
| Judul/slug/tanggal/kategori/featured image | WP REST langsung | Tidak |
| Sinopsis, genre teks, produser, durasi, ukuran | Teks di `content` (WP maupun custom `/post`) | **Ya — regex blok info §4a** (sederhana, polanya stabil) |
| Genre kanonik (term_id) | `/series` → `info_meta.genre`; daftar genre `/genres` | Tidak |
| Metadata seri (alias, status, skor, jadwal tayang) | `/series?id=` | Tidak |
| Daftar episode per seri | `/series?id=` → `episode[]` | Tidak |
| URL streaming | `/post2?id=` → `stream[]` | Tidak |
| Link unduh per resolusi/host | `/post2?id=` → `download[]` | Tidak (tapi URL akhir di balik ouo.io) |
| Gambar | `featured_media` → `/media/{id}`; atau `image` di API kustom (mirror host) | Tidak |
| Jadwal rilis mendatang | `/comingsoon` | **Ya** — string HTML mentah |
| Komentar | — | Tidak ada (total 0, komentar ditutup) |

## 6. Batas & etika

- WP REST: `per_page` maks **100** (posts: 96 halaman; media: 137 halaman).
  Custom `/all`: 200/halaman, 48 halaman — jalur enumerasi termurah.
- Detail: 1 request per episode ke `/post2` dan 1 per seri ke `/series` —
  untuk panen penuh ±9.558 + jumlah seri request; beri jeda sopan
  (audit ini memakai ±1,2 dtk dan tidak menemui rate limit/429 sama sekali).
- Tanggal post memakai waktu situs (tanggal sample mencapai Nov 2026 —
  jam server situs memang di masa depan; bukan kesalahan parsing).

## 7. Sample (44 berkas di `data/samples/`)

- WP: `wp_index.json`, `wp_types.json`, `wp_taxonomies.json`,
  `terms_categories.json`, `terms_tags.json`, `terms_menus.json` (401),
  `posts_newest3.json`, `post_mid.json`, `posts_oldest3.json`,
  `pages_list.json`, `page_hentai-list.json`, `page_jav-list.json`,
  `page_ongoing.json`, `wp_post_68230_404.json` (bukti seri bukan WP post),
  `wp_byslug_series.json` (0 hasil).
- Uji endpoint: `test_search.json`, `test_media_list.json`,
  `test_users.json`, `test_users_me.json` (401), `test_settings.json` (401),
  `test_comments.json`, `test_statuses.json`, `test_oembed.json` (404).
- API kustom: `custom_root.json`, `custom_all.json`, `custom_all_page2.json`,
  `custom_recent.json`, `custom_post_id68238.json`,
  `custom_post2_id68238.json`, `custom_series.json` (error tanpa id),
  `custom_series_id68230.json`, `custom_search_q.json`,
  `custom_search_search.json`, `custom_search_keyword.json`,
  `custom_genres.json`, `custom_genres_search.json`,
  `custom_comingsoon.json`, `custom_update.json`, `custom_alllist.json`
  (error), `custom_alllist_A/a/B/o.json` (total 0).

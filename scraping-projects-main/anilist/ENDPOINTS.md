# AniList GraphQL API — Peta Endpoint

Sumber: dokumentasi resmi AniList (docs.anilist.co), dicek 9 Des 2026.
AniList hanya punya satu endpoint GraphQL; "endpoint" di bawah ini adalah
field root Query/Mutation di dalamnya. Scraper proyek ini hanya memakai
`Page.media`; sisanya dicatat agar peta permukaannya lengkap seperti folder
proyek lain. Belum ada yang terverifikasi live dari server ini (request
panen ditolak 403, lihat README).

## Endpoint HTTP

| Method | URL | Keterangan |
|---|---|---|
| POST | `https://graphql.anilist.co` | Satu-satunya endpoint GraphQL; body JSON `{query, variables}` |
| GET | `https://anilist.co/api/v2/oauth/authorize` | OAuth2 authorization code / implicit grant (perlu client id) |
| POST | `https://anilist.co/api/v2/oauth/token` | Tukar authorization code jadi access token |
| GET | `https://anilist.co/api/v2/oauth/pin` | Redirect URI untuk alur PIN/implicit token |

Data media publik bisa dibaca tanpa auth. Mutasi, `Viewer`,
`Notification`, `Markdown`, dan data privat user butuh access token
(`Authorization: Bearer <token>`). Kredensial tidak pernah ditulis ke repo.

Header request scraper: `Content-Type: application/json`,
`Accept: application/json`, User-Agent deskriptif, dan `Referer` yang
menamai proyek ini (`https://github.com/nyx-projects/scraping-projects`).
Tanpa `Referer`, AniList menjawab `403` dengan pesan API "temporarily
disabled" meski API sebenarnya jalan untuk browser.

## Root Query (27 field)

| Field | Tipe hasil | Keterangan |
|---|---|---|
| `Page` | Page | Pagination (lihat bagian Page di bawah) |
| `Media` | Media | Satu anime/manga (filter id, idMal, season, genre, tag, search, dll) |
| `MediaTrend` | MediaTrend | Statistik tren harian media |
| `AiringSchedule` | AiringSchedule | Jadwal tayang episode |
| `Character` | Character | Satu karakter |
| `Staff` | Staff | Satu staf/pengisi suara |
| `MediaList` | MediaList | Satu entri list user |
| `MediaListCollection` | MediaListCollection | List user tergrup per status/custom list (wajib user + type) |
| `GenreCollection` | [String] | Semua genre media |
| `MediaTagCollection` | [MediaTag] | Semua tag media |
| `User` | User | Satu user |
| `Viewer` | User | User terautentikasi (perlu auth) |
| `Notification` | NotificationUnion | Notifikasi user (perlu auth) |
| `Studio` | Studio | Satu studio |
| `Review` | Review | Satu review |
| `Activity` | ActivityUnion | Aktivitas user |
| `ActivityReply` | ActivityReply | Balasan aktivitas |
| `Following` | User | User yang diikuti (wajib userId) |
| `Follower` | User | Pengikut user (wajib userId) |
| `Thread` | Thread | Thread forum |
| `ThreadComment` | [ThreadComment] | Komentar thread |
| `Recommendation` | Recommendation | Rekomendasi media |
| `Like` | User | User yang menyukai suatu model |
| `Markdown` | ParsedMarkdown | Render markdown AniList ke HTML (perlu auth, wajib argumen markdown) |
| `AniChartUser` | AniChartUser | Data user AniChart |
| `SiteStatistics` | SiteStatistics | Statistik situs |
| `ExternalLinkSourceCollection` | [MediaExternalLink] | Sumber tautan eksternal media |

## Field `Page` (19 field)

Satu query `Page` hanya boleh meminta satu field data; `pageInfo` boleh
menyertainya. Argumen `page` dan `perPage` (maks 50) ada di `Page` sendiri.

`pageInfo`, `users`, `media`, `characters`, `staff`, `studios`,
`mediaList`, `airingSchedules`, `mediaTrends`, `notifications`,
`followers`, `following`, `activities`, `activityReplies`, `threads`,
`threadComments`, `reviews`, `recommendations`, `likes`.

Batas penting: kedalaman Page maks 5.000 entri (`page` × `perPage`), jadi
katalog besar tidak bisa di-page lurus sampai habis. Scraper mengakalinya
dengan batch rentang id (`media(id_in: [...])`, maks 10.000 id per query)
sebesar batas kedalaman itu, dari id 1 sampai id maksimum per tipe
(dicari lewat `media(sort: ID_DESC)` perPage 1). `pageInfo.total`/
`lastPage` tidak selalu akurat; yang diandalkan hanya `hasNextPage`.

## Root Mutation (29 field, semua perlu auth)

Scraper tidak memakai mutasi apa pun; dicatat untuk kelengkapan peta.

`UpdateUser`, `SaveMediaListEntry`, `UpdateMediaListEntries`,
`DeleteMediaListEntry`, `DeleteCustomList`, `SaveTextActivity`,
`SaveMessageActivity`, `SaveListActivity` (mod), `DeleteActivity`,
`ToggleActivityPin`, `ToggleActivitySubscription`, `SaveActivityReply`,
`DeleteActivityReply`, `ToggleLike`, `ToggleLikeV2`, `ToggleFollow`,
`ToggleFavourite`, `UpdateFavouriteOrder`, `SaveReview`, `DeleteReview`,
`RateReview`, `SaveRecommendation`, `SaveThread`, `DeleteThread`,
`ToggleThreadSubscription`, `SaveThreadComment`, `DeleteThreadComment`,
`UpdateAniChartSettings`, `UpdateAniChartHighlights`.

## Endpoint private/internal

Ada. Dokumentasi resmi menyebut API publik ini versi yang sedikit
dipangkas (*trimmed down*) dari API yang dipakai situs AniList sendiri,
jadi permukaan internal situs lebih luas dari yang tercatat di atas.
Yang bisa dipastikan dari referensi skema resmi:

- Tipe `InternalPage` — seperti `Page`, plus 7 field khusus internal/mod:
  `mediaSubmissions`, `characterSubmissions`, `staffSubmissions`,
  `revisionHistory`, `reports`, `modActions`, `userBlockSearch`.
  Field root untuk mengaksesnya tidak ada di daftar Root Query publik,
  jadi ini permukaan internal, bukan untuk klien publik.
- Argumen khusus mod di skema publik, mis. `status` pada
  `MediaTagCollection` dan `locked`/`asMod` pada beberapa mutasi
  aktivitas/thread.
- Field yang butuh auth (data privat user sendiri): `Viewer`,
  `Notification`, `Markdown`, `mediaListEntry` pada `Media`, dan semua
  mutasi. Ini private dalam arti data user, bukan endpoint tersembunyi.
- Tidak ditemukan REST internal terpisah yang masih hidup: situs dan
  AniChart berjalan di GraphQL yang sama. Jejak `anilist.co/api/...`
  di kode lama adalah API v1 REST yang sudah digantikan GraphQL v2,
  selain jalur OAuth di atas.

Scraper proyek ini tidak memakai permukaan internal/mod tersebut.

## Query yang dipakai scraper

```graphql
query ($page: Int, $perPage: Int, $type: MediaType, $idIn: [Int]) {
  Page(page: $page, perPage: $perPage) {
    pageInfo { currentPage hasNextPage }
    media(type: $type, id_in: $idIn, sort: ID) {
      id idMal title { romaji english native }
      type format status description(asHtml: false)
      startDate { year month day } endDate { year month day }
      season seasonYear episodes duration chapters volumes
      countryOfOrigin source genres
      tags { id name rank isMediaSpoiler }
      averageScore meanScore popularity favourites isAdult siteUrl
      coverImage { extraLarge large medium color } bannerImage
      studios { edges { isMain node { id name isAnimationStudio } } }
      relations {
        edges {
          relationType
          node { id type format title { romaji english native } }
        }
      }
      updatedAt
    }
  }
}
```

Plus query id maksimum per tipe:
`Page(page: 1, perPage: 1) { media(type: $type, sort: ID_DESC) { id } }`.

## Rate limit

- Normal 90 request/menit; saat API *degraded* 30 request/menit.
- Header respons: `X-RateLimit-Limit`, `X-RateLimit-Remaining`.
- `429` menyertakan `Retry-After` (detik) dan `X-RateLimit-Reset`
  (unix timestamp); body GraphQL berisi `errors` dengan status 429.
- Scraper memakai jeda bawaan 2,1 detik antar-request dan menunggu sesuai
  header di atas bila kena 429.

## Galat

Respons GraphQL bisa berisi array `errors` meski HTTP 200; scraper
memeriksanya dan berhenti dengan pesan galat apa adanya. `403` dari
AniList bisa berarti API sedang dinonaktifkan sementara, IP diblokir,
atau request tanpa `Referer`.

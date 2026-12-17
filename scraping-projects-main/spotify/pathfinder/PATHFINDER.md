# Pathfinder — Registri Operasi GraphQL Web Player (panen 2026-12-03)

Sumber: bundle JS web player berjalan saat panen — `web-player.7fd985c2.js` (5,16 MB)
+ vendor/encore + **165 dari 167 lazy chunk** (5,3 MB; chunk 535 dan 8390 membalas 404
dengan pemetaan nama/id yang tersedia, dicatat sebagai celah cakupan 1,2%).

Metode: definisi operasi tertanam sebagai `new <GraphQLDoc>("nama","query|mutation","<sha256Hash>")`.
Ekstraksi pola persis itu di semua bundle+chunk menghasilkan registri di bawah.
File mesin: `operations.json` (registri) dan `operations_verified.json` (hasil probe per operasi).

## Hasil verifikasi server (probe token anonim embed, variables kosong)

- **180 operasi** terpanen: **150 query + 30 mutation**, memakai **143 hash unik**
  (beberapa operasi berbagi hash yang sama — mis. fetchPlaylist/fetchPlaylistMetadata/
  fetchPlaylistContents satu hash; keluarga fetchExtractedColor*For*Entity satu hash).
- **180/180 hash terdaftar di server** — tidak satu pun `PersistedQueryNotFound`.
  Jadi seluruh registri ini adalah hash *terkini* per 2026-12-03, bukan hash basi dari internet.
- **6 operasi langsung mengembalikan DATA** bahkan dengan token anonim + variables kosong:
  concertFeed, concertLocationsByLatLon, concertNotInterestedSet, concertNotInterestedUndo,
  deleteLocation, recentSearches. (Tiga di antaranya tercatat sebagai mutation pada sesi anonim —
  tanpa dampak, sesi anonim tidak punya data user.)
- Sisanya membalas error validasi informatif — server menyebut variable wajibnya, mis.:
  - `fetchPlaylist`, `getTrack`, `getAlbum`, `queryArtistOverview` → butuh `$uri: ID!`
  - `searchDesktop` → butuh `$limit: Int!` (dan variable lain menyusul)
  - `home` → butuh `$timeZone: String!`
- Operasi yang teridentifikasi **wajib token login** (anonim ditolak "User is not authorized"):
  `profileAttributes`, `libraryV3`, dan secara pola operasi /me serta mutation library/playlist lainnya.

## Keluarga operasi (dari operations.json)

- **Search internal**: searchDesktop, searchTracks/Albums/Artists/Playlists/Podcasts/Episodes/
  Audiobooks/Users/Videos/Genres/Authors, searchTopResults*, searchSuggestions, searchModal*, recentSearches
- **Entitas**: getTrack, getAlbum (+queryAlbumTracks, queryAlbumTrackUris), queryArtistOverview,
  queryArtistDiscography* (All/Albums/Singles/Compilations/Overview), queryArtistRelated,
  queryArtistAppearsOn/Featuring/Playlists/AboutModal/Minimal, getEpisodeOrChapter,
  queryPodcastEpisodes, queryShowMetadataV2, queryBookChapters, getAudiobooksMetadata
- **Playlist/Library**: fetchPlaylist*, getLists*, libraryV3, fetchLibraryTracks, areEntitiesInLibrary,
  editablePlaylists, playlistPermissions, addToPlaylist/removeFromPlaylist/moveItemsInPlaylist (mutation),
  addToLibrary/removeFromLibrary/pinLibraryItem/unpinLibraryItem (mutation)
- **Home/Browse**: home, homeSection, homePinnedSections, browseAll, browsePage, browseSection,
  queryWhatsNewFeed/whatsNewFeedNewItems, countryHubContent/countryHubsPage
- **Profil/User**: profileAttributes, accountAttributes, userAccountId, userTopContent,
  followUsers/unfollowUsers/isFollowingUsers (mutation+query), recents, fetchEntitiesForRecentlyPlayed
- **Komentar (fitur internal, tidak ada di API resmi)**: getCommentsForEntity, getReplies, getReactions,
  addComment/addCommentReply/addCommentReaction, deleteComment/deleteCommentReply/deleteCommentReaction
- **Konser**: ArtistConcerts, concert, concertFeed, concertLocations*, venue, saveLocation/deleteLocation, dll.
- **Now Playing / video / canvas**: npvPageContent, queryNpvArtist/Episode, canvas, watchFeed*, trackPreview
- **Warna**: fetchExtractedColors, fetchExtractedColor*For*Entity (12 nama, 1 hash), getDynamicColors*

Daftar lengkap 180 nama + tipe + hash: `operations.json`.

## Cara memakai

POST `https://api-partner.spotify.com/pathfinder/v1/query`
Header: `Authorization: Bearer <token>` (anonim dari embed cukup untuk operasi publik;
login untuk operasi /me), `app-platform: WebPlayer`, `content-type: application/json`
Body: `{"operationName": "<nama>", "variables": {...}, "extensions": {"persistedQuery": {"version": 1, "sha256Hash": "<hash dari registri>"}}}`

Peringatan umur: hash berotasi mengikuti versi web player. Registri ini berlaku untuk
build `7fd985c2`; bila web player diperbarui, panen ulang dengan skrip di folder ini
(`extract_ops.py` di bundle baru, lalu `verify_ops.py`).

# Pathfinder — Panen Isi Operasi (2026-12-03 malam)

Registri hash saja tidak cukup; putaran ini mengeksekusi operasi-operasinya dan menyimpan
respons aslinya. Token: anonim dari embed (tanpa login). Metode: solver variable iteratif —
server menyebut satu per satu variable wajibnya lewat pesan error, solver mengisinya dari
seed (track Love Story, album dari data getTrack, artis Taylor Swift, playlist Today's Top
Hits, episode/show dari sample pencarian) sampai operasi menjawab. Seed yang salah jenis
diperbaiki dari pesan error server ("is not of type [ARTIST]" dsb.) dalam dua putaran retry,
termasuk membaca bundle untuk bentuk input (PaginationInput = {offset, limit};
AffinityInput = {offset, limit, sortBy, timeRange}; deviceInfo dirangkai field demi field).

## Hasil akhir

- **150 operasi query dicoba. 128 file respons tersimpan** di `data/pathfinder_data/` (±4,1 MB).
- Dari 128 itu, **124 berisi data nyata**; 4 menjawab kosong khas sesi anonim:
  profileAttributes, libraryV3, userLocation (`me: null`) dan userAccountId (GenericError).
- **22 operasi tanpa data**, terkelompok jujur:
  - **8 terhalang scalar kustom `*EndUserIntegration`** (home, homeSection, homePinnedSections,
    browseAll, browsePage, browseSection, watchFeedView, npvPageContent): server menolak
    SEMUA representasi JSON yang dicoba (string, objek, angka, boolean, array) — nilai ini
    dibangun klien dengan cara yang tidak berhasil direplikasi dari bundle/probing.
  - **8 membalas 500 Internal Server Error** untuk token anonim di semua seed yang dicoba:
    getAlbum, getAlbumNameAndTracks, getArtistNameAndTracks, queryAlbumTrackUris,
    assistedCurationSearchAlbum/Artist, queryInlineCurationSearchAlbum/Artist.
    (queryAlbumTracks untuk album yang sama berhasil — jadi bukan seed-nya.)
  - **3 khas login**: userTopContent ("User is not authorized"), queryWhatsNewFeed dan
    whatsNewFeedNewItems (400 dari content-feed-graphql).
  - **3 tipe khusus**: countryHubContent (scalar CountryHubContentId), watchFeedEntity
    (butuh URI bertipe WATCH_FEED), isFollowingUsers (server error di /users[0]/following).
- **30 mutation tidak dieksekusi isinya** (operasi tulis; 3 mutation sesi anonim sudah
  terprobe di putaran registri). Mengeksekusi mutation library/playlist butuh token login
  dan mengubah state akun — di luar scope panen isi publik ini.

## Isi menonjol yang sekarang tersimpan sebagai data

- **Search internal lengkap**: searchDesktop + 17 operasi search per tipe (searchV2) —
  permukaan search yang sama dengan aplikasi, bukan API resmi.
- **Artis**: queryArtistOverview, diskografi per kategori (All/Albums/Singles/Compilations/
  Overview), related, appears-on, featuring, playlists, about modal, related videos.
- **Track**: getTrack, queryTrackArtists, **queryTrackCreditsGroupedModal** (kredit lagu
  terstruktur), npvV2TrackSupplementalSections, trackPreview, canvas.
- **Playlist**: fetchPlaylist* (isi Today's Top Hits), playlistPermissions, smartShuffle,
  thisisPlaylistExtension, getLists*.
- **Podcast/audiobook**: queryShowMetadataV2, queryPodcastEpisodes, queryBookChapters,
  getAudiobooksMetadata, getEpisodeOrChapter.
- **Komentar internal**: getCommentsForEntity, getReplies, getReactions.
- **Konser**: concertFeed, concert*, venue, ArtistConcerts, searchConcertLocations.
- **Lainnya**: recents + recentSearches (sesi anonim pun punya), fetchExtractedColors &
  getDynamicColorsByUris (butuh imageUris spotify:image:<hash dari URL gambar CDN),
  centralisedStatePlayerOptions, decorateContextTracks/Episodes, lookup* family,
  seoRecommended* family, internalLinkRecommender* family.

File pendamping: `harvest_summary.json` (putaran 1), `harvest_retry_summary.json`,
`harvest_retry2_summary.json` — status per operasi beserta variable yang dipakai.

## Putaran token login (2026-12-03 21:10, atas koreksi user)

User benar: putaran anonim meninggalkan celah yang sebenarnya bisa dibuka token login
(sp_dc diberikan lagi sekali pakai; mint TOTP v61 dari bundle berjalan — secret diekstrak
dari bundle itu sendiri — menghasilkan `isAnonymous: false`). 18 operasi diulangi:

- **Terbuka dengan isi nyata (4)**: profileAttributes (profil akun), libraryV3 (struktur
  library akun — kosong, konsisten akun baru), userLocation (lokasi profil), whatsNewFeedNewItems.
- **Terbuka tapi kosong (2)**: userTopContent (`profile: {}`), queryWhatsNewFeed (0 item) —
  konsisten akun yang memang belum ada aktivitasnya.
- **Tetap gagal meski login (11)**: kelompok 500 yang sama (getAlbum, getAlbumNameAndTracks,
  getArtistNameAndTracks, queryAlbumTrackUris, assistedCurationSearchAlbum/Artist,
  queryInlineCurationSearchAlbum/Artist) — jadi 500 itu perilaku backend untuk persisted
  query ini, BUKAN soal auth; countryHubContent (scalar kustom, keluarga masalah yang sama
  dengan EndUserIntegration); watchFeedEntity (tipe URI WATCH_FEED); userAccountId tetap
  GenericError.
- **isFollowingUsers belum teruji benar**: skrip ulang memakai variable lama dari putaran
  anonim (uri track), bukan URI user — kesalahan seeding di sisi skrip, tercatat apa adanya;
  memperbaikinya butuh satu kali tempel sp_dc lagi khusus operasi itu.
- Kelompok EndUserIntegration (8) tidak diulangi — kegagalannya soal format nilai, bukan auth.

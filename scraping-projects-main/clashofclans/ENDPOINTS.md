# Clash of Clans API — Peta Endpoint (dari dokumentasi resmi)

Dipetakan 2026-12-03 dari dokumentasi developer Supercell. Basis:
`https://api.clashofclans.com/v1`. Semua endpoint butuh token JWT
(`Authorization: Bearer <token>`) yang dibuat di portal developer dan
**terikat whitelist IP**. Sample data nyata menyusul setelah ada token.

Sumber & verifikasi: daftar route di bawah adalah isi dokumentasi resmi
sebagaimana distrukturkan di cermin dokumentasi
(MasiaAntoine/clash-of-clan-api-doc-official, dicek 2026-12-03), disilangkan
dengan katalog apis.io dan dlthub — ketiganya sepakat pada route inti.
Spesifikasi OpenAPI resmi sendiri **tidak publik**: portal menerbitkan
`swaggerUrl` per sesi login (terbukti dari bundle portal), jadi verifikasi
final per-route terjadi saat uji live dengan token. Endpoint bertanda (2025)
adalah keluarga baru dari perombakan sistem liga/ranked.

Detail parameter per route di bawah diambil dari halaman detail tiap route
di cermin dokumentasi yang sama (dibuka satu per satu, 2026-12-03). Cermin
juga menyediakan indeks **Data models** (folder MODELES) berisi skema JSON
per model — dikelompokkan Common, Clans, Players, Wars, Leagues, Locations,
Capital — yang menjadi rujukan nama model pada kolom respons di bawah.

## Aturan umum

- Tag (`#2ABC`) wajib URL-encode (`%232ABC`).
- Paginasi daftar: `limit`, `after`, `before` (penanda di field `paging`;
  `after` dan `before` tidak boleh bersamaan).
- Error baku: 400 parameter salah, 403 kredensial/IP, 404 tidak ditemukan,
  429 throttled (per token), 500, 503 maintenance. Format:
  `{"reason", "message", "type", "detail"}`.

Konvensi penulisan di bawah: "paginasi standar" berarti tiga parameter query
opsional yang sama di semua endpoint daftar — `limit` (integer, batas jumlah
item yang dikembalikan), `after` (string, item setelah penanda ini di
`paging`), dan `before` (string, item sebelum penanda ini di `paging`);
`after` dan `before` saling eksklusif.

## Clans (7)

### `GET /clans`
Cari klan berdasarkan nama dan/atau kriteria filter lain. Minimal satu
filter wajib diisi; nama minimal 3 karakter; urutan hasil tidak dijamin.

| Parameter | Tipe | Lokasi | Wajib | Keterangan |
|---|---|---|---|---|
| `name` | string | query | Tidak | Cari berdasarkan nama (min. 3 karakter), wildcard diperbolehkan |
| `warFrequency` | string | query | Tidak | Filter berdasarkan frekuensi war |
| `locationId` | integer | query | Tidak | Filter berdasarkan lokasi (lihat `GET /locations`) |
| `minMembers` | integer | query | Tidak | Jumlah anggota minimum |
| `maxMembers` | integer | query | Tidak | Jumlah anggota maksimum |
| `minClanPoints` | integer | query | Tidak | Poin klan minimum |
| `minClanLevel` | integer | query | Tidak | Level klan minimum |
| `labelIds` | string | query | Tidak | ID label, dipisahkan koma |
| `limit` | integer | query | Tidak | Batas jumlah item yang dikembalikan |
| `after` | string | query | Tidak | Item setelah penanda ini (di `paging`); eksklusif dengan `before` |
| `before` | string | query | Tidak | Item sebelum penanda ini (di `paging`); eksklusif dengan `after` |

- Respons 200: `ClanList[Clan{...}]`

### `GET /clans/{clanTag}`
Info klan berdasarkan tag (tag diawali `#`, wajib URL-encode).
- Parameter: `clanTag` (string, path, wajib) — tag klan.
- Respons 200: `Clan{...}`

### `GET /clans/{clanTag}/members`
Daftar anggota klan.
- Parameter: `clanTag` (string, path, wajib) — tag klan; + paginasi standar.
- Respons 200: `ClanMemberList[ClanMember{...}]`

### `GET /clans/{clanTag}/warlog`
Log war klan.
- Parameter: `clanTag` (string, path, wajib) — tag klan; + paginasi standar.
- Respons 200: `ClanWarLog[ClanWarLogEntry{...}]`

### `GET /clans/{clanTag}/currentwar`
War klan yang sedang berjalan.
- Parameter: `clanTag` (string, path, wajib) — tag klan.
- Respons 200: `ClanWar{...}`

### `GET /clans/{clanTag}/currentwar/leaguegroup`
Grup clan war league klan saat ini.
- Parameter: `clanTag` (string, path, wajib) — tag klan.
- Respons 200: `ClanWarLeagueGroup{...}`

### `GET /clans/{clanTag}/capitalraidseasons`
Musim raid Clan Capital klan.
- Parameter: `clanTag` (string, path, wajib) — tag klan; + paginasi standar.
- Respons 200: `ClanCapitalRaidSeasons[ClanCapitalRaidSeason{...}]`

## War leagues (1)

### `GET /clanwarleagues/wars/{warTag}`
Satu war clan war league individual.
- Parameter: `warTag` (string, path, wajib) — tag war.
- Respons 200: `ClanWarLeagueGroup{...}` (sebagaimana tercantum di halaman
  detail cermin untuk route ini).

## Players (4)

### `GET /players/{playerTag}`
Info pemain berdasarkan tag (tag ditemukan di dalam game atau di daftar
anggota klan; `#` di-encode menjadi `%23`).
- Parameter: `playerTag` (string, path, wajib) — tag pemain.
- Respons 200: `Player{...}`

### `GET /players/{playerTag}/battlelog`
Log pertempuran terakhir pemain (2025).
- Parameter: `playerTag` (string, path, wajib) — tag pemain.
- Respons 200: `BattleLogEntryList[BattleLogEntry{...}]`

### `GET /players/{playerTag}/leaguehistory`
Riwayat liga pemain untuk pertempuran ranked (2025).
- Parameter: `playerTag` (string, path, wajib) — tag pemain.
- Respons 200: `LeagueSeasonResultList[LeagueSeasonResult{...}]`

### `POST /players/{playerTag}/verifytoken`
Verifikasi token API sekali pakai dari pengaturan di dalam game untuk
mengonfirmasi kepemilikan akun.
- Parameter: `playerTag` (string, path, wajib) — tag pemain; `body` (object,
  body, wajib) — body JSON permintaan: `{"token": "string"}`.
- Respons 200: `VerifyTokenResponse{...}`

## Leagues (13)

### `GET /leagues`
Daftar liga.
- Parameter: paginasi standar saja.
- Respons 200: `LeagueList[League{...}]`

### `GET /leagues/{leagueId}`
Info liga.
- Parameter: `leagueId` (string, path, wajib) — pengenal liga.
- Respons 200: `League{...}`

### `GET /leagues/{leagueId}/seasons`
Daftar musim liga. Hanya tersedia untuk Legend League.
- Parameter: `leagueId` (string, path, wajib) — pengenal liga; + paginasi standar.
- Respons 200: `LeagueSeasonList[LeagueSeason{...}]`

### `GET /leagues/{leagueId}/seasons/{seasonId}`
Ranking musim liga. Hanya tersedia untuk Legend League.
- Parameter: `leagueId` (string, path, wajib) — pengenal liga; `seasonId`
  (string, path, wajib) — pengenal musim; + paginasi standar.
- Respons 200: `PlayerRankingList[PlayerRanking{...}]`

### `GET /leaguetiers`
Daftar league tier (sistem ranked 2025).
- Parameter: paginasi standar saja.
- Respons 200: `LeagueTierList[LeagueTier{...}]`

### `GET /leaguetiers/{leagueTierId}`
Info league tier (2025).
- Parameter: `leagueTierId` (string, path, wajib) — pengenal league tier.
- Respons 200: `LeagueTier{...}`

### `GET /leaguegroup/{leagueGroupTag}/{leagueSeasonId}`
Info grup liga pertempuran ranked per musim (2025).
- Parameter: `leagueGroupTag` (string, path, wajib) — pengenal grup liga;
  `leagueSeasonId` (string, path, wajib) — pengenal musim liga; `playerTag`
  (string, query, **wajib**) — tag pemain.
- Respons 200: `LeagueGroup{...}`

### `GET /capitalleagues`
Daftar liga Clan Capital.
- Parameter: paginasi standar saja.
- Respons 200: `CapitalLeagueList[CapitalLeague{...}]`

### `GET /capitalleagues/{leagueId}`
Info liga Clan Capital.
- Parameter: `leagueId` (string, path, wajib) — pengenal liga.
- Respons 200: `CapitalLeague{...}`

### `GET /warleagues`
Daftar liga CWL.
- Parameter: paginasi standar saja.
- Respons 200: `WarLeagueList[WarLeague{...}]`

### `GET /warleagues/{leagueId}`
Info liga CWL.
- Parameter: `leagueId` (string, path, wajib) — pengenal liga.
- Respons 200: `WarLeague{...}`

### `GET /builderbaseleagues`
Daftar liga Builder Base.
- Parameter: paginasi standar saja.
- Respons 200: `BuilderBaseLeagueList[BuilderBaseLeague{...}]`

### `GET /builderbaseleagues/{leagueId}`
Info liga Builder Base.
- Parameter: `leagueId` (string, path, wajib) — pengenal liga.
- Respons 200: `BuilderBaseLeague{...}`

## Locations (7)

### `GET /locations`
Daftar lokasi.
- Parameter: paginasi standar saja.
- Respons 200: `LocationList[Location{...}]`

### `GET /locations/{locationId}`
Info satu lokasi spesifik.
- Parameter: `locationId` (string, path, wajib) — pengenal lokasi.
- Respons 200: `Location{...}`

### `GET /locations/{locationId}/rankings/players`
Ranking pemain untuk suatu lokasi.
- Parameter: `locationId` (string, path, wajib) — pengenal lokasi; + paginasi standar.
- Respons 200: `PlayerRankingList[PlayerRanking{...}]`

### `GET /locations/{locationId}/rankings/clans`
Ranking klan untuk suatu lokasi.
- Parameter: `locationId` (string, path, wajib) — pengenal lokasi; + paginasi standar.
- Respons 200: `ClanRankingList[ClanRanking{...}]`

### `GET /locations/{locationId}/rankings/players-builder-base`
Ranking pemain Builder Base untuk suatu lokasi.
- Parameter: `locationId` (string, path, wajib) — pengenal lokasi; + paginasi standar.
- Respons 200: `PlayerBuilderBaseRankingList[PlayerBuilderBaseRanking{...}]`

### `GET /locations/{locationId}/rankings/clans-builder-base`
Ranking klan Builder Base untuk suatu lokasi.
- Parameter: `locationId` (string, path, wajib) — pengenal lokasi; + paginasi standar.
- Respons 200: `ClanBuilderBaseRankingList[ClanBuilderBaseRanking{...}]`

### `GET /locations/{locationId}/rankings/capitals`
Ranking Clan Capital untuk suatu lokasi.
- Parameter: `locationId` (string, path, wajib) — pengenal lokasi; + paginasi standar.
- Respons 200: `ClanCapitalRankingList[ClanCapitalRanking{...}]`

## Gold pass (1)

### `GET /goldpass/seasons/current`
Informasi musim Gold Pass yang sedang berjalan (model memuat `startTime`
dan `endTime`).
- Parameter: tidak ada.
- Respons 200: `GoldPassSeason{...}`

## Labels (2)

### `GET /labels/clans`
Daftar label klan yang tersedia.
- Parameter: paginasi standar saja.
- Respons 200: `LabelList[Label{...}]`

### `GET /labels/players`
Daftar label pemain yang tersedia.
- Parameter: paginasi standar saja.
- Respons 200: `LabelList[Label{...}]`

**Total: 35 route** (34 GET + 1 POST).

## Yang TIDAK ada di API resmi (tercatat eksplisit)

- Data war per serangan secara real-time di luar currentwar/warlog/CWL.
- Builder Hall / data pertempuran mentah di luar battlelog ranked.
- Clan chat, pesan, donasi historis, dan apa pun yang bersifat tulis —
  API ini **read-only** (satu-satunya POST adalah verifytoken).
- Protokol klien game terenkripsi dan bukan permukaan API publik;
  tidak ada "API internal" ala Innertube/Pathfinder untuk game ini.

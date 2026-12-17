# Wibuku — Peta Endpoint

Dicek 9 Des 2026 mengikuti standar proyek scraping dan audit API:
identitas target diverifikasi dari listing Google Play (paket
`wibuku.app.wibuku`, versi 1.4.9, diperbarui 10 Nov 2026), lalu permukaan
API digali dari isi APK 1.4.9 yang diekstrak (XAPK dari APKCombo,
SHA-256 `d5ffa476…ebc8`). Antarmuka Retrofit aplikasi memuat
**113 metode / 108 endpoint unik** (25 GET, 85 POST, 3 DELETE; metode
disimpulkan dari pola anotasi Retrofit yang ter-obfuscate).

## Batas dan status verifikasi

- Hanya permukaan publik: tanpa membuat akun, tanpa login, tanpa
  melewati autentikasi, tanpa data member. Endpoint akun/chat/clan/
  friend di bawah hanya dicatat, tidak diuji.
- **Base URL terverifikasi live 9 Des 2026: `https://panel.wibuku.app/`**
  (ditemukan lewat log sertifikat publik subdomain `wibuku.app`, lalu
  dibuktikan dengan respons nyata). `GET app/public-config` menjawab
  200 `{"status":"success","data":{"enable_flag_splash":true}}`.
- Endpoint katalog yang diuji tanpa kredensial (`anime/home`,
  `anime/popular`, `anime/browse`, `gacha/catalog`, `home/top-givers`,
  `clan-catalog/banners`, `clan-catalog/colors`, `clans/leaderboard`)
  semuanya menjawab 200 `{"status":"failed","error":"Invalid Auth
  credential."}` — jadi katalog terkunci autentikasi `device_hash`
  dan, sesuai batas, hanya dicatat tanpa diuji lebih jauh. Sampel
  respons live ada di `data/samples/`.
- Hampir semua endpoint mensyaratkan header `device_hash`. Satu-satunya
  pengecualian `GET app/public-config` yang membawa header statis
  `X-Skip-Panel-Auth: 1`.
- Host gambar: `https://image.wibuku.app` (termasuk
  `/clan-banner/<nama>.webp`). Firebase project aplikasi tercatat
  keberadaannya saja; konfigurasi/kunci klien tidak ditampilkan.
- Permukaan publik web tetap seperti sebelumnya: listing Google Play
  dan `https://wibuku.app/privacy.html`; tidak ada situs katalog web.


## `anime/` (6)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `anime/browse` | form: genre, q | List<BrowsePoster |
| POST | `anime/comment/{episodeId}/{page}` | path: episodeId, page; query: mode | EpisodeComments |
| POST | `anime/detail/{id}` | path: id | AnimeDetail |
| POST | `anime/episodemeta/{id}` | path: id; query: mode | EpisodeMeta |
| POST | `anime/home` | header: new_history | HomeModel |
| POST | `anime/popular` | query: mode | List<BrowsePoster |

## `app/` (1)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| GET | `app/public-config` | - | PublicAppConfig |

## `charisma/` (3)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| GET | `charisma/fans` | query: user_id | CharismaFans |
| POST | `charisma/give` | form: user_id, source | CharismaGiveResult |
| GET | `charisma/status` | - | CharismaStatus |

## `chat/` (14)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| GET | `chat/friend` | query: limit | List<FriendConversation |
| POST | `chat/friend` | form: receiver_id, content, reply_to | ChatFriend |
| POST | `chat/friend/delete` | form: id | ChatFriend |
| GET | `chat/friend/{peer_id}` | path: peer_id; query: before_id, limit | FriendChatPage |
| GET | `chat/global` | query: before_id, limit, channel | List<ChatGlobalMessage |
| POST | `chat/global` | form: content, reply_to, channel | ChatGlobalMessage |
| GET | `chat/global/around` | query: msg_id, radius, channel | List<ChatGlobalMessage |
| GET | `chat/global/channels` | - | List<ChatChannel |
| POST | `chat/global/clear` | query: channel | String |
| POST | `chat/global/delete` | form: id, channel | ChatDeleteResult |
| DELETE | `chat/global/pin` | query: channel | String |
| GET | `chat/global/pin` | query: channel | ChatGlobalMessage |
| POST | `chat/global/pin` | form: msg_id, channel | ChatGlobalMessage |
| POST | `chat/global/report` | form: msg_id, reason, channel | Object |

## `clan/` (35)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `clan/invites/{inviteId}/accept` | path: inviteId | Map<String, Long |
| GET | `clan/name-available` | query: clan_id | ClanIdentityAvailability |
| DELETE | `clan/{id}` | path: id | Map<String, Boolean |
| GET | `clan/{id}` | path: id; query: v, cfg | ClanDetailResponse |
| POST | `clan/{id}/bulletin` | path: id; body: Map<String, String | Map<String, String |
| GET | `clan/{id}/chat` | path: id; query: before_id, limit | ClanChatListResponse |
| POST | `clan/{id}/chat/delete` | path: id; form: msg_id | ChatClan |
| POST | `clan/{id}/chat/pin` | path: id; form: message_id | ChatClan |
| POST | `clan/{id}/chat/send` | path: id; form: content, reply_to | ChatClan |
| POST | `clan/{id}/chat/unpin` | path: id | String |
| POST | `clan/{id}/daily-claim` | path: id; form: token, method | DailyClaimResult |
| POST | `clan/{id}/daily-claim/token` | path: id | String |
| POST | `clan/{id}/donate` | path: id; body: DonateRequest | DonateResult |
| POST | `clan/{id}/donate/reset-self` | path: id | DonationInfo |
| POST | `clan/{id}/donation-target` | path: id; body: Map<String, Integer | Map<String, Integer |
| POST | `clan/{id}/equip` | path: id; body: EquipRequest | Map<String, Boolean |
| GET | `clan/{id}/gacha/history` | path: id; query: page, size | GachaHistoryResponse |
| GET | `clan/{id}/gacha/pity` | path: id | PityInfo |
| POST | `clan/{id}/gacha/pull` | path: id; body: GachaPullRequest | GachaPullOutput |
| GET | `clan/{id}/identity` | path: id | ClanIdentityState |
| POST | `clan/{id}/invite` | path: id; body: InviteSendRequest | Map<String, Long |
| POST | `clan/{id}/join` | path: id | SubmitJoinResult |
| POST | `clan/{id}/leave` | path: id | Map<String, Boolean |
| GET | `clan/{id}/log` | path: id; query: category, q, page, size; header: user, session, device | ClanActivityPage |
| GET | `clan/{id}/members` | path: id; query: page, size, sort, dir, q, filter, v | ClanMembersPage |
| DELETE | `clan/{id}/members/{userId}` | path: id, userId | Map<String, Boolean |
| POST | `clan/{id}/members/{userId}/role` | path: id, userId; body: ChangeRoleRequest | Map<String, Boolean |
| GET | `clan/{id}/owned` | path: id | OwnedItems |
| POST | `clan/{id}/recruitment` | path: id; body: RecruitmentRequest | Map<String, String |
| POST | `clan/{id}/rename` | path: id; body: Map<String, String | ClanIdentityChangeResult |
| GET | `clan/{id}/requests` | path: id | RequestsList |
| POST | `clan/{id}/requests/{reqId}/decide` | path: id, reqId; body: DecideRequest | Map<String, String |
| POST | `clan/{id}/retag` | path: id; body: Map<String, String | ClanIdentityChangeResult |
| POST | `clan/{id}/transfer` | path: id; body: TransferRequest | Map<String, Boolean |
| GET | `clan/{id}/treasury` | path: id | TreasuryInfo |

## `clan-catalog/` (2)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| GET | `clan-catalog/banners` | - | List<ClanBanner |
| GET | `clan-catalog/colors` | - | ClanPalettePayload |

## `clan-create-config/` (1)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| GET | `clan-create-config` | - | ClanCreateConfig |

## `clans/` (2)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| GET | `clans/leaderboard` | query: sort, limit | LeaderboardResponse |
| GET | `clans/search` | query: q, min_level, policy, has_slots, page, size | SearchClansResponse |

## `comment/` (2)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `comment/media/ticket` | form: type | CommentMediaTicket |
| POST | `comment/replies/{id}` | path: id | List<AnimeComment |

## `device/` (1)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `device/token` | form: token | - |

## `friend/` (12)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `friend/accept` | form: admin_override, request_id | String |
| POST | `friend/cancel` | form: request_id | String |
| POST | `friend/gift-premium` | form: receiver_id, days | GiftPremiumResponse |
| POST | `friend/list` | - | List<Friend |
| POST | `friend/list/{id}` | path: id | List<Friend |
| POST | `friend/reject` | form: admin_override, request_id | String |
| POST | `friend/remove` | form: friend_id, user_id | String |
| POST | `friend/request` | form: receiver_id | SendFriendRequestData |
| POST | `friend/requests` | form: user_id | List<FriendRequest |
| POST | `friend/requests/count` | - | Long |
| POST | `friend/search` | form: user_id | FriendSearchResult |
| POST | `friend/timeline-mixed/{page}` | path: page | List<TimelineItem |

## `gacha/` (4)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `gacha/catalog` | - | List<GachaCatalogItem |
| POST | `gacha/equip` | form: item_id | Object |
| POST | `gacha/home` | - | GachaHome |
| POST | `gacha/pull` | form: count | GachaPullResult |

## `giveaway/` (4)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `giveaway/claim` | form: giveaway_id | ClaimGiveawayResponse |
| POST | `giveaway/create` | form: episode_id, days, total_gifts, content | CreateGiveawayResponse |
| POST | `giveaway/replies/{id}` | path: id | List<AnimeComment |
| POST | `giveaway/{id}` | path: id | Giveaway |

## `home/` (3)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `home/top-charisma` | query: limit, timeline | List<TopCharisma |
| POST | `home/top-donor-badges` | query: limit | TopDonorBadgePayload |
| POST | `home/top-givers` | query: limit, timeline | List<TopGiver |

## `report/` (2)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `report/comment` | form: comment_id, reason | String |
| POST | `report/episode` | form: episode_id, reason | String |

## `user/` (16)

| Metode | Path | Parameter | Respons |
|---|---|---|---|
| POST | `user/comment/` | body: CommentBody | Long |
| POST | `user/comment/delete` | form: comment_id | Long |
| POST | `user/devlogin` | form: username, password | String |
| POST | `user/histories/` | query: compact; form: page, anime_id | List<PanelHistory |
| POST | `user/histories/delete` | form: episode_ids | Object |
| POST | `user/login` | form: version; header: cpalette | LoginResponse |
| POST | `user/premium/consume` | form: product_id, purchase_token, order_id | Long |
| POST | `user/profile/{id}` | path: id | ProfileModel |
| POST | `user/react/` | body: Reaction | Integer |
| POST | `user/recharge/` | form: token | Integer |
| POST | `user/recharge/token` | - | String |
| POST | `user/register` | body: RegisterRequest | String |
| POST | `user/session` | - | String |
| POST | `user/sync-photo` | form: server_auth_code | SyncPhotoResponse |
| POST | `user/sync/history` | body: SyncHistory | SyncHistoryResponse |
| POST | `user/sync/pinned` | form: id, pinned | Object |

## Catatan lain dari APK

- WebSocket chat global: path `chat/global/ws` ditemukan di kode.
- Model data katalog: `HomeModel`, `AnimeDetail`, `EpisodeMeta`,
  `BrowsePoster`, `Genre`, `Batch`, `Poster`.
- Bukti mentah audit (APK, hasil decompile, daftar endpoint JSON)
  disimpan lokal di `data/raw/` folder kerja dan tidak di-upload.


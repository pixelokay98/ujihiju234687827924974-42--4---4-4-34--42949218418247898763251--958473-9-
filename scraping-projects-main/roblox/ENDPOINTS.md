# Roblox Web API — Peta Endpoint (dari dokumentasi referensi resmi per-domain)

Dipetakan 2026-12-04 dari dokumentasi referensi resmi Roblox di Creator Hub
(`https://create.roblox.com/docs/cloud/reference/domains/<service>.md`,
satu berkas Markdown per domain API, diterbitkan Roblox sebagai rujukan
*legacy web API*). Roblox **tidak punya satu API/spec tunggal**: permukaannya
adalah puluhan service mandiri di subdomain `*.roblox.com`, masing-masing
dengan versi dan modelnya sendiri.

Total **608 route terdokumentasi** dalam **31 service** yang
dokumentasi rujukannya diterbitkan resmi (daftar di bawah). Kolom Auth:
**Publik** = menjawab tanpa kredensial apa pun (sebagian terverifikasi live,
lihat `data/samples/`); **Sesi** = wajib cookie `.ROBLOSECURITY`;
**Sesi + CSRF** = tulis: sesi + header `X-CSRF-TOKEN` (lihat README);
**Endpoint kredensial** = endpoint login/signup itu sendiri (tidak dieksekusi).
Route bertanda ★ = status auth-nya **terverifikasi live** dalam audit ini dan
berbeda dari kesan awal dokumentasi.

## Aturan umum

- ID entitas berupa integer 64-bit (bukan UUID seperti MangaDex).
- Paginasi daftar: `limit` + `cursor` (`previousPageCursor`/`nextPageCursor`),
  sebagian service lama memakai `limit` + `sortOrder` (`Asc`/`Desc`) saja.
- Error baku: `{"errors":[{"code":0,"message":"..."}]}`; error auth
  memakai `code 9002` ("Authentication token is missing").
- POST publik yang terverifikasi tanpa sesi: `POST users/v1/users`,
  `POST users/v1/usernames/users`, `POST presence/v1/presence/users`.
- Semua POST/PATCH/DELETE lain pada dasarnya pola CSRF: panggilan pertama
  tanpa token dijawab `403 XSRF token invalid` disertai header
  `x-csrf-token`; ulangi dengan header `X-CSRF-TOKEN` (untuk aksi akun,
  tetap bersama cookie sesi). Terverifikasi pada `catalog` (lihat README).
- Sebagian service tidak menerbitkan dokumentasi rujukan sama sekali
  (chat, marketplace, discovery, search, textfilter, voice, billing,
  economycreator, gamejoin, gamepersistence, groupsmoderation, metrics,
  midas, points, translations, abtesting, cdnproviders, discussions, api
  legacy) — dibahas di bagian akhir dari hasil probe live saja.

## Users Api v1 — `users` (18 route, 12 GET)

Basis: `https://users.roblox.com`

### `GET /v1/birthdate`
Get the user's birthdate Auth: Publik.

### `POST /v1/birthdate`
Update the user's birthdate Auth: Sesi + CSRF.

### `GET /v1/description`
Get the user's description Auth: Publik.

### `POST /v1/description`
Update the user's description Auth: Sesi + CSRF.

### `GET /v1/display-names/validate`
Validate a display name for a new user. Auth: Publik.

### `GET /v1/gender`
Get the user's gender Auth: Publik.

### `POST /v1/gender`
Update the user's gender Auth: Sesi + CSRF.

### `GET /v1/users/{userId}`
Gets detailed user information by id. Auth: Publik.

### `GET /v1/users/{userId}/display-names/validate`
Validate a display name for an existing user. Auth: Publik.

### `GET /v1/users/{userId}/username-history`
Retrieves the username history for a particular user. Auth: Publik.

### `GET /v1/users/authenticated`
Gets the minimal authenticated user. Auth: Sesi.

### `GET /v1/users/authenticated/age-bracket`
Gets the age bracket of the authenticated user. Auth: Sesi.

### `GET /v1/users/authenticated/country-code`
Gets the country code of the authenticated user. Auth: Sesi.

### `GET /v1/users/authenticated/roles`
Gets the (public) roles of the authenticated user, such as `"Soothsayer"` and `"BetaTester"`. Auth: Sesi.

### `GET /v1/users/search`
Searches for users by keyword. Auth: Publik.

### `POST /v1/usernames/users`
Get users by usernames. Auth: Publik.

### `POST /v1/users`
Get users by ids. Auth: Publik.

### `PATCH /v1/users/{userId}/display-names`
Set the display name for the authorized user. Auth: Sesi + CSRF.

## Friends Api v1 — `friends` (26 route, 21 GET)

Basis: `https://friends.roblox.com`

### `GET /v1/metadata`
(tanpa deskripsi di docs) Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/my/friends/{userId}/check-qr-session`
(tanpa deskripsi di docs) Auth: Sesi.

### `GET /v1/my/friends/count`
Get the number of friends a user has Auth: Sesi.

### `GET /v1/my/friends/requests`
Get all users that friend requests with targetUserId using exclusive start paging Auth: Sesi.

### `GET /v1/my/new-friend-requests/count`
(tanpa deskripsi di docs) Auth: Sesi.

### `GET /v1/my/trusted-friends/count`
Get the number of trusted friends a user has Auth: Sesi.

### `GET /v1/my/trusted-friends/requests`
Get all incoming trusted friend requests using exclusive start paging. Auth: Sesi.

### `GET /v1/user/friend-requests/count`
Return the number of pending friend requests. Auth: Sesi.

### `GET /v1/user/trusted-friend-requests/count`
Return the number of pending trusted friend requests. Auth: Sesi.

### `GET /v1/users/{targetUserId}/followers`
Get all users that follow user with targetUserId in page response format Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/users/{targetUserId}/followers/count`
Get the number of following a user has Auth: Publik.

### `GET /v1/users/{targetUserId}/followings`
Get all users that user with targetUserId is following in page response format Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/users/{targetUserId}/followings/count`
Get the number of following a user has Auth: Publik.

### `GET /v1/users/{userId}/friends`
Get list of all friends for the specified user. Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/users/{userId}/friends/count`
Get the number of friends a user has Auth: Publik.

### `GET /v1/users/{userId}/friends/find`
Get a paginated list of all friends for the specified user. Auth: Publik.

### `GET /v1/users/{userId}/friends/inactive`
Get list of inactive friends for the specified user. Auth: Publik.

### `GET /v1/users/{userId}/friends/online`
Get list of all online friends for the specified user. Auth: Publik.

### `GET /v1/users/{userId}/friends/search`
Search for friends by name using a text query. Auth: Publik.

### `GET /v1/users/{userId}/friends/statuses`
Gets a list of friend statuses of specified users against the specified user. Auth: Publik.

### `GET /v1/users/{userId}/trusted-friends/count`
Get the number of trusted friends a user has Auth: Publik.

### `POST /v1/my/friends/refresh-qr-session`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `POST /v1/user/{userId}/multiget-are-friends`
Check if the requesting user is friends with the specified users. Auth: Sesi + CSRF.

### `POST /v1/user/following-exists`
Returns whether or not the current user is following each userId in a list of userIds Auth: Sesi + CSRF.

### `POST /v1/users/{targetUserId}/follow`
Creates the following between a user and user with targetUserId Auth: Sesi + CSRF.

### `POST /v1/users/{targetUserId}/unfollow`
Deletes the following between a user and user with targetUserId Auth: Sesi + CSRF.

## presence-api — `presence` (1 route, 0 GET)

Basis: `https://presence.roblox.com`

### `POST /v1/presence/users`
(tanpa deskripsi di docs) Auth: Publik.

## Avatar Api v4 — `avatar` (30 route, 15 GET)

Basis: `https://avatar.roblox.com`

### `GET /v4/avatar`
Gets the currently wearing avatar definition for the authenticated user. Auth: Sesi.

### `PATCH /v4/avatar`
Sets the avatar to the incoming avatar using field masks. Auth: Sesi + CSRF.

### `GET /v4/avatar/users/{userId}`
Gets the currently wearing avatar definition for the specified user. Auth: Publik.

### `GET /v4/outfits/{outfitId}/details`
Gets the definition for an outfit. Auth: Publik.

### `POST /v4/outfits/create`
Creates a new outfit. Auth: Sesi + CSRF.

### `PATCH /v4/outfits/{outfitId}`
Updates the contents of an outfit. Auth: Sesi + CSRF.

### `GET /v3/outfits/{userOutfitId}/details`
Gets details about the contents of an outfit. Auth: Publik.

### `POST /v3/outfits/create`
Creates a new outfit. Auth: Sesi + CSRF.

### `PATCH /v3/outfits/{userOutfitId}`
Updates the contents of an outfit. Auth: Sesi + CSRF.

### `GET /v2/avatar/avatar`
Returns details about the authenticated user's avatar. Auth: Sesi.

### `GET /v2/avatar/users/{userId}/avatar`
Returns details about a specified user's avatar. Auth: Publik.

### `GET /v2/avatar/users/{userId}/outfits`
Gets a list of outfits for the specified user. Auth: Publik.

### `POST /v2/avatar/set-body-colors`
Sets the authenticated user's body colors. Auth: Sesi + CSRF.

### `POST /v2/avatar/set-wearing-assets`
Sets the avatar's current assets to the list. Auth: Sesi + CSRF.

### `POST /v2/outfits/create`
Creates a new outfit. Auth: Sesi + CSRF.

### `PATCH /v2/avatar`
Sets the avatar to the incoming avatar using field masks. Auth: Sesi + CSRF.

### `PATCH /v2/outfits/{userOutfitId}`
Updates the contents of an outfit. Auth: Sesi + CSRF.

### `GET /v1/avatar`
Returns details about the authenticated user's avatar. Auth: Sesi.

### `GET /v1/avatar-rules`
Returns the business rules related to avatars. Auth: Publik.

### `GET /v1/avatar/metadata`
Returns metadata used by the avatar page of the website. Auth: Publik.

### `GET /v1/game-start-info`
The server will call this on game server start to request general information about the universe This is version 1.1, which returns an entry from the UniverseAvatarType enum. During mixed mode this may return unreliable results. Auth: Publik.

### `GET /v1/outfits/{userOutfitId}/details`
Gets details about the contents of an outfit. Auth: Publik.

### `GET /v1/users/{userId}/avatar`
Returns details about a specified user's avatar. Auth: Publik.

### `GET /v1/users/{userId}/currently-wearing`
Gets a list of asset ids that the user is currently wearing. Auth: Publik.

### `GET /v1/users/{userId}/outfits`
Deprecated, user v2. Gets a list of outfits for the specified user. Auth: Publik.

### `POST /v1/avatar/redraw-thumbnail`
Requests the authenticated user's thumbnail be redrawn. Auth: Sesi + CSRF.

### `POST /v1/avatar/set-body-colors`
Sets the authenticated user's body colors. Auth: Sesi + CSRF.

### `POST /v1/avatar/set-player-avatar-type`
Sets the authenticated user's player avatar type (e.g. R6 or R15). Auth: Sesi + CSRF.

### `POST /v1/avatar/set-scales`
Sets the authenticated user's scales. Auth: Sesi + CSRF.

### `POST /v1/outfits/{userOutfitId}/delete`
Deletes the outfit. Auth: Sesi + CSRF.

## Thumbnails Api v1 — `thumbnails` (19 route, 18 GET)

Basis: `https://thumbnails.roblox.com`

### `GET /v1/asset-thumbnail-animated`
Thumbnails asset animated. Auth: Publik.

### `GET /v1/assets`
Thumbnails assets. Auth: Publik.

### `GET /v1/assets-thumbnail-3d`
Thumbnails assets. Auth: Publik.

### `GET /v1/badges/icons`
Thumbnails badge icons. Auth: Publik.

### `GET /v1/bundles/thumbnails`
Get bundle thumbnails for the given CSV of bundle ids Auth: Publik.

### `GET /v1/developer-products/icons`
Thumbnails developer product icons. Auth: Publik.

### `GET /v1/game-passes`
Thumbnails game pass icons. Auth: Publik.

### `GET /v1/games/{universeId}/thumbnails`
Fetches game thumbnail URLs for a list of universes' thumbnail ids. Ids that do not correspond to a valid thumbnail will be filtered out. Auth: Publik.

### `GET /v1/games/icons`
Fetches game icon URLs for a list of universes' root places. Ids that do not correspond to a valid universe will be filtered out. The ordering of the results is not guaranteed to be the same as the inputs. In order to correlated inputs with outputs please Auth: Publik.

### `GET /v1/games/multiget/thumbnails`
Fetch game thumbnail URLs for a list of universe IDs. Auth: Publik.

### `GET /v1/groups/icons`
Fetches thumbnail URLs for a list of groups. Ids that do not correspond to groups will be filtered out. Auth: Publik.

### `GET /v1/places/gameicons`
Fetches game icon URLs for a list of places. Ids that do not correspond to a valid place will be filtered out. Auth: Publik.

### `GET /v1/users/avatar`
Get Avatar Full body shots for the given CSV of userIds Auth: Publik.

### `GET /v1/users/avatar-3d`
Get Avatar 3d object for a user Auth: Publik.

### `GET /v1/users/avatar-bust`
Get Avatar Busts for the given CSV of userIds Auth: Publik.

### `GET /v1/users/avatar-headshot`
Get Avatar Headshots for the given CSV of userIds Auth: Publik.

### `GET /v1/users/outfit-3d`
Get 3d object for an outfit Auth: Publik.

### `GET /v1/users/outfits`
Get outfits for the given CSV of userOutfitIds Auth: Publik.

### `POST /v1/batch`
Returns a list of thumbnails with varying types and sizes Auth: Sesi + CSRF.

## Groups Api v2 — `groups` (87 route, 43 GET)

Basis: `https://groups.roblox.com`

### `GET /v2/groups`
Multi-get groups information by Ids. Auth: Publik.

### `GET /v2/groups/{groupId}/experiences`
Gets experiences created by the specified group id. Auth: Publik.

### `GET /v2/groups/{groupId}/relationships/{groupRelationshipType}`
Gets a group's relationships with cursor-based pagination. Auth: Publik.

### `GET /v2/groups/{groupId}/relationships/{groupRelationshipType}/requests`
Gets a group's relationship requests with cursor-based pagination. Auth: Publik.

### `GET /v2/users/{userId}/groups/roles`
Gets a list of all group roles for groups the specified user is in. Auth: Publik.

### `GET /v1/featured-content/event`
Gets the featured event for a group Auth: Publik.

### `POST /v1/featured-content/event`
Sets the featured event for a group Auth: Sesi + CSRF.

### `DELETE /v1/featured-content/event`
Deletes the featured event for a group Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}`
Gets group information Auth: Publik.

### `GET /v1/groups/{groupId}/audit-log`
Gets the Group's audit log Auth: Sesi/izin grup.

### `GET /v1/groups/{groupId}/bans`
Gets the bans for the group Auth: Sesi/izin grup.

### `GET /v1/groups/{groupId}/bans/{userId}`
Fetch the group ban of a user from a group Auth: Sesi/izin grup.

### `POST /v1/groups/{groupId}/bans/{userId}`
Bans a user from a group Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/bans/{userId}`
Unbans a user from a group Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/blocked-keywords`
Retrieves a paginated list of blocked keywords for a specific Group. Auth: Sesi/izin grup.

### `POST /v1/groups/{groupId}/blocked-keywords`
Adds new blocked keyword(s) to the specified Group. Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/community-feature-freezes`
Gets the freeze status of the community features for a group. Auth: Publik.

### `GET /v1/groups/{groupId}/configuration`
Gets group configuration information Auth: Sesi/izin grup.

### `GET /v1/groups/{groupId}/emotes`
Gets a groups emote sets. Auth: Publik.

### `GET /v1/groups/{groupId}/features`
Gets the freeze status of all features and the lock status for a group. Auth: Publik.

### `PATCH /v1/groups/{groupId}/features`
Sets the desired status of group features. Currently only removes active freezes for features set to Roblox.Groups.Api.FeatureStatus.On. Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/features/status`
Checks whether a group has ANY feature disabled (includes feature freezes and group lock). Used to display a banner on Creator Hub/Studio to inform group members that some features may not be available. Auth: Publik.

### `GET /v1/groups/{groupId}/join-requests`
Gets a page of Group Join Requests for a group. Auth: Sesi/izin grup.

### `POST /v1/groups/{groupId}/join-requests`
Batch accepts group join requests Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/join-requests`
Batch declines group join requests Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/join-requests/users/{userId}`
Gets a group join request by userId. Auth: Sesi/izin grup.

### `POST /v1/groups/{groupId}/join-requests/users/{userId}`
Accepts a group join request. Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/join-requests/users/{userId}`
Declines/cancels a group join request. Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/membership`
Gets group membership information in the context of the authenticated user Auth: Sesi/izin grup.

### `GET /v1/groups/{groupId}/name-history`
Gets the Group's name change history. Auth: Publik.

### `GET /v1/groups/{groupId}/payout-restriction`
Gets a value indicating whether the group can use payout feature Auth: Publik.

### `GET /v1/groups/{groupId}/payouts`
Gets a list of the group payout percentages Auth: Sesi/izin grup.

### `POST /v1/groups/{groupId}/payouts`
Pays out a user in Robux. Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/relationships/{groupRelationshipType}`
Gets a group's relationships Auth: Publik.

### `GET /v1/groups/{groupId}/relationships/{groupRelationshipType}/requests`
Gets a group's relationship requests Auth: Publik.

### `POST /v1/groups/{groupId}/relationships/{groupRelationshipType}/requests`
Batch accepts group affiliate requests Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/relationships/{groupRelationshipType}/requests`
Batch declines group affiliate requests Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/roles`
Gets a list of the rolesets in a group. Auth: Publik.

### `GET /v1/groups/{groupId}/roles/{roleSetId}/permissions`
Gets the permissions for a group's roleset. The authorized user must either be the group owner or the roleset being requested, except for guest roles, which can be viewed by all (members and guests). Auth: Publik.

### `PATCH /v1/groups/{groupId}/roles/{roleSetId}/permissions`
Updates the permissions for a group's roleset. The authorized user must be the group owner. Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/roles/{roleSetId}/users`
Gets a list of users in a group for a specific roleset. Auth: Publik.

### `GET /v1/groups/{groupId}/roles/guest/permissions`
Gets the permissions for a group's guest roleset. These can be viewed by all (members and guests) users. Auth: Publik.

### `GET /v1/groups/{groupId}/roles/permissions`
Gets all permissions for each role Auth: Publik.

### `GET /v1/groups/{groupId}/settings`
Gets the Group's settings Auth: Sesi/izin grup.

### `PATCH /v1/groups/{groupId}/settings`
Updates the group's settings Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/social-links`
Get social link data associated with a group Auth: Publik.

### `POST /v1/groups/{groupId}/social-links`
Posts a social links Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/users`
Gets a list of users in a group. Auth: Publik.

### `POST /v1/groups/{groupId}/users`
Joins a group Auth: Sesi + CSRF.

### `GET /v1/groups/{groupId}/users/{userId}/permissions`
Gets the permissions a user has in a group. Only available to group owner and RCC Auth: Publik.

### `GET /v1/groups/configuration/metadata`
Gets Group configuration contextual information Auth: Sesi/izin grup.

### `GET /v1/groups/metadata`
Gets Groups contextual information: Max number of groups a user can be part of. Current number of groups a user is a member of. Whether to show/hide certain features based on device type. Auth: Publik.

### `GET /v1/groups/search`
Search for groups by keyword. Auth: Publik.

### `GET /v1/groups/search/lookup`
Looks up groups by a name. Prioritizes an exact match as the first result. Auth: Publik.

### `GET /v1/groups/search/metadata`
Get suggested groups and other miscellaneous information needed for the group/join page like flags Auth: Publik.

### `GET /v1/roles`
Gets the Roles by their ids. Auth: Publik.

### `GET /v1/user/groups/pending`
Gets groups that the authenticated user has requested to join Auth: Sesi.

### `GET /v1/users/{userId}/friends/groups/roles`
Gets a list of all groups the specified users' friends are in. Auth: Publik.

### `GET /v1/users/{userId}/groups/primary/role`
Gets a user's primary group. Auth: Publik.

### `GET /v1/users/{userId}/groups/roles`
Gets a list of all group roles for groups the specified user is in. Auth: Publik.

### `POST /v1/groups/{groupId}/change-owner`
Changes the group owner to another user. Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/claim-ownership`
Claims ownership of the group as the authenticated user Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/community-tier/evaluate`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/deactivate`
Deactivates the group as its owner. Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/payouts/recurring`
Updates recurring payouts. Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/relationships/{groupRelationshipType}/{relatedGroupId}`
Create a group relationship. Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/relationships/{groupRelationshipType}/{relatedGroupId}`
Deletes a group relationship. Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/relationships/{groupRelationshipType}/requests/{relatedGroupId}`
Accepts a group relationship request. Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/relationships/{groupRelationshipType}/requests/{relatedGroupId}`
Declines a group relationship request. Auth: Sesi + CSRF.

### `POST /v1/groups/{groupId}/rolesets/create`
Creates new group roleset. Auth: Sesi + CSRF.

### `POST /v1/groups/create`
Creates a new group. Auth: Sesi + CSRF.

### `POST /v1/groups/policies`
Gets group policy info used for compliance. Auth: Sesi + CSRF.

### `POST /v1/user/groups/primary`
Sets the authenticated user's primary group Auth: Sesi + CSRF.

### `DELETE /v1/user/groups/primary`
Removes the authenticated user's primary group Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/blocked-keywords/{keywordId}`
Updates an existing blocked keyword for the specified Group. Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/blocked-keywords/{keywordId}`
Deletes a specific blocked keyword from the specified Group. Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/description`
Updates the groups description Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/name`
Updates the group's name. Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/notification-preference`
Updates the group's settings Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/rolesets/{rolesetId}`
Updates existing group roleset. Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/rolesets/{rolesetId}`
Deletes existing group roleset. Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/social-links/{socialLinkId}`
Updates a social link Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/social-links/{socialLinkId}`
Deletes a social link Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/status`
Sets group status Auth: Sesi + CSRF.

### `PATCH /v1/groups/{groupId}/users/{userId}`
Updates a users role in a group. Auth: Sesi + CSRF.

### `DELETE /v1/groups/{groupId}/users/{userId}`
Removes a user from a group Auth: Sesi + CSRF.

### `PATCH /v1/groups/icon`
Updates the group icon. Auth: Sesi + CSRF.

## Games Api v2 — `games` (12 route, 11 GET)

Basis: `https://games.roblox.com`

### `GET /v2/games/{universeId}/media`
Get the game media data Auth: Publik.

### `GET /v2/users/{userId}/favorite/games`
Gets users favorite games. Auth: Publik.

### `GET /v2/users/{userId}/games`
Gets games created by the specified user. Auth: Publik.

### `GET /v1/games`
Gets a list of games' detail Auth: Publik.

### `GET /v1/games/{universeId}/favorites`
Returns if a game was marked as favorite for the authenticated user Auth: Sesi.

### `POST /v1/games/{universeId}/favorites`
Favors (or unfavors) a game for the authenticated user Auth: Sesi.

### `GET /v1/games/{universeId}/favorites/count`
Get the favorites count of a specific game. Auth: Publik.

### `GET /v1/games/{universeId}/media`
Get the game media data Auth: Publik.

### `GET /v1/games/games-product-info`
Gets a list of games' product info, used to purchase a game Auth: Publik.

### `GET /v1/games/multiget-place-details`
Get place details Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/games/multiget-playability-status`
Gets a list of universe playability statuses for the authenticated user Auth: Publik.

### `GET /v1/games/recommendations/game/{universeId}`
Get games recommendations based on a given universe Auth: Publik.

## Badges Api v1 — `badges` (11 route, 7 GET)

Basis: `https://badges.roblox.com`

### `GET /v1/badges/{badgeId}`
Gets badge information by the badge Id. Auth: Publik.

### `PATCH /v1/badges/{badgeId}`
Updates badge configuration. Auth: Sesi + CSRF.

### `GET /v1/badges/metadata`
Gets metadata about the badges system. Auth: Publik.

### `GET /v1/universes/{universeId}/badges`
Gets badges by their awarding game. Auth: Publik.

### `POST /v1/universes/{universeId}/badges`
Creates a new badge. Auth: Sesi + CSRF.

### `GET /v1/universes/{universeId}/free-badges-quota`
Gets the number of free badges left for the current UTC day by their awarding game. Auth: Publik.

### `GET /v1/users/{userId}/badges`
Gets a list of badges a user has been awarded. Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/users/{userId}/badges/{badgeId}/awarded-date`
Gets timestamp for when a single badge was awarded to a user. Auth: Sesi (terverifikasi 401).

### `GET /v1/users/{userId}/badges/awarded-dates`
Gets timestamps for when badges were awarded to a user. Auth: Sesi (terverifikasi 401).

### `POST /v1/badges/{badgeId}/icon`
Overwrites a badge icon with a new one. Auth: Sesi + CSRF.

### `DELETE /v1/user/badges/{badgeId}`
Removes a badge from the authenticated user. Auth: Sesi + CSRF.

## Catalog Api v2 — `catalog` (25 route, 18 GET)

Basis: `https://catalog.roblox.com`

### `GET /v2/assets/{assetId}/bundles`
Lists bundles that contain the given asset (hydrated search-detail shape for marketplace). Auth: Publik.

### `GET /v2/search/items/details`
Search for catalog items. Auth: Publik.

### `GET /v1/asset-to-category`
Lists a mapping for assets to category IDs to convert from inventory ID to catalog ID. Creates a mapping to link 'Get More' button in inventory page to the relevant catalog page. Auth: Publik.

### `GET /v1/asset-to-subcategory`
Lists a mapping for assets to subcategory IDs to convert from inventory ID to catalog ID. Creates a mapping to link 'Get More' button in inventory page to the relevant catalog page. Auth: Publik.

### `GET /v1/assets/{assetId}/bundles`
Lists the bundles a particular asset belongs to. Use the Id of the last bundle in the response to get the next page. Auth: Publik.

### `GET /v1/bundles/{bundleId}/details`
Returns details about the given bundleId. Auth: Publik.

### `GET /v1/bundles/{bundleId}/recommendations`
Gets recommendations for a given bundle, bundleId of 0 returns randomized bundles - Accepts both public and authenticated users. Auth: Publik.

### `GET /v1/bundles/details`
Returns details about the given bundleIds. Auth: Publik.

### `GET /v1/categories`
Lists Category Names and their Ids. Auth: Publik.

### `GET /v1/favorites/assets/{assetId}/count`
Gets the favorite count for the given asset Id. Auth: Publik.

### `GET /v1/favorites/bundles/{bundleId}/count`
Gets the favorite count for the given bundle Id. Auth: Publik.

### `GET /v1/favorites/users/{userId}/assets/{assetId}/favorite`
Gets the favorite model for the asset and user. Auth: Publik.

### `POST /v1/favorites/users/{userId}/assets/{assetId}/favorite`
Create a favorite for an asset by the authenticated user. Auth: Sesi + CSRF.

### `DELETE /v1/favorites/users/{userId}/assets/{assetId}/favorite`
Delete a favorite for an asset by the authenticated user. Auth: Sesi + CSRF.

### `GET /v1/favorites/users/{userId}/bundles/{bundleId}/favorite`
Gets the favorite model for the bundle and user. Auth: Publik.

### `POST /v1/favorites/users/{userId}/bundles/{bundleId}/favorite`
Create a favorite for the bundle by the authenticated user. Auth: Sesi + CSRF.

### `DELETE /v1/favorites/users/{userId}/bundles/{bundleId}/favorite`
Delete favorite for the bundle by the authenticated user. Auth: Sesi + CSRF.

### `GET /v1/favorites/users/{userId}/favorites/{assetTypeId}/assets`
Lists the marketplace assets favorited by a given user with the given assetTypeId. Auth: Publik.

### `GET /v1/favorites/users/{userId}/favorites/{subtypeId}/bundles`
Lists the bundles favorited by a given user with the given bundle subtypeId.Switched to EAAS style pagination cursors since July 2024. Auth: Publik.

### `GET /v1/subcategories`
Lists Subcategory Names and their Ids. Auth: Publik.

### `GET /v1/users/{userId}/bundles`
Lists the bundles owned by a given user. Auth: Publik.

### `GET /v1/users/{userId}/bundles/{bundleType}`
(tanpa deskripsi di docs) Auth: Publik.

### `POST /v1/catalog/items/details`
Returns details for one or more catalog items. Auth: Sesi + CSRF.

### `POST /v1/catalog/items/details/complete`
Returns list of item details complete with user ownership and economy information. Batch version of GetItemDetailsComplete. Items with critical errors are returned in ItemErrors with their corresponding HTTP status code (404 for not-found, 500 for other errors). Auth: Sesi + CSRF.

### `POST /v1/topic/get-topics`
Gets topics for a populated request, or trending queries when the request has no topic inputs. Topics and queries are mutually exclusive in the response. Auth: Sesi + CSRF.

## Inventory Api v2 — `inventory` (15 route, 12 GET)

Basis: `https://inventory.roblox.com`

### `GET /v2/assets/{assetId}/owners`
Gets a list of owners of an asset. Auth: Publik.

### `GET /v2/collectible-items/{collectibleItemId}/owners`
Gets a list of owners of a collectible item. Auth: Publik.

### `GET /v2/users/{userId}/inventory`
Get user's inventory by multiple Roblox.Platform.Assets.AssetType. Auth: Publik.

### `GET /v2/users/{userId}/inventory/{assetTypeId}`
Gets user's inventory based on specific asset type Auth: Publik.

### `DELETE /v2/inventory/asset/{assetId}`
Give up an asset owned by the authenticated user. Assets that are created by Roblox user or are limited edition are not eligible for deletion and will return NotEligibleForDelete. Auth: Sesi + CSRF.

### `GET /v1/packages/{packageId}/assets`
Given a package ID, returns the list of asset IDs for that package Auth: Publik.

### `GET /v1/users/{userId}/assets/collectibles`
Gets all collectible assets owned by the specified user. Auth: Publik.

### `GET /v1/users/{userId}/can-view-inventory`
Gets whether the specified user's inventory can be viewed. Auth: Publik.

### `GET /v1/users/{userId}/categories`
Return inventory categories for a user Auth: Publik.

### `GET /v1/users/{userId}/categories/favorites`
Return favorites categories for a user Auth: Publik.

### `GET /v1/users/{userId}/items/{itemType}/{itemTargetId}`
Gets owned items of the specified item type. Game Servers can make requests for any user, but can only make requests for game passes that belong to the place sending the request. Place creators can make requests as if they were the Game Server. Auth: Publik.

### `GET /v1/users/{userId}/items/{itemType}/{itemTargetId}/is-owned`
Gets whether a user owns an item of type itemType with id itemTargetId. Auth: Publik.

### `GET /v1/users/{userId}/places/inventory`
Gets Created, MyGames, or OtherGames places inventory for a user Auth: Publik.

### `POST /v1/collections/items/{itemType}/{itemTargetId}`
Adds an item to the appropriate collection Auth: Sesi + CSRF.

### `DELETE /v1/collections/items/{itemType}/{itemTargetId}`
Removes an item to the appropriate collection Auth: Sesi + CSRF.

## Economy Api v1 — `economy` (1 route, 1 GET)

Basis: `https://economy.roblox.com`

### `GET /v1/user/currency`
Gets currency for the authenticated user. Auth: Sesi (terverifikasi 401/403). ★

## Develop Api v2 — `develop` (36 route, 22 GET)

Basis: `https://develop.roblox.com`

### `GET /v2/assets/{id}/versions`
Retrieves asset information for the specified asset ID. The authenticated user must be able to manage the asset or granted by package permission. Auth: Sesi.

### `GET /v2/places/{placeId}`
Gets the place configuration for the place with the id placeId Auth: Sesi.

### `PATCH /v2/places/{placeId}`
Updates the place configuration for the place with the id placeId Auth: Sesi + CSRF.

### `PATCH /v2/universes/{universeId}/configuration`
Update universe settings for an owned universe. V2 Contains data for avatar scale and asset override. Auth: Sesi + CSRF.

### `DELETE /v2/teamtest/{placeId}`
Close a game instance that is being used for team testing Auth: Sesi + CSRF.

### `GET /v1/assets/voting`
Gets the voting information of the given assets Auth: Sesi.

### `GET /v1/gametemplates`
Gets a page of templates that can be used to start off making games. Auth: Sesi.

### `GET /v1/groups/{groupId}/universes`
Gets a list of universes for the given group. Auth: Sesi/izin (terverifikasi 403). ★

### `GET /v1/places/{placeId}/teamcreate/active_session/members`
List of users in the active Team Create session Auth: Sesi.

### `GET /v1/plugins`
Gets plugin details by ids. Auth: Sesi.

### `GET /v1/universes/{universeId}`
Gets a Roblox.Api.Develop.Models.UniverseModel. Auth: Publik (terverifikasi). ★

### `GET /v1/universes/{universeId}/activation-eligibility`
Returns the result of various checks for a user's eligibility to activate a given universe from private to public universeId for authenticated user Auth: Sesi.

### `GET /v1/universes/{universeId}/configuration`
Get settings for an owned universe. Auth: Sesi.

### `PATCH /v1/universes/{universeId}/configuration`
Update universe settings for an owned universe. Auth: Sesi + CSRF.

### `GET /v1/universes/{universeId}/configuration/playtesters`
Get the list of playtesters for an owned universe. Auth: Sesi.

### `POST /v1/universes/{universeId}/configuration/playtesters`
Add playtesters to an owned universe. Existing ids are ignored (additive union). Auth: Sesi + CSRF.

### `DELETE /v1/universes/{universeId}/configuration/playtesters`
Remove playtesters from an owned universe. Auth: Sesi + CSRF.

### `GET /v1/universes/{universeId}/configuration/vip-servers`
Get settings for an owned universe's VIP servers. Auth: Sesi.

### `GET /v1/universes/{universeId}/permissions`
Returns list of granted and declined permissions related to the universe with the id universeId for authenticated user Auth: Sesi.

### `GET /v1/universes/{universeId}/places`
Gets a list of places for a universe. Auth: Publik (terverifikasi). ★

### `GET /v1/universes/{universeId}/teamcreate`
Gets TeamCreate settings for an Roblox.Platform.Universes.IUniverse. Auth: Sesi.

### `PATCH /v1/universes/{universeId}/teamcreate`
Edit team create settings for a universe. Auth: Sesi + CSRF.

### `GET /v1/universes/multiget`
Gets a list of universes. Auth: Sesi.

### `GET /v1/universes/multiget/permissions`
Returns an array of granted and declined permissions related to the universes with the ids in ids for the authenticated user. Auth: Sesi.

### `GET /v1/universes/multiget/teamcreate`
Gets TeamCreate settings for multiple universes specified by Ids Auth: Sesi.

### `GET /v1/universes/user-public-publish-eligibility`
Returns the result of various checks for a user's eligibility to publish a public universe Auth: Sesi.

### `GET /v1/user/groups/canmanage`
Gets a list of Groups that a user can manage. Auth: Sesi.

### `GET /v1/user/groups/canmanagegamesoritems`
Gets a list of groups a user can manage games or items for. Auth: Sesi.

### `GET /v1/user/universes`
Gets a list of universes for the authenticated user. Auth: Sesi.

### `POST /v1/places/{placeId}`
Updates the place configuration for the place with the id placeId Auth: Sesi + CSRF.

### `PATCH /v1/places/{placeId}`
Updates the place configuration for the place with the id placeId Auth: Sesi + CSRF.

### `POST /v1/universes/{universeId}/activate`
Activates a universes. Auth: Sesi + CSRF.

### `POST /v1/universes/{universeId}/configuration/playtesters/eligibility`
Check whether each candidate user can currently be added as a private playtester. Auth: Sesi + CSRF.

### `POST /v1/universes/{universeId}/deactivate`
Deactivates a universe. Auth: Sesi + CSRF.

### `PATCH /v1/plugins/{pluginId}`
Updates a plugin. Auth: Sesi + CSRF.

### `DELETE /v1/universes/{universeId}/teamcreate/memberships`
Removes a user from a TeamCreate permissions list. Auth: Sesi + CSRF.

## Account Information Api v1 — `accountinformation` (16 route, 8 GET)

Basis: `https://accountinformation.roblox.com`

### `GET /v1/birthdate`
Get the user's birthdate Auth: Sesi.

### `GET /v1/description`
Get the user's description Auth: Sesi.

### `POST /v1/description`
Update the user's description Auth: Sesi + CSRF.

### `GET /v1/gender`
Get the user's gender Auth: Sesi.

### `POST /v1/gender`
Update the user's gender Auth: Sesi + CSRF.

### `GET /v1/metadata`
Get the metadata Auth: Sesi.

### `GET /v1/phone`
Get Verified Phone Number Auth: Sesi.

### `POST /v1/phone`
Set Phone Number Auth: Sesi + CSRF.

### `GET /v1/promotion-channels`
Get the user's promotion channels Auth: Sesi.

### `POST /v1/promotion-channels`
Update the user's promotion channels Auth: Sesi + CSRF.

### `GET /v1/users/{userId}/promotion-channels`
Get promotion channels for a given user ID Auth: Publik.

### `GET /v1/users/{userId}/roblox-badges`
Returns a list of Roblox badges belonging to a user. Auth: Publik.

### `POST /v1/email/verify`
Verify the user's email address from token Auth: Sesi + CSRF.

### `POST /v1/phone/delete`
Delete Phone Auth: Sesi + CSRF.

### `POST /v1/phone/resend`
Resend Phone code Auth: Sesi + CSRF.

### `POST /v1/phone/verify`
Verify Phone Auth: Sesi + CSRF.

## AccountSettings Api v1 — `accountsettings` (15 route, 8 GET)

Basis: `https://accountsettings.roblox.com`

### `GET /v1/account/settings/account-country`
Get a user's current account country setting. Auth: Sesi.

### `POST /v1/account/settings/account-country`
Updates the user's account country. Auth: Sesi + CSRF.

### `GET /v1/account/settings/metadata`
Returns metadata used by the account settings page Auth: Sesi.

### `GET /v1/email`
Gets the authenticated user's email address and verified status Auth: Sesi.

### `POST /v1/email`
Updates the authenticated user's email address Auth: Sesi + CSRF.

### `PATCH /v1/email`
Updates the authenticated user's email address Auth: Sesi + CSRF.

### `GET /v1/emails`
Gets the authenticated user's verified email and pending (unverified) email if one exists Auth: Sesi.

### `GET /v1/themes/{consumerType}/{consumerId}`
returns the theme type for a specific consumer. Auth: Sesi.

### `PATCH /v1/themes/{consumerType}/{consumerId}`
Modify the theme type for consumer. Auth: Sesi + CSRF.

### `GET /v1/themes/types`
returns all the enabled theme types. Auth: Sesi.

### `GET /v1/trade-privacy`
Get a user's trade privacy setting Auth: Sesi.

### `POST /v1/trade-privacy`
Updates a user's trade privacy setting Auth: Sesi + CSRF.

### `GET /v1/trade-value`
Get a user's trade quality filter setting Auth: Sesi.

### `POST /v1/trade-value`
Updates a user's trade quality filter setting Auth: Sesi + CSRF.

### `POST /v1/email/verify`
Send verify email to the authenticated user's email address Auth: Sesi + CSRF.

## Authentication Api v3 — `auth` (95 route, 30 GET)

Basis: `https://auth.roblox.com`

### `POST /v3/logout`
Destroys the current authentication session while reporting metrics like url and reason for logout. Auth: Endpoint kredensial.

### `POST /v3/users/{userId}/two-step-verification/login`
Authenticates as a user given a two step verification verification token. Auth: Endpoint kredensial.

### `GET /v2/auth/metadata`
Gets Auth meta data Auth: Publik (pra-login).

### `GET /v2/metadata`
Get the metadata Auth: Publik (pra-login).

### `GET /v2/passwords/current-status`
Returns password status for current user, asynchronously. Auth: Publik (pra-login).

### `GET /v2/passwords/reset`
Gets metadata needed for the password reset view. Auth: Publik (pra-login).

### `POST /v2/passwords/reset`
Resets a password for a user that belongs to the password reset ticket. Auth: Endpoint kredensial.

### `GET /v2/passwords/validate`
Endpoint for checking if a password is valid. Auth: Publik (pra-login).

### `POST /v2/passwords/validate`
Endpoint for checking if a password is valid. Auth: Endpoint kredensial.

### `GET /v2/recovery/metadata`
Get metadata for forgot endpoints Auth: Publik (pra-login).

### `GET /v2/revert/account`
Get Revert Account ticket info Auth: Publik (pra-login).

### `POST /v2/revert/account`
Submit Revert Account Request Auth: Endpoint kredensial.

### `GET /v2/username/change/price`
Get the current price for a username change Auth: Publik (pra-login).

### `GET /v2/usernames`
Gets a list of existing usernames on Roblox based on the query parameters Auth: Publik (pra-login).

### `GET /v2/usernames/validate`
Checks if a username is valid. Auth: Publik (pra-login).

### `POST /v2/usernames/validate`
Checks if a username is valid. Auth: Endpoint kredensial.

### `POST /v2/identity-verification/login`
Endpoint for login with identity verification Auth: Endpoint kredensial.

### `POST /v2/login`
Authenticates a user. Auth: Endpoint kredensial.

### `POST /v2/login/linked`
Endpoint for logging in a user, specifically for linked authentication on PCGDK Auth: Endpoint kredensial.

### `POST /v2/logout`
Destroys the current authentication session. Auth: Endpoint kredensial.

### `POST /v2/logoutfromallsessionsandreauthenticate`
Logs out user from all other sessions. Auth: Endpoint kredensial.

### `POST /v2/passwords/reset/send`
Sends a password reset email or challenge to the specified target. Auth: Endpoint kredensial.

### `POST /v2/passwords/reset/verify`
Verifies a password reset challenge solution. Auth: Endpoint kredensial.

### `POST /v2/revert/invalidate-tickets`
Invalidates all account security tickets for the authenticated user. This endpoint should be called before enrolling in EPP to ensure old revert links cannot be used. Auth: Endpoint kredensial.

### `POST /v2/session/refresh`
Logs out user from the current session and create a new one. Auth: Endpoint kredensial.

### `POST /v2/signup`
Endpoint for signing up a new user Auth: Endpoint kredensial.

### `POST /v2/signup/linked`
Endpoint for signing up a new user through linked authentication. Auth: Endpoint kredensial.

### `POST /v2/user/passwords/change`
Changes the password for the authenticated user. Auth: Endpoint kredensial.

### `POST /v2/username`
Change the user's username Auth: Endpoint kredensial.

### `POST /v2/usernames/recover`
Sends an email of all accounts belonging to an email Auth: Endpoint kredensial.

### `GET /v1/account-creation/metadata`
Get metadata for adding auth methods. Auth: Publik (pra-login).

### `GET /v1/account/pin`
Gets the account pin status. Auth: Publik (pra-login).

### `POST /v1/account/pin`
Request to create the account pin. Auth: Endpoint kredensial.

### `PATCH /v1/account/pin`
Request made to update the account pin on the account. Auth: Endpoint kredensial.

### `DELETE /v1/account/pin`
Request for deletes the account pin from the account. Auth: Endpoint kredensial.

### `GET /v1/auth/metadata`
Gets Auth meta data Auth: Publik (pra-login).

### `GET /v1/client-assertion`
Creates a client assertion to be used when generating an auth ticket. Auth: Publik (pra-login).

### `GET /v1/external/{identityProviderId}/sso/oauth/callback`
OAuth callback for identity providers that return the authorization code on a GET redirect (Okta, Google). Auth: Publik (pra-login).

### `POST /v1/external/{identityProviderId}/sso/oauth/callback`
OAuth callback for identity providers that POST the authorization code as form fields (Apple form_post). Apple's first-auth `user` JSON is parsed and carried to identity storage; the form `id_token` is ignored. Web login exchanges code via PKCE and does Auth: Endpoint kredensial.

### `GET /v1/external/{identityProviderId}/sso/oauth/init`
Signs a user up for Roblox and links the account to the authenticated external provider ID via OAuth. Auth: Publik (pra-login).

### `GET /v1/metadata`
Get the metadata Auth: Publik (pra-login).

### `GET /v1/passkey/su-eligibility`
Checks whether the authenticated user is eligible for silent passkey upgrade. Route and response are intentionally obfuscated ("su-eligibility" = "silent-upgrade-eligibility"). Auth: Publik (pra-login).

### `GET /v1/passwords/validate`
Endpoint for checking if a password is valid. Auth: Publik (pra-login).

### `POST /v1/passwords/validate`
Endpoint for checking if a password is valid. Auth: Endpoint kredensial.

### `GET /v1/recovery/metadata`
Get metadata for forgot endpoints Auth: Publik (pra-login).

### `GET /v1/revert/account`
Get Revert Account ticket info Auth: Publik (pra-login).

### `POST /v1/revert/account`
Submit Revert Account Request Auth: Endpoint kredensial.

### `GET /v1/social/connected-providers`
Get social network user information if the given social auth method is connected to current user. Auth: Publik (pra-login).

### `GET /v1/username/change/price`
Get the current price for a username change Auth: Publik (pra-login).

### `GET /v1/usernames`
Gets a list of existing usernames on Roblox based on the query parameters Auth: Publik (pra-login).

### `GET /v1/usernames/validate`
Checks if a username is valid. Auth: Publik (pra-login).

### `POST /v1/usernames/validate`
Checks if a username is valid. Auth: Endpoint kredensial.

### `GET /v1/validators/email`
Tries to check if an email is valid Auth: Publik (pra-login).

### `GET /v1/validators/recommendedUsernameFromDisplayName`
Validates the given display name, and if valid, will convert it to a valid username and return suggested username(s) if available. Auth: Publik (pra-login).

### `POST /v1/validators/recommendedUsernameFromDisplayName`
Validates the given display name, and if valid, will convert it to a valid username and return suggested username(s) if available. Auth: Endpoint kredensial.

### `GET /v1/validators/username`
Tries to get a valid username if the current username is taken Auth: Publik (pra-login).

### `POST /v1/validators/username`
Tries to get a valid username if the current username is taken This is a POST request and explicitly does not receive the parameter values from the query Auth: Endpoint kredensial.

### `GET /v1/xbox/connection`
Check if the current user has an Xbox connected. Also returns the gamertag of the Xbox account if connected. Auth: Publik (pra-login).

### `GET /v1/xbox/get-login-consecutive-days`
Get the consecutive days the xbox user has been logged in. Auth: Publik (pra-login).

### `POST /v1/account/pin/lock`
Request to locks the account which has an account pin enabled. Auth: Endpoint kredensial.

### `POST /v1/account/pin/unlock`
Requests to unlock the account pin. Auth: Endpoint kredensial.

### `POST /v1/account/upgrade`
Attaches a sign-in credential to the calling account. Auth: Endpoint kredensial.

### `POST /v1/external/{identityProviderId}/sso/native/nonce`
Reserves a nonce for a native SSO sign-in attempt. Auth: Endpoint kredensial.

### `POST /v1/external/{identityProviderId}/sso/saml/assertion-consumer-service`
SAML Assertion Consumer Service endpoint that external identity provider calls post user authentication. Auth: Endpoint kredensial.

### `POST /v1/external/access`
Signs a user up for Roblox and links the account to the authenticated external provider ID. Auth: Endpoint kredensial.

### `POST /v1/external/login`
Logs in a user to Roblox based on the user's authenticated external provider session Auth: Endpoint kredensial.

### `POST /v1/external/loginAndLink`
Deprecated endpoint Logins in a user to Roblox, then links the Roblox account to the external provider ID Auth: Endpoint kredensial.

### `POST /v1/external/signup`
Signs a user up for Roblox and links the account to the authenticated external provider ID Auth: Endpoint kredensial.

### `POST /v1/external/unlink`
Unlink the logged in Roblox account from the current external provider ID Auth: Endpoint kredensial.

### `POST /v1/identity-verification/login`
Endpoint for login with identity verification Auth: Endpoint kredensial.

### `POST /v1/identity/initialize-login`
Initiates identifier-first login flow by returning a list of login methods for user(s). Auth: Endpoint kredensial.

### `POST /v1/login`
Authenticates a user. Auth: Endpoint kredensial.

### `POST /v1/login/linked`
Endpoint for logging in a user, specifically for linked authentication on PCGDK Auth: Endpoint kredensial.

### `POST /v1/logout`
Destroys the current authentication session. Auth: Endpoint kredensial.

### `POST /v1/logoutfromallsessionsandreauthenticate`
Logs out user from all other sessions. Auth: Endpoint kredensial.

### `POST /v1/passkey/DeleteCredentialBatch`
Disables a batch of credentials for the specified user. Auth: Endpoint kredensial.

### `POST /v1/passkey/finish-ar-preauth-registration`
Finishes account recovery pre-auth passkey registration by validating the recovery session, deactivating the user's password, and completing passkey registration. Auth: Endpoint kredensial.

### `POST /v1/passkey/finish-preauth-registration`
(tanpa deskripsi di docs) Auth: Endpoint kredensial.

### `POST /v1/passkey/FinishRegistration`
Complete Passkey registration by providing credential creation options. Auth: Endpoint kredensial.

### `POST /v1/passkey/ListCredentials`
List a user's registered passkeys. Auth: Endpoint kredensial.

### `POST /v1/passkey/RenameCredential`
Rename a credential for the specified user. Auth: Endpoint kredensial.

### `POST /v1/passkey/start-authentication-by-user`
Initializes passkey authentication for the user(s) corresponding to the identifier provided. Auth: Endpoint kredensial.

### `POST /v1/passkey/start-preauth-registration`
Initiates  Passkey preauthenticated registration by providing credential creation options. Auth: Endpoint kredensial.

### `POST /v1/passkey/StartAuthentication`
Provides a challenge for the Passkey to authenticate. Auth: Endpoint kredensial.

### `POST /v1/passkey/StartRegistration`
Initiates Passkey registration by providing credential creation options. Auth: Endpoint kredensial.

### `POST /v1/revert/invalidate-tickets`
Invalidates all account security tickets for the authenticated user. This endpoint should be called before enrolling in EPP to ensure old revert links cannot be used. Auth: Endpoint kredensial.

### `POST /v1/session/refresh`
Logs out user from the current session and create a new one. Auth: Endpoint kredensial.

### `POST /v1/signup`
Endpoint for signing up a new user Auth: Endpoint kredensial.

### `POST /v1/signup/linked`
Endpoint for signing up a new user through linked authentication. Auth: Endpoint kredensial.

### `POST /v1/social/{provider}/disconnect`
Removes the given social authentication method from current Roblox user if it is connected. Auth: Endpoint kredensial.

### `POST /v1/user/passwords/change`
Changes the password for the authenticated user. Auth: Endpoint kredensial.

### `POST /v1/username`
Change the user's username Auth: Endpoint kredensial.

### `POST /v1/usernames/recover`
Sends an email of all accounts belonging to an email Auth: Endpoint kredensial.

### `POST /v1/xbox/disconnect`
Unlink the current ROBLOX account from the Xbox live account. Auth: Endpoint kredensial.

### `POST /v1/xbox/translate`
Translate the xbox user to roblox user. Auth: Endpoint kredensial.

## TwoStepVerification Api v1 — `twostepverification` (31 route, 3 GET)

Basis: `https://twostepverification.roblox.com`

### `GET /v1/metadata`
Gets two step verification system metadata. Auth: Sesi.

### `GET /v1/users/{userId}/configuration`
Gets two step verification configuration for the specified user. Auth: Sesi.

### `GET /v1/users/{userId}/recovery-codes`
Gets the current status of recovery codes for a user. Auth: Sesi.

### `POST /v1/users/{userId}/challenges/authenticator/verify`
Verifies a two step verification challenge code via authenticator app. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/cross-device/retract`
Reverts a user's dialog state from ACTIVE to PENDING. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/cross-device/retry`
Retry a Cross Device two step verification approval. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/cross-device/verify`
Verifies a two step verification approval via Cross Device. Cross Device approval does not use a verification code. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/email/send-code`
Sends a two step verification challenge code via email. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/email/verify`
Verifies a two step verification challenge with a code sent via email. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/passkey/verify-finish`
Validates the assertion data returned by the passkey. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/passkey/verify-start`
Provides a challenge for the passkey to authenticate. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/password/verify`
Verifies a two step verification challenge with a password (code). Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/recovery-codes/verify`
Verifies a two step verification challenge via a recovery code. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/security-key/verify-finish`
Validates the assertion data returned by the security key. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/security-key/verify-start`
Provides a challenge for the security key to authenticate. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/sms/send-code`
Sends a two step verification code via SMS for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/challenges/sms/verify`
Verifies a two step verification challenge with a code sent via SMS. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/authenticator/disable`
Disables two step verification via authenticator for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/authenticator/enable`
Initiates enabling authenticator-based two step verification for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/authenticator/enable-verify`
Finishes enabling authenticator-based two step verification for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/email/disable`
Disables two step verification via email for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/email/enable`
Enables two step verification via email for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/security-key/disable`
Disables a batch of credentials for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/security-key/enable`
Initiates security key registration by providing credential creation options. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/security-key/enable-verify`
Finishes security key registration and stores credential. Enables security key as a 2sv media type if it is a user's first key. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/security-key/list`
List a user's registered security keys. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/security-key/rename`
Rename a user's security key. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/sms/disable`
Disables two step verification via SMS for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/configuration/sms/enable`
Enables two step verification via SMS for the specified user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/recovery-codes/clear`
Clears any existing recovery codes for the user. Auth: Sesi + CSRF.

### `POST /v1/users/{userId}/recovery-codes/regenerate`
Clears any existing recovery codes and generates a new batch of recovery codes. Auth: Sesi + CSRF.

## Followings Api v2 — `followings` (5 route, 3 GET)

Basis: `https://followings.roblox.com`

### `GET /v2/users/{userId}/universes`
Gets all universes followed by a user. Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/users/{userId}/universes`
Gets all the followings between a user with userId and universes Auth: Sesi.

### `GET /v1/users/{userId}/universes/{universeId}/status`
Gets the status of a following relationship between a user and a universe. Auth: Sesi.

### `POST /v1/users/{userId}/universes/{universeId}`
Creates the following between a user with userId and universe with universeId Auth: Sesi + CSRF.

### `DELETE /v1/users/{userId}/universes/{universeId}`
Deletes the following between a user with userId and universe with universeId Auth: Sesi + CSRF.

## Notifications Api v2 — `notifications` (15 route, 8 GET)

Basis: `https://notifications.roblox.com`

### `GET /v2/push-notifications/chrome-manifest`
Get Chrome Manifest to link GCM project to Chrome Browser Auth: Sesi.

### `GET /v2/push-notifications/get-current-device-destination`
Gets the current device destination Auth: Sesi.

### `GET /v2/push-notifications/get-destinations`
Gets valid destinations associated with the signed user Auth: Sesi.

### `GET /v2/push-notifications/metadata`
Gets the corresponding metadata for the specified notification Auth: Sesi.

### `GET /v2/stream-notifications/get-latest-game-updates`
Get the latest non aggregated Game Updates sent to the logged in user Auth: Sesi.

### `GET /v2/stream-notifications/get-recent`
Gets the recent entries from the notification stream Auth: Sesi.

### `GET /v2/stream-notifications/metadata`
Get Notification Stream metadata. Auth: Sesi.

### `GET /v2/stream-notifications/unread-count`
Gets the count of unread Notification stream entries Auth: Sesi (terverifikasi 401/403). ★

### `POST /v2/push-notifications/deregister-all-devices`
De-register all devices to disable push notifications Auth: Sesi + CSRF.

### `POST /v2/push-notifications/deregister-current-device`
De-register current device to disable push notifications Auth: Sesi + CSRF.

### `POST /v2/push-notifications/deregister-current-device-ios-pushkit`
De-register current device to disable pushkit notifications Auth: Sesi + CSRF.

### `POST /v2/push-notifications/register-android-native`
Register Android Native for push notifications Auth: Sesi + CSRF.

### `POST /v2/push-notifications/register-ios-native`
Registers IOS device for push notifications Auth: Sesi + CSRF.

### `POST /v2/push-notifications/register-ios-pushkit`
Registers IOS device for pushkit notifications Auth: Sesi + CSRF.

### `POST /v2/stream-notifications/clear-unread`
Clears the unread Notification stream count Auth: Sesi + CSRF.

## PrivateMessages Api v1 — `privatemessages` (9 route, 5 GET)

Basis: `https://privatemessages.roblox.com`

### `GET /v1/announcements`
Migrate from RobloxWebsite project, return news notification for Private Message page Auth: Sesi.

### `GET /v1/announcements/metadata`
(tanpa deskripsi di docs) Auth: Sesi.

### `GET /v1/messages`
Gets a user's messages. Auth: Sesi.

### `GET /v1/messages/{messageId}`
Gets a message's details. Auth: Sesi.

### `GET /v1/messages/unread/count`
Gets unread messages for the authenticated user. Auth: Sesi.

### `POST /v1/messages/archive`
Archives a batch of messages. Auth: Sesi + CSRF.

### `POST /v1/messages/mark-read`
Marks a batch of messages as read. Auth: Sesi + CSRF.

### `POST /v1/messages/mark-unread`
Marks a batch of messages as unread. Auth: Sesi + CSRF.

### `POST /v1/messages/unarchive`
Unarchives a batch of messages. Auth: Sesi + CSRF.

## Trades Api v2 — `trades` (16 route, 9 GET)

Basis: `https://trades.roblox.com`

### `GET /v2/trades/{tradeId}`
Gets the details of a trade. Auth: Sesi.

### `GET /v2/users/{userId}/can-trade-with`
Checks if the user can trade with a specific user. Auth: Sesi.

### `GET /v2/users/{userId}/tradableItems`
Gets tradable items for a user. Auth: Sesi.

### `GET /v2/users/me/can-trade`
Checks if the calling user can trade with others. Auth: Sesi.

### `POST /v2/trades/{tradeId}/counter`
Counters an existing trade. Auth: Sesi + CSRF.

### `POST /v2/trades/send`
Sends a new trade. Auth: Sesi + CSRF.

### `GET /v1/trades/{tradeId}`
Gets detailed information about a trade. Auth: Sesi.

### `GET /v1/trades/{tradeStatusType}`
Fetches a list of the authenticated user's trades. Auth: Sesi.

### `GET /v1/trades/{tradeStatusType}/count`
Gets the total number of pending trades for the authenticated user. Inbound is the only accepted tradeStatusType. Auth: Sesi.

### `GET /v1/trades/metadata`
Gets metadata about the trade system. Auth: Sesi (terverifikasi 401/403). ★

### `GET /v1/users/{userId}/can-trade-with`
Returns whether you can trade with another user. Auth: Sesi (terverifikasi 401/403). ★

### `POST /v1/trades/{tradeId}/accept`
Accepts a trade. Auth: Sesi + CSRF.

### `POST /v1/trades/{tradeId}/counter`
Counters a trade. Auth: Sesi + CSRF.

### `POST /v1/trades/{tradeId}/decline`
Declines a trade. Auth: Sesi + CSRF.

### `POST /v1/trades/expire-outdated`
Deprecated. TradeSession are automatically set to expire while the inbound/outbound trades are fetched. Expires Outdated Inbound Trades for User Auth: Sesi + CSRF.

### `POST /v1/trades/send`
Sends a trade. Auth: Sesi + CSRF.

## PremiumFeatures Api v1 — `premiumfeatures` (2 route, 2 GET)

Basis: `https://premiumfeatures.roblox.com`

### `GET /v1/users/{userId}/premium-upsell-precheck`
Premium upsell precheck Auth: Sesi.

### `GET /v1/users/{userId}/validate-membership`
Get if a user has a Premium membership Auth: Sesi (terverifikasi 401/403). ★

## Contacts Api v1 — `contacts` (3 route, 1 GET)

Basis: `https://contacts.roblox.com`

### `GET /v1/user/tag/validate`
Validates the tag for a user Auth: Sesi.

### `POST /v1/user/get-tags`
Gets the tags for multiple users Auth: Sesi + CSRF.

### `POST /v1/user/tag`
Sets the tag for a user Auth: Sesi + CSRF.

## ItemConfiguration Api v1 — `itemconfiguration` (6 route, 2 GET)

Basis: `https://itemconfiguration.roblox.com`

### `GET /v1/creations/get-assets`
Gets the user created asset information filtered by the given asset type. Auth: Sesi.

### `GET /v1/preferences/publishing`
(tanpa deskripsi di docs) Auth: Sesi.

### `POST /v1/preferences/publishing`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `PATCH /v1/preferences/publishing`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `DELETE /v1/preferences/publishing`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `POST /v1/creations/get-asset-details`
Gets the asset status and other configuration details for the given assetIds list. Auth: Sesi + CSRF.

## Asset Delivery Api v2 — `assetdelivery` (14 route, 12 GET)

Basis: `https://assetdelivery.roblox.com`

### `GET /v2/alias/{alias}`
(tanpa deskripsi di docs) Auth: Publik.

### `GET /v2/asset`
(tanpa deskripsi di docs) Auth: Publik.

### `GET /v2/assetId/{assetId}`
(tanpa deskripsi di docs) Auth: Publik.

### `GET /v2/assetId/{assetId}/version/{versionNumber}`
(tanpa deskripsi di docs) Auth: Publik.

### `GET /v2/marAssetHash/{marAssetHash}/marCheckSum/{marCheckSum}`
(tanpa deskripsi di docs) Auth: Publik.

### `POST /v2/assets/batch`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `GET /v1/alias/{alias}`
Retrieves an asset by its alias (universeID/name) Auth: Publik.

### `GET /v1/asset`
(tanpa deskripsi di docs) Auth: Publik.

### `GET /v1/assetId/{assetId}`
Retrieves an asset by its ID Auth: Publik.

### `GET /v1/assetId/{assetId}/version/{versionNumber}`
Retrieves an asset by its ID and version number. Auth: Publik.

### `GET /v1/marAssetHash/{marAssetHash}/marCheckSum/{marCheckSum}`
Retrieves an asset by its mar (moderation agnostic) hash and mar (moderation agnostic) checksum. Auth: Publik.

### `GET /v1/openCloud/assetId/{assetId}`
Retrieves an asset by its ID with OpenCloud auth. Auth: Publik.

### `GET /v1/openCloud/assetId/{assetId}/version/{versionNumber}`
Retrieves an asset by its ID and version number with OpenCloud auth. Auth: Publik.

### `POST /v1/assets/batch`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

## Publish Api v1 — `publish` (6 route, 1 GET)

Basis: `https://publish.roblox.com`

### `GET /v1/asset-quotas`
List asset quotas of the given resource type and asset type. Auth: Sesi.

### `POST /v1/audio`
Published an audio file and returns the new asset info. Auth: Sesi + CSRF.

### `POST /v1/audio/verify`
Verifies an audio file and returns a product that you can purchase to publish the audio file. Auth: Sesi + CSRF.

### `POST /v1/badges/{badgeId}/icon`
Overwrites a badge icon with a new one. Auth: Sesi + CSRF.

### `POST /v1/games/{gameId}/thumbnail/image`
Uploads a game thumbnail. Auth: Sesi + CSRF.

### `POST /v1/plugins/{pluginId}/icon`
Overwrites a plugin icon with a new one. Auth: Sesi + CSRF.

## Ads Api v1 — `ads` (4 route, 2 GET)

Basis: `https://ads.roblox.com`

### `GET /v1/sponsored-pages`
Retrieves sponsored pages to serve to a user on a specific device type in a specific country. Auth: Sesi.

### `GET /v1/sponsored/catalog-assets/{targetId}/create`
Returns the asset information for creating a new sponsored campaign. Auth: Sesi.

### `POST /v1/ads-tracking/click`
Records an ad click. Auth: Sesi + CSRF.

### `POST /v1/sponsored-games/click`
Records clicks for sponsored games. Auth: Sesi + CSRF.

## EngagementPayouts Api v1 — `engagementpayouts` (1 route, 1 GET)

Basis: `https://engagementpayouts.roblox.com`

### `GET `/v1/universe-payout-history``
Gets the engagement payout history for a specific universe and a given date range, specified by start and end dates. Auth: Sesi.

## Locale Api v1 — `locale` (9 route, 7 GET)

Basis: `https://locale.roblox.com`

### `GET /v1/country-regions`
Get list of country regions sorted by localized name Auth: Publik.

### `GET /v1/locales`
Get list of Supported locales with user locus information. Auth: Publik.

### `GET /v1/locales/supported-locales`
Get list of supported locales sorted by the Native Name property. Auth: Publik.

### `GET /v1/locales/supported-locales-for-creators`
(tanpa deskripsi di docs) Auth: Publik.

### `GET /v1/locales/supported-locales-for-feature`
Get list of Supported locales for a specific feature. Auth: Publik.

### `GET /v1/locales/user-locale`
Gets user locale. If user is absent returns, locale from http request object. Auth: Publik.

### `GET /v1/locales/user-localization-locus-supported-locales`
Gets each of a user's localization locus supported locales. A localization locus supported locale is a page (or group of pages) that have been defined by the International team which need independent locale support. Auth: Publik.

### `POST /v1/locales/set-show-roblox-translations`
Sets whether translations suggested by Roblox will be shown to the user. Auth: Sesi + CSRF.

### `POST /v1/locales/set-user-supported-locale`
Sets user's supported locale. Null supported locale will clear out user's supported locale (set users' supported locale to null) Auth: Sesi + CSRF.

## ClientSettings Api v2 — `clientsettings` (10 route, 10 GET)

Basis: `https://clientsettings.roblox.com`

### `GET /v2/android-binaries/{version}/channels/{channelName}`
Retrieve the Android binary information for a given version and channel name. Auth: Publik.

### `GET /v2/client-version/{binaryType}`
Get client version information for specific binary type Auth: Publik.

### `GET /v2/client-version/{binaryType}/channel/{channelName}`
Get client version information for specific binary type Auth: Publik.

### `GET /v2/compression-dictionaries`
Returns a listing of all known compression dictionaries, including their SHA256 and creation date. This will be sorted by creation date, with the most recent dictionaries first. Auth: Publik.

### `GET /v2/compression-dictionaries/{dictionarySha256}`
Returns the specified compression dictionary as a file download. Auth: Publik.

### `GET /v2/ota-version/{binaryType}`
Get OTA information for a specific binary type with a given version on some channel. Returns empty list if no updates are found or channel/application with the given version does not exist in CVS. Auth: Publik.

### `GET /v2/user-channel`
Get channel name for currently logged in user Auth: Publik.

### `GET /v1/client-version/{binaryType}`
Get client version information for specific binary type Auth: Publik.

### `GET /v1/installer-cdns`
Get information about which CDNs to use for installation. Auth: Publik.

### `GET /v1/mobile-client-version`
Get mobile client version information based on app version parameter Auth: Publik.

## GameInternationalization Api v2 — `gameinternationalization` (66 route, 29 GET)

Basis: `https://gameinternationalization.roblox.com`

### `GET /v2/supported-languages/games/{gameId}`
Get the supported languages for a game. Auth: Sesi.

### `GET /v1/autolocalization/metadata`
Metadata for AutoLocalization Configuration Auth: Sesi.

### `GET /v1/automatic-translation/games/{gameId}/feature-status`
Checks if automatic translation can be enabled for a game. The user must still have proper permissions for the game to get this info. Auth: Sesi.

### `GET /v1/automatic-translation/games/{gameId}/quota`
Returns the automatic translation quota info for a game. The user must still have proper permissions for the game to get this info. Auth: Sesi.

### `GET /v1/automatic-translation/languages/{languageCode}/target-languages`
Checks if the requested target languages are allowed for automatic translation based on the source language. If there are no requested target languages, then all allowed target languages for the source language will be returned. Auth: Sesi.

### `GET /v1/badges/{badgeId}/icons`
Get all icons for a badge Auth: Sesi.

### `GET /v1/badges/{badgeId}/name-description`
(tanpa deskripsi di docs) Auth: Sesi.

### `GET /v1/developer-products/{developerProductId}/icons`
Get all icons for a developer product Auth: Sesi.

### `GET /v1/developer-products/{developerProductId}/name-description`
Get all names and descriptions of a developer product Auth: Sesi.

### `GET /v1/game-icon/games/{gameId}`
Get all icons for a game Auth: Sesi.

### `GET /v1/game-localization-status/{gameId}/translation-counts`
Gets the language translation counts for all languages of a game Auth: Sesi.

### `GET /v1/game-localization-status/translation-counts-for-language-or-locale`
Gets the language translation counts for the specified table. The languages to retrieve must be provided. Auth: Sesi.

### `GET /v1/game-passes/{gamePassId}/icons`
Get all icons for a game pass Auth: Sesi.

### `GET /v1/game-passes/{gamePassId}/name-description`
Get all names and descriptions of a game pass Auth: Sesi.

### `GET /v1/game-thumbnails/games/{gameId}/images`
Get the localized image ids in all languages for a game. Auth: Sesi.

### `GET /v1/name-description/games/{gameId}`
Gets a game's name and description in all supported languages Auth: Sesi.

### `PATCH /v1/name-description/games/{gameId}`
Updates a game's name and/or description in multiple languages. Auth: Sesi + CSRF.

### `GET /v1/name-description/metadata`
Rollout settings for name/description migration to new page Auth: Sesi.

### `GET /v1/source-language/games/{gameId}`
Gets the source language of a game Auth: Sesi.

### `PATCH /v1/source-language/games/{gameId}`
Sets the source language of a game Auth: Sesi + CSRF.

### `GET /v1/source-language/games/{gameId}/language-with-locales`
Gets the source language of a game Auth: Sesi.

### `GET /v1/supported-languages/games/{gameId}`
Get the supported languages for a game. Auth: Sesi.

### `PATCH /v1/supported-languages/games/{gameId}`
Add or remove supported languages for a game. Auth: Sesi + CSRF.

### `GET /v1/supported-languages/games/{gameId}/automatic-translation-status`
Get the automatic translation status of supported languages for a game. Auth: Sesi.

### `GET /v1/supported-languages/games/{gameId}/in-experience-language-selection`
Get the user's in-experience language selector languages for a game. Auth: Sesi.

### `GET /v1/supported-languages/games/{gameId}/universe-display-info-automatic-translation-settings`
Get UniverseDisplayInfo automatic translation settings. Auth: Sesi.

### `GET /v1/supported-languages/metadata`
Rollout settings for supported languages of a game Auth: Sesi.

### `GET /v1/translation-analytics/games/{gameId}/download-translation-analytics-report`
Download translation analytics report after the report is ready Auth: Sesi.

### `GET /v1/translation-analytics/metadata`
Get metadata related to UI and rollout settings Auth: Sesi.

### `GET /v1/ui-configurations`
Get ui configurations for frontend to use. Auth: Sesi.

### `GET /v1/user-localization-settings/player-choice/{universeId}`
Get user player choice settings for universe. Auth: Sesi.

### `GET /v1/user-localization-settings/universe/{universeId}`
Get user localization settings for universe. Auth: Sesi.

### `POST /v1/user-localization-settings/universe/{universeId}`
Set user localization settings for universe. Auth: Sesi + CSRF.

### `POST /v1/autolocalization/games/{gameId}/autolocalizationtable`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `PATCH /v1/autolocalization/games/{gameId}/autolocalizationtable`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `POST /v1/badges/{badgeId}/icons/language-codes/{languageCode}`
Update a badge's icon Auth: Sesi + CSRF.

### `DELETE /v1/badges/{badgeId}/icons/language-codes/{languageCode}`
Delete a localized icon from a badge Auth: Sesi + CSRF.

### `POST /v1/developer-products/{developerProductId}/icons/language-codes/{languageCode}`
Update a developer product's icon Auth: Sesi + CSRF.

### `DELETE /v1/developer-products/{developerProductId}/icons/language-codes/{languageCode}`
Delete a localized icon from a developer product Auth: Sesi + CSRF.

### `POST /v1/game-icon/games/{gameId}/language-codes/{languageCode}`
Update a game's icon Auth: Sesi + CSRF.

### `DELETE /v1/game-icon/games/{gameId}/language-codes/{languageCode}`
Delete a localized icon from a game Auth: Sesi + CSRF.

### `POST /v1/game-passes/{gamePassId}/icons/language-codes/{languageCode}`
Update a game pass's icon Auth: Sesi + CSRF.

### `DELETE /v1/game-passes/{gamePassId}/icons/language-codes/{languageCode}`
Delete a localized icon from a game pass Auth: Sesi + CSRF.

### `POST /v1/game-thumbnails/games/{gameId}/language-codes/{languageCode}/alt-text`
Updates the game thumbnail alt text. Auth: Sesi + CSRF.

### `POST /v1/game-thumbnails/games/{gameId}/language-codes/{languageCode}/image`
Uploads the game thumbnail. Auth: Sesi + CSRF.

### `POST /v1/game-thumbnails/games/{gameId}/language-codes/{languageCode}/images/order`
Orders the specified image Ids for the game thumbnails. Auth: Sesi + CSRF.

### `POST /v1/name-description/games/translation-history`
Gets the history for name or description in a provided language. Auth: Sesi + CSRF.

### `POST /v1/translation-analytics/games/{gameId}/request-translation-analytics-report`
Request translation analytics report to be generated Auth: Sesi + CSRF.

### `PATCH /v1/autolocalization/games/{gameId}/settings`
Sets a game's auto-localization related settings Auth: Sesi + CSRF.

### `PATCH /v1/badges/{badgeId}/description/language-codes/{languageCode}`
Update localized description of a badge Auth: Sesi + CSRF.

### `PATCH /v1/badges/{badgeId}/name-description/language-codes/{languageCode}`
Update localized name and description of a badge Auth: Sesi + CSRF.

### `DELETE /v1/badges/{badgeId}/name-description/language-codes/{languageCode}`
Delete localized name and description of a badge Auth: Sesi + CSRF.

### `PATCH /v1/badges/{badgeId}/name/language-codes/{languageCode}`
Update localized name of a badge Auth: Sesi + CSRF.

### `PATCH /v1/developer-products/{developerProductId}/description/language-codes/{languageCode}`
Update localized description of a developer product Auth: Sesi + CSRF.

### `PATCH /v1/developer-products/{developerProductId}/name-description/language-codes/{languageCode}`
Update localized name and description of a developer product Auth: Sesi + CSRF.

### `DELETE /v1/developer-products/{developerProductId}/name-description/language-codes/{languageCode}`
Delete localized name and description of a developer product Auth: Sesi + CSRF.

### `PATCH /v1/developer-products/{developerProductId}/name/language-codes/{languageCode}`
Update localized name of a developer product Auth: Sesi + CSRF.

### `PATCH /v1/game-passes/{gamePassId}/description/language-codes/{languageCode}`
Update localized description of a game pass Auth: Sesi + CSRF.

### `PATCH /v1/game-passes/{gamePassId}/name-description/language-codes/{languageCode}`
Update localized name and description of a game pass Auth: Sesi + CSRF.

### `DELETE /v1/game-passes/{gamePassId}/name-description/language-codes/{languageCode}`
Delete localized name and description of a game pass Auth: Sesi + CSRF.

### `PATCH /v1/game-passes/{gamePassId}/name/language-codes/{languageCode}`
Update localized name of a game pass Auth: Sesi + CSRF.

### `PATCH /v1/localizationtable/gametables/{gameId}`
(tanpa deskripsi di docs) Auth: Sesi + CSRF.

### `PATCH /v1/supported-languages/games/{gameId}/languages/{languageCode}/automatic-translation-status`
Enable or disable automatic translation for a game and language. Auth: Sesi + CSRF.

### `PATCH /v1/supported-languages/games/{gameId}/languages/{languageCode}/image-translation-status`
Enable or disable image translation for a game and language. Auth: Sesi + CSRF.

### `PATCH /v1/supported-languages/games/{gameId}/languages/{languageCode}/universe-display-info-automatic-translation-settings`
Update the switch which controls if the UniverseDisplayInformation should be automatically translated. Auth: Sesi + CSRF.

### `DELETE /v1/game-thumbnails/games/{gameId}/language-codes/{languageCode}/images/{imageId}`
Deletes the game thumbnail. Auth: Sesi + CSRF.

## TranslationRoles Api v1 — `translationroles` (4 route, 3 GET)

Basis: `https://translationroles.roblox.com`

### `GET /v1/game-localization-roles/games/{gameId}/current-user/roles`
Retrieves the list of roles granted to current logged-in user Auth: Sesi.

### `GET /v1/game-localization-roles/games/{gameId}/roles/{role}/assignees`
Gets list of users assigned a specific role in a game. Auth: Sesi.

### `GET /v1/game-localization-roles/roles/{role}/current-user`
Gets the list of games and associated role assignment info for the requested user and role. Auth: Sesi.

### `PATCH /v1/game-localization-roles/games/{gameId}`
Assigns or revokes a role Auth: Sesi + CSRF.

## Service tanpa dokumentasi rujukan resmi (hasil probe live)

### `chat` — chat.roblox.com
Dokumentasi rujukan tidak diterbitkan; service menjawab `503`
(`code 9007`, "Service Instances Unavailable") pada probe
`POST /v2/get-user-conversations` dari lingkungan ini. Seluruh route chat
dikenal bersifat sesi (percakapan milik akun). Sample: `chat_conversations_probe`.

### `marketplace` — marketplace.roblox.com
Dokumentasi rujukan tidak diterbitkan. Route yang dikenal publik:
`GET /v1/productinfo?assetId=` (info produk untuk pembelian). Host ini
**tidak terjangkau sama sekali** dari lingkungan eksekusi ini (koneksi
gagal total berulang kali, curl exit 52), jadi tidak ada sample.
Sample upaya: `marketplace_product_info` (berisi catatan kegagalan transport).

### `search` — search.roblox.com (legacy, tanpa versi)
`GET /catalog/json?Keyword=&PageNumber=` — pencarian katalog gaya lama,
publik dan masih hidup (terverifikasi 200). Sample: `search_catalog_json_legacy`.

### `economy` (route tak terdokumentasi yang terverifikasi)
`GET /v2/assets/{assetId}/details` di economy.roblox.com tidak ada di
dokumentasi rujukan v1, tetapi publik dan hidup (200). Sample:
`economy_asset_details`. Sebaliknya `GET /v1/groups/{groupId}/currency`
(juga tak terdokumentasi) menjawab 403. Sample: `economy_group_currency`.

### `games` (route legacy tak terdokumentasi yang terverifikasi)
`GET /v1/games/votes?universeIds=` tidak lagi tercantum di dokumentasi
rujukan, tetapi masih menjawab 200 publik. Sample: `games_votes_legacy`.

### Service lain yang terverifikasi ada tetapi tanpa docs/probe API
`discovery`, `economycreator`, `textfilter` (root tidak menjawab dari
lingkungan ini), serta `voice`, `billing`, `gamejoin`, `gamepersistence`,
`groupsmoderation`, `metrics`, `midas`, `points`, `translations`,
`abtesting`, `cdnproviders`, `discussions` (terdaftar di daftar web API
komunitas/Fandom; `/docs` dan berkas rujukan domainnya 404). Tidak ada
route yang didokumentasikan untuk mereka di berkas ini.

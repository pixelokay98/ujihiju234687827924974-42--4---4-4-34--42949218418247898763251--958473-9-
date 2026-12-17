# Peta Endpoint nhentai API v2

Dihasilkan dari `openapi.json` resmi (https://nhentai.net/api/v2/openapi.json, OpenAPI 3.1.0, FastAPI) pada 2026-12-05.

**Total: 124 path, 143 operasi.** Dua skema autentikasi dideklarasikan di spec: `Authorization: User <token>` (token sesi user) dan `Authorization: Key <api_key>` (API key dari pengaturan akun). Kolom "Auth (spec)" mencatat yang dideklarasikan spec; kolom "Anonim" mencatat hasil uji nyata tanpa kredensial apa pun dari lingkungan ini (✓ = menjawab 200, 401 = ditolak, — = tidak diuji/bukan GET baca).

Keluarga: auth 9, blacklist 3, captcha 1, cdn 1, comments 3, config 1, favorites 2, galleries 18, gts 2, moderation 63, pow 1, search 1, tags 4, taxonomy 18, user 7, users 3, zones 5, root 1.


## (root) (1 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2` | — | — (tidak dideklarasikan) | ✓ 200 | 200: ApiRootResponse | Api Root |

## search (1 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/search` | query (query*), sort (query), page (query) | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: PaginatedResponse_GalleryListItem_; 422: HTTPValidationError; 429: ErrorResponse | Search Galleries |

## galleries (18 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/galleries` | page (query), per_page (query) | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: PaginatedResponse_GalleryListItem_; 422: HTTPValidationError; 429: ErrorResponse | Get All Galleries |
| GET | `/api/v2/galleries/tagged` | tag_id (query*), sort (query), page (query), per_page (query) | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: PaginatedResponse_GalleryListItem_; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Galleries By Tag |
| GET | `/api/v2/galleries/popular` | — | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200; 429: ErrorResponse | Get Popular Galleries |
| GET | `/api/v2/galleries/random` | — | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200; 429: ErrorResponse | Get Random Gallery |
| GET | `/api/v2/galleries/{gallery_id}` | gallery_id (path*), include (query) | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: GalleryDetailResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Gallery |
| GET | `/api/v2/galleries/{gallery_id}/related` | gallery_id (path*) | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: RelatedGalleriesResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Related Galleries |
| GET | `/api/v2/galleries/{gallery_id}/favorite` | gallery_id (path*) | API Key/User Token (wajib di spec) | — | 200: FavoriteResponse; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Check Favorite |
| POST | `/api/v2/galleries/{gallery_id}/favorite` | gallery_id (path*) | API Key/User Token (wajib di spec) | — | 200: FavoriteResponse; 401: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Add To Favorites |
| DELETE | `/api/v2/galleries/{gallery_id}/favorite` | gallery_id (path*) | API Key/User Token (wajib di spec) | — | 200: FavoriteResponse; 401: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Remove From Favorites |
| POST | `/api/v2/galleries/{gallery_id}/edit` | gallery_id (path*), JSON body | User Token (wajib di spec) | — | 200: SubmitEditResponse; 400: ErrorResponse; 401: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError | Submit Gallery Edit |
| GET | `/api/v2/galleries/{gallery_id}/suggestions` | gallery_id (path*), tier (query), limit (query) | API Key/User Token (wajib di spec) | — | 200: SuggestionListResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Gallery Suggestions |
| POST | `/api/v2/galleries/{gallery_id}/suggestions` | gallery_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuggestionResponse; 400: ErrorResponse; 403: CaptchaErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Create Suggestion |
| POST | `/api/v2/galleries/{gallery_id}/suggestions/{suggestion_id}/vote` | gallery_id (path*), suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuggestionResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Vote On Suggestion |
| DELETE | `/api/v2/galleries/{gallery_id}/suggestions/{suggestion_id}` | gallery_id (path*), suggestion_id (path*) | User Token (wajib di spec) | — | 200; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Withdraw Suggestion |
| POST | `/api/v2/galleries/{gallery_id}/download` | gallery_id (path*), format (query) | API Key/User Token (wajib di spec) | — | 200: DownloadResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Get a download URL for a gallery |
| GET | `/api/v2/galleries/{gallery_id}/comments` | gallery_id (path*), page (query), per_page (query) | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: PaginatedResponse_CommentResponse_; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Gallery Comments |
| POST | `/api/v2/galleries/{gallery_id}/comments` | gallery_id (path*), JSON body | User Token (wajib di spec) | — | 200: CommentResponse; 400: ErrorResponse; 401: ErrorResponse; 403: CaptchaErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Create Comment |
| GET | `/api/v2/galleries/{gallery_id}/comments/count` | gallery_id (path*) | — (tidak dideklarasikan) | ✓ 200 | 200; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Gallery Comment Count |

## tags (4 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/tags/ids` | ids (query*) | — (tidak dideklarasikan) | ✓ 200 | 200; 422: HTTPValidationError; 429: ErrorResponse | Get Tags By Ids |
| POST | `/api/v2/tags/search` | JSON body | — (tidak dideklarasikan) | ✓ 200 | 200; 400: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Search Tags |
| GET | `/api/v2/tags/{tag_type}` | tag_type (path*), sort (query), page (query), per_page (query) | — (tidak dideklarasikan) | ✓ 200 (7 tipe) | 200: TagPaginatedResponse; 400: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Tags By Type |
| GET | `/api/v2/tags/{tag_type}/{slug}` | tag_type (path*), slug (path*) | — (tidak dideklarasikan) | ✓ 200 | 200: TagResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Tag By Slug |

## taxonomy (18 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/taxonomy/link-services` | — | — (tidak dideklarasikan) | ✓ 200 | 200: TaxonomyLinkServices; 429: ErrorResponse; 503: ErrorResponse | Taxonomy Link Services |
| GET | `/api/v2/taxonomy` | tier (query), page (query), per_page (query), q (query), target_tag_id (query), sort_by (query), sort (query), action (query), discussion (query), edited (query), review (query), held (query), tag_type (query), examples (query) | API Key/User Token (wajib di spec) | — | 200: TaxonomySuggestionListResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Taxonomy Suggestions |
| POST | `/api/v2/taxonomy` | JSON body | User Token (wajib di spec) | — | 200: TaxonomySuggestionResponse; 400: ErrorResponse; 403: CaptchaErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Create Taxonomy Suggestion |
| GET | `/api/v2/taxonomy/stats` | — | API Key/User Token (wajib di spec) | ✓ 200 (diam-diam terbuka) | 200: TaxonomySuggestionStats; 429: ErrorResponse; 503: ErrorResponse | Get Taxonomy Suggestion Stats |
| GET | `/api/v2/taxonomy/resolved` | status (query), q (query), discussion (query), edited (query), review (query), tag_type (query), examples (query), action (query), sort_by (query), sort (query), page (query), per_page (query) | API Key/User Token (wajib di spec) | — | 200: TaxonomySuggestionListResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Resolved Taxonomy Suggestions |
| GET | `/api/v2/taxonomy/{suggestion_id}` | suggestion_id (path*) | API Key/User Token (wajib di spec) | — | 200: TaxonomySuggestionResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Get Taxonomy Suggestion |
| DELETE | `/api/v2/taxonomy/{suggestion_id}` | suggestion_id (path*) | User Token (wajib di spec) | — | 200; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Remove Taxonomy Suggestion |
| PATCH | `/api/v2/taxonomy/{suggestion_id}` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200: TaxonomySuggestionResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Edit Taxonomy Suggestion |
| GET | `/api/v2/taxonomy/{suggestion_id}/comments` | suggestion_id (path*), page (query), per_page (query) | API Key/User Token (wajib di spec) | — | 200: TaxonomyCommentListResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Taxonomy Comments |
| POST | `/api/v2/taxonomy/{suggestion_id}/comments` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200: TaxonomyCommentResponse; 400: ErrorResponse; 403: CaptchaErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Create Taxonomy Comment |
| DELETE | `/api/v2/taxonomy/{suggestion_id}/comments/{comment_id}` | suggestion_id (path*), comment_id (path*) | User Token (wajib di spec) | — | 200; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Delete Taxonomy Comment |
| GET | `/api/v2/taxonomy/{suggestion_id}/examples` | suggestion_id (path*), page (query), per_page (query) | API Key/User Token (wajib di spec) | — | 200: TaxonomyExampleListResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Taxonomy Examples |
| POST | `/api/v2/taxonomy/{suggestion_id}/examples` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200: TaxonomyExample; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Add Taxonomy Example |
| DELETE | `/api/v2/taxonomy/{suggestion_id}/examples/{gallery_id}` | suggestion_id (path*), gallery_id (path*) | User Token (wajib di spec) | — | 200; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Remove Taxonomy Example |
| POST | `/api/v2/taxonomy/{suggestion_id}/comments/{comment_id}/flag` | suggestion_id (path*), comment_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 401: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Flag Taxonomy Comment |
| POST | `/api/v2/taxonomy/{suggestion_id}/vote` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200: TaxonomySuggestionResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Vote On Taxonomy Suggestion |
| GET | `/api/v2/taxonomy/{suggestion_id}/edits` | suggestion_id (path*) | — (tidak dideklarasikan) | — | 200: TaxonomySuggestionEditListResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Taxonomy Edits |
| POST | `/api/v2/taxonomy/comments/flags/{flag_id}/review` | flag_id (path*), JSON body | User Token (wajib di spec) | — | 200: ReviewFlagResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Review Taxonomy Comment Flag |

## gts (2 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/gts/backlog` | page (query), per_page (query), tag_id (query), action (query), sort_by (query), sort (query) | API Key/User Token (wajib di spec) | — | 200: BacklogListResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List Gts Backlog |
| GET | `/api/v2/gts/new-tags` | limit (query) | — (tidak dideklarasikan) | ✓ 200 | 200: NewTagIndexResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | List New Tag Index |

## cdn (1 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/cdn` | — | — (tidak dideklarasikan) | ✓ 200 | 200: CdnConfigResponse | Get Cdn Config |

## config (1 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/config` | — | — (tidak dideklarasikan) | ✓ 200 | 200: ConfigResponse | Get Config |

## captcha (1 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/captcha` | — | — (tidak dideklarasikan) | ✓ 200 | 200: CaptchaInfoResponse | Get Captcha Info |

## pow (1 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/pow` | action (query) | — (tidak dideklarasikan) | ✓ 200 | 200: PoWChallengeResponse; 422: HTTPValidationError | Get Pow Challenge |

## zones (5 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/zones` | user-agent (header), cf-ipcountry (header) | — (tidak dideklarasikan) | ✓ 200 | 200: ZonesResponse; 422: HTTPValidationError | Get Zones |
| GET | `/api/v2/zones/creatives/{creative_id}/{version}` | creative_id (path*), version (path*) | — (tidak dideklarasikan) | — | 200: HtmlCreativeContent; 404: ErrorResponse; 422: HTTPValidationError | Get Html Creative |
| GET | `/api/v2/zones/i` | user-agent (header), cf-ipcountry (header), tor_session (cookie) | — (tidak dideklarasikan) | — | 200: PopunderInventoryResponse; 422: HTTPValidationError | Get Popunder Inventory |
| POST | `/api/v2/zones/h` | user-agent (header), tor_session (cookie), JSON body | — (tidak dideklarasikan) | — | 200: RecordPopunderResponse; 422: HTTPValidationError | Record Popunder Hit |
| GET | `/api/v2/zones/pu` | name (query*), out (query), user-agent (header), tor_session (cookie) | — (tidak dideklarasikan) | — | 200; 302; 422: HTTPValidationError | Popunder Redirect |

## user (7 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/user` | — | API Key/User Token (wajib di spec) | 401 | 200: UserMeResponse; 401: ErrorResponse; 429: ErrorResponse | Get Me |
| PUT | `/api/v2/user` | JSON body | User Token (wajib di spec) | — | 200: UpdateProfileResponse; 400: ErrorResponse; 401: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Update Profile |
| DELETE | `/api/v2/user` | JSON body | User Token (wajib di spec) | — | 200: DeleteProfileResponse; 400: ErrorResponse; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Delete Account |
| POST | `/api/v2/user/avatar` | JSON body | User Token (wajib di spec) | — | 200; 400: ErrorResponse; 401: ErrorResponse; 413: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 502: ErrorResponse; 503: ErrorResponse | Upload Avatar |
| GET | `/api/v2/user/keys` | — | User Token (wajib di spec) | — | 200; 401: ErrorResponse; 429: ErrorResponse | List Api Keys |
| POST | `/api/v2/user/keys` | JSON body | User Token (wajib di spec) | — | 200: ApiKeyCreateResponse; 400: ErrorResponse; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Create Api Key |
| DELETE | `/api/v2/user/keys/{key_id}` | key_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 401: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Revoke Api Key |

## users (3 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/users/{user_id}/{slug}` | user_id (path*), slug (path*) | API Key/User Token (wajib di spec) | — | 200: UserProfileResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get User Profile |
| POST | `/api/v2/users/{user_id}/flag` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 400: ErrorResponse; 401: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Flag User |
| POST | `/api/v2/users/flags/{flag_id}/review` | flag_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Review User Flag |

## favorites (2 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/favorites` | q (query), page (query) | API Key/User Token (wajib di spec) | 401 | 200: PaginatedResponse_GalleryListItem_; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Favorites |
| GET | `/api/v2/favorites/random` | — | API Key/User Token (wajib di spec) | — | 200; 401: ErrorResponse; 404: ErrorResponse; 429: ErrorResponse | Get Random Favorite |

## blacklist (3 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/blacklist` | — | API Key/User Token (wajib di spec) | — | 200: BlacklistListResponse; 401: ErrorResponse; 429: ErrorResponse | Get Blacklist |
| POST | `/api/v2/blacklist` | JSON body | API Key/User Token (wajib di spec) | — | 200: BlacklistResponse; 400: ErrorResponse; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Update Blacklist |
| GET | `/api/v2/blacklist/ids` | — | API Key/User Token (wajib di spec) | — | 200; 401: ErrorResponse; 429: ErrorResponse | Get Blacklist Ids |

## comments (3 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| DELETE | `/api/v2/comments/{comment_id}` | comment_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 401: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Delete Comment |
| POST | `/api/v2/comments/{comment_id}/flag` | comment_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 401: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Flag Comment |
| POST | `/api/v2/comments/flags/{flag_id}/review` | flag_id (path*), JSON body | User Token (wajib di spec) | — | 200: ReviewFlagResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Review Comment Flag |

## auth (9 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| POST | `/api/v2/auth/login` | JSON body | — (tidak dideklarasikan) | — | 200: TokenResponse; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Login |
| POST | `/api/v2/auth/register` | JSON body | — (tidak dideklarasikan) | — | 200: TokenResponse; 400: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Register |
| POST | `/api/v2/auth/refresh` | JSON body | — (tidak dideklarasikan) | — | 200: RefreshResponse; 401: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Refresh |
| POST | `/api/v2/auth/logout` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 422: HTTPValidationError; 429: ErrorResponse | Logout |
| POST | `/api/v2/auth/logout/all` | — | User Token (wajib di spec) | — | 200: SuccessResponse; 429: ErrorResponse | Logout All |
| GET | `/api/v2/auth/sessions` | x-refresh-token (header) | User Token (wajib di spec) | — | 200; 422: HTTPValidationError; 429: ErrorResponse | Get Sessions |
| DELETE | `/api/v2/auth/sessions/{session_id}` | session_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 422: HTTPValidationError; 429: ErrorResponse | Revoke Session |
| POST | `/api/v2/auth/reset` | JSON body | — (tidak dideklarasikan) | — | 200: SuccessResponse; 400: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Request Password Reset |
| POST | `/api/v2/auth/reset/confirm` | JSON body | — (tidak dideklarasikan) | — | 200: SuccessResponse; 400: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Confirm Password Reset |

## moderation (63 operasi)

| Method | Path | Parameter | Auth (spec) | Anonim | Response | Ringkasan |
|---|---|---|---|---|---|---|
| GET | `/api/v2/moderation/gts` | status (query), q (query), sort (query), tag_type (query), page (query), per_page (query) | User Token (wajib di spec) | — | 200: SuggestionListResponse; 422: HTTPValidationError; 429: ErrorResponse | List Pending Suggestions |
| POST | `/api/v2/moderation/gts/{suggestion_id}/accept` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Accept Suggestion |
| POST | `/api/v2/moderation/gts/{suggestion_id}/reject` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Reject Suggestion |
| POST | `/api/v2/moderation/gts/{suggestion_id}/revert` | suggestion_id (path*) | User Token (wajib di spec) | — | 200; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Revert Suggestion |
| POST | `/api/v2/moderation/tags` | JSON body | User Token (wajib di spec) | — | 200: CreatedTagResponse; 400: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError | Moderation Create Tag |
| DELETE | `/api/v2/moderation/tags/{tag_id}/links/{link_id}` | tag_id (path*), link_id (path*) | User Token (wajib di spec) | — | 200; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Remove Tag Link |
| POST | `/api/v2/moderation/taxonomy/{suggestion_id}/accept` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200; 400: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Accept Taxonomy Suggestion |
| DELETE | `/api/v2/moderation/taxonomy/{suggestion_id}` | suggestion_id (path*) | User Token (wajib di spec) | — | 200; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse; 503: ErrorResponse | Delete Taxonomy Suggestion |
| POST | `/api/v2/moderation/taxonomy/{suggestion_id}/reject` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Reject Taxonomy Suggestion |
| POST | `/api/v2/moderation/taxonomy/{suggestion_id}/review` | suggestion_id (path*), JSON body | User Token (wajib di spec) | — | 200: TaxonomySuggestionResponse; 400: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Review Taxonomy Suggestion |
| DELETE | `/api/v2/moderation/taxonomy/{suggestion_id}/review` | suggestion_id (path*) | User Token (wajib di spec) | — | 200: TaxonomySuggestionResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Unreview Taxonomy Suggestion |
| GET | `/api/v2/moderation/ip/{ip}` | ip (path*) | User Token (wajib di spec) | — | 200: IpLookupResponse; 400: ErrorResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Lookup Ip |
| GET | `/api/v2/moderation/users` | q (query*) | User Token (wajib di spec) | — | 200: ModerationUserSearchResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Search Users |
| GET | `/api/v2/moderation/users/{user_id}` | user_id (path*) | User Token (wajib di spec) | — | 200: ModerationUserInfo; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError | Get User Mod Info |
| DELETE | `/api/v2/moderation/users/{user_id}` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Delete User |
| GET | `/api/v2/moderation/roles` | — | User Token (wajib di spec) | — | 200: RolesCatalogResponse; 403: ErrorResponse | Get Roles Catalog |
| PUT | `/api/v2/moderation/users/{user_id}/roles` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200: UserRolesResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Set User Roles |
| PUT | `/api/v2/moderation/users/{user_id}/shadowban` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200: ShadowbanResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Shadowban User |
| DELETE | `/api/v2/moderation/users/{user_id}/shadowban` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200: ShadowbanResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Unshadowban User |
| GET | `/api/v2/moderation/users/{user_id}/events` | user_id (path*) | User Token (wajib di spec) | — | 200; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | List User Moderation Events |
| GET | `/api/v2/moderation/events` | page (query), per_page (query), source (query), category (query), action (query) | User Token (wajib di spec) | — | 200: ModerationEventListResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | List Moderation Events |
| DELETE | `/api/v2/moderation/users/{user_id}/about` | user_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Admin Clear About |
| DELETE | `/api/v2/moderation/users/{user_id}/avatar` | user_id (path*) | User Token (wajib di spec) | — | 200: AdminAvatarResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Admin Reset Avatar |
| PUT | `/api/v2/moderation/users/{user_id}/username` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200: AdminUsernameResponse; 403: ErrorResponse; 404: ErrorResponse; 409: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Admin Set Username |
| PUT | `/api/v2/moderation/users/{user_id}/password` | user_id (path*), JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Admin Set Password |
| POST | `/api/v2/moderation/users/{user_id}/password-reset` | user_id (path*) | User Token (wajib di spec) | — | 200: AdminEmailResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Admin Send Password Reset |
| GET | `/api/v2/moderation/galleries/hidden` | page (query), per_page (query) | User Token (wajib di spec) | — | 200: PaginatedResponse_GalleryListItem_; 422: HTTPValidationError | List Hidden Galleries |
| GET | `/api/v2/moderation/galleries/{gallery_id}` | gallery_id (path*) | User Token (wajib di spec) | — | 200: ModerationGalleryInfo; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError | Get Gallery Mod Info |
| PUT | `/api/v2/moderation/galleries/{gallery_id}/hidden` | gallery_id (path*) | User Token (wajib di spec) | — | 200: HiddenGalleryResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Hide Gallery |
| DELETE | `/api/v2/moderation/galleries/{gallery_id}/hidden` | gallery_id (path*) | User Token (wajib di spec) | — | 200: HiddenGalleryResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Unhide Gallery |
| GET | `/api/v2/moderation/flags` | page (query), per_page (query), q (query), status (query), sort (query), group_by_target (query), type (query), category (query), hide_shadowbanned (query) | User Token (wajib di spec) | — | 200: ModerationFlagsListResponse; 403: ErrorResponse; 422: HTTPValidationError | Get Pending Flags |
| GET | `/api/v2/moderation/edits` | limit (query) | User Token (wajib di spec) | — | 200: EditListResponse; 403: ErrorResponse; 422: HTTPValidationError | Get Pending Edits |
| GET | `/api/v2/moderation/edits/{edit_id}` | edit_id (path*) | User Token (wajib di spec) | — | 200: EditResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError | Get Edit |
| POST | `/api/v2/moderation/edits/{edit_id}/vote` | edit_id (path*), JSON body | User Token (wajib di spec) | — | 200: VoteResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Vote On Edit |
| POST | `/api/v2/moderation/edits/{edit_id}/apply` | edit_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Apply Edit |
| POST | `/api/v2/moderation/edits/{edit_id}/reject` | edit_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Reject Edit |
| GET | `/api/v2/moderation/comments/recent` | page (query), per_page (query), q (query) | User Token (wajib di spec) | — | 200: ModerationCommentsListResponse; 403: ErrorResponse; 422: HTTPValidationError | Get Recent Comments |
| GET | `/api/v2/moderation/comments/spam` | page (query), per_page (query), q (query) | User Token (wajib di spec) | — | 200: ModerationCommentsListResponse; 403: ErrorResponse; 422: HTTPValidationError | Get Spam Comments |
| PUT | `/api/v2/moderation/comments/{comment_id}/hide` | comment_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Hide Comment |
| DELETE | `/api/v2/moderation/comments/{comment_id}/hide` | comment_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Unhide Comment |
| PUT | `/api/v2/moderation/taxonomy/comments/{comment_id}/hide` | comment_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Hide Taxonomy Comment |
| DELETE | `/api/v2/moderation/taxonomy/comments/{comment_id}/hide` | comment_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Unhide Taxonomy Comment |
| POST | `/api/v2/moderation/bulk/hide` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Bulk Hide |
| POST | `/api/v2/moderation/bulk/unhide` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Bulk Unhide |
| POST | `/api/v2/moderation/bulk/taxonomy/hide` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Bulk Hide Taxonomy |
| POST | `/api/v2/moderation/bulk/taxonomy/unhide` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Bulk Unhide Taxonomy |
| POST | `/api/v2/moderation/bulk/shadowban` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Bulk Shadowban |
| POST | `/api/v2/moderation/bulk/unshadowban` | JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Bulk Unshadowban |
| GET | `/api/v2/moderation/api-keys` | page (query), per_page (query), sort (query), has_purpose (query), q (query), key_id (query) | User Token (wajib di spec) | — | 200: ModerationApiKeysListResponse; 403: ErrorResponse; 422: HTTPValidationError | List All Api Keys |
| DELETE | `/api/v2/moderation/api-keys/{key_id}` | key_id (path*) | User Token (wajib di spec) | — | 200: SuccessResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError | Revoke Api Key Admin |
| GET | `/api/v2/moderation/spam/config` | — | User Token (wajib di spec) | — | 200; 403: ErrorResponse | Get Spam Config |
| PUT | `/api/v2/moderation/spam/config/{name}` | name (path*), JSON body | User Token (wajib di spec) | — | 200: SuccessResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Update Spam Config |
| GET | `/api/v2/moderation/ads` | — | User Token (wajib di spec) | — | 200: AdsOverviewResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 429: ErrorResponse | Get Ads Overview |
| GET | `/api/v2/moderation/ads/audit` | target (query), limit (query) | User Token (wajib di spec) | — | 200: AdAuditResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Get Ads Audit |
| POST | `/api/v2/moderation/ads/providers` | JSON body | User Token (wajib di spec) | — | 200: AdProvider; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Create Ad Provider |
| PATCH | `/api/v2/moderation/ads/providers/{provider_id}` | provider_id (path*), JSON body | User Token (wajib di spec) | — | 200: AdProvider; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Update Ad Provider |
| POST | `/api/v2/moderation/ads/creatives` | JSON body | User Token (wajib di spec) | — | 200: AdCreative; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Create Ad Creative |
| PATCH | `/api/v2/moderation/ads/creatives/{creative_id}` | creative_id (path*), JSON body | User Token (wajib di spec) | — | 200: AdCreative; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Update Ad Creative |
| POST | `/api/v2/moderation/ads/creatives/parse` | JSON body | User Token (wajib di spec) | — | 200: AdSnippetParseResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Parse Ad Snippet |
| POST | `/api/v2/moderation/ads/campaigns` | JSON body | User Token (wajib di spec) | — | 200: AdCampaign; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Create Ad Campaign |
| PATCH | `/api/v2/moderation/ads/campaigns/{campaign_id}` | campaign_id (path*), JSON body | User Token (wajib di spec) | — | 200: AdCampaign; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Update Ad Campaign |
| POST | `/api/v2/moderation/ads/campaigns/{campaign_id}/duplicate` | campaign_id (path*) | User Token (wajib di spec) | — | 200: AdCampaign; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Duplicate Ad Campaign |
| PUT | `/api/v2/moderation/ads/slots/{slot}/allocations` | slot (path*), JSON body | User Token (wajib di spec) | — | 200: AdSlotAllocationsResponse; 400: ErrorResponse; 403: ErrorResponse; 404: ErrorResponse; 422: HTTPValidationError; 429: ErrorResponse | Replace Ad Slot Allocations |


Catatan: parameter bertanda * wajib. Semua respons paginasi berbentuk `{result, num_pages, per_page, total}`. Error berbentuk `{error: ...}` (ErrorResponse) dan 429 dideklarasikan pada endpoint baca utama.

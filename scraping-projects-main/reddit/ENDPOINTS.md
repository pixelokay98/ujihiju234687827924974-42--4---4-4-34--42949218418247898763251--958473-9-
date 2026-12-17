# Reddit Data API (resmi) — Peta Endpoint MENYELURUH

Pemetaan lengkap seluruh dokumentasi klasik `reddit.com/dev/api`, disusun 2026-12-05
dari mirror teks lengkap halaman dokumentasi resmi (repo GitHub `nitaiaharoni1/reddit-mcp`,
file `reddit.api.md` — salinan halaman dev/api resmi) dan wiki OAuth2 Reddit.
Setiap baris metode di dokumen sumber tertangkap: **202 endpoint** terdokumentasi di bawah,
ditambah **7 alias `/api/filter/*`** yang dirujuk silang dari seksi multis
(total **209 rute**), plus endpoint token OAuth2 dari wiki (di luar dev/api).

Ringkasan per keluarga: Account 6, Announcements 4, Captcha 1, Collections 0, Emoji 5, Flair 17, Gold / gilding 0, Links & comments 25, Listings 8, Live threads 22, Misc 1, Moderation 15, New modmail 19, Modnote (moderator notes) 4, Multireddits (multis) 12, Private messages 5, Search 1, Subreddits 28, Users 12, Widgets 6, Wiki 11.

## Fakta dasar

- Base URL dengan token: `https://oauth.reddit.com` — **semua** endpoint di bawah
  memerlukan OAuth2 (`Authorization: Bearer <token>`) dengan scope yang tercantum,
  kecuali yang scope-nya `any` (tanpa scope khusus). Tidak ada endpoint baca publik tanpa token.
- Tanpa token: 10 request/menit per IP (dan dari IP datacenter: 403, lihat README.md).
- Dengan OAuth: **100 queries per menit per client id** (aturan Data API saat ini).
  Header `X-Ratelimit-Used/Remaining/Reset` menunjukkan sisa kuota.
- User-Agent wajib unik & deskriptif: `<platform>:<app ID>:<version> (by /u/<username>)`.
- Semua objek adalah "Thing" dengan fullname berpola prefiks: `t1_` komentar,
  `t2_` akun, `t3_` post/link, `t4_` pesan, `t5_` subreddit, `t6_` award.
- Listing tidak memakai nomor halaman: paging dengan `after`/`before` (fullname),
  `limit` default 25 maks 100, plus `count` dan `show`. Parameter bersama listing
  ini tidak diulang di setiap baris tabel.
- Parameter `uh`/modhash dan `api_type` adalah warisan API pra-OAuth dan tidak
  dicantumkan di kolom parameter.
- Beberapa endpoint didokumentasikan sebagai stub pengalihan (`where`): satu entri
  dokumentasi mencakup beberapa varian path; variannya dicantumkan di keterangan.
- Endpoint dengan akhiran path dinamis di dokumen sumber ditulis apa adanya,
  mis. `[/r/subreddit]` (prefiks opsional), `username`, `article`, `names`, `where`.

### Endpoint token OAuth2 (dari wiki OAuth2, di luar dev/api)

| Metode & endpoint | Scope | Keterangan |
|---|---|---|
| POST `https://www.reddit.com/api/v1/access_token` | — (Basic auth client_id:client_secret) | Menukar kredensial/grant menjadi access token (grant: password, authorization_code, client_credentials, refresh_token). |
| POST `https://www.reddit.com/api/v1/revoke_token` | — | Mencabut access/refresh token. |
| GET `/api/v1/scopes` | any | Mendeskripsikan semua scope OAuth yang tersedia (juga tercantum di seksi Misc). |
| GET `https://www.reddit.com/api/v1/authorize` | — (halaman persetujuan user) | Halaman login+persetujuan OAuth2 (varian mobile: `/api/v1/authorize.compact`). Parameter: `client_id`, `response_type=code`, `state`, `redirect_uri`, `duration` (temporary/permanent), `scope`. Inilah pintu masuk alur login authorization-code. |
| POST `/api/login/{username}` | — (warisan pra-OAuth, auth cookie) | Login klasik username+password (`user`, `passwd`, `api_type=json`); mengembalikan modhash + cookie sesi `reddit_session`. Jalur lama sebelum OAuth2; hanya relevan untuk app tipe script lama. |

Mendapatkan token: buat app di reddit.com/prefs/apps (tipe `script` untuk password grant,
`web app`/`installed app` untuk authorization code). Catatan 2026: pendaftaran app baru kini
melewati peninjauan manual (Responsible Builder Policy) — tidak lagi instan seperti dulu.

## Account (6)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `/api/v1/me` | identity | — | Identitas akun pemilik token. |
| GET | `/api/v1/me/karma` | mysubreddits | — | Rincian karma akun per subreddit. |
| GET | `/api/v1/me/prefs` | identity | `fields` | Pengaturan preferensi akun yang sedang login. |
| PATCH | `/api/v1/me/prefs` | account | — | Memperbarui preferensi akun sendiri; body JSON dengan field yang sama seperti daftar pada GET /api/v1/me/prefs. |
| GET | `/api/v1/me/trophies` | identity | — | Daftar trofi akun sendiri. |
| GET | `/prefs/where` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Stub pengalihan; varian terdokumentasi: /prefs/friends, /prefs/blocked, /prefs/messaging, /prefs/trusted, /api/v1/me/friends, /api/v1/me/blocked. |

## Announcements (4)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `/api/announcements/v1` | announcements | `after`, `before`, `limit` | Stub pengalihan; varian terdokumentasi: /api/announcements/v1/unread. |
| POST | `/api/announcements/v1/hide` | announcements | `ids` | Menandai daftar pengumuman (fullname ann_) sebagai tersembunyi. |
| POST | `/api/announcements/v1/read` | announcements | `ids` | Menandai daftar pengumuman (fullname ann_) sebagai terbaca. |
| POST | `/api/announcements/v1/read_all` | announcements | — | Menandai semua pengumuman yang belum terbaca sebagai terbaca. |

## Captcha (1)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `/api/needs_captcha` | any | — | Cek apakah ReCAPTCHA diperlukan untuk metode API. |

## Collections (0)

Dokumentasi resmi versi berjalan **tidak lagi memiliki seksi Collections**: endpoint
koleksi (`/api/collections/*`) sudah dicabut dari dev/api. Sisa jejaknya hanya parameter
`collection_id` (beta) pada POST `/api/submit` di seksi Links & comments.

## Emoji (5)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `/api/v1/subreddit/emoji.json` | structuredstyles | `mod_flair_only`, `name`, `post_flair_allowed`, `s3_key`, `user_flair_allowed` | Menambah emoji subreddit (diproses lewat antrean upload emoji). |
| DELETE | `/api/v1/subreddit/emoji/emoji_name` | structuredstyles | — | Menghapus sebuah emoji subreddit. |
| POST | `/api/v1/subreddit/emoji_asset_upload_s3.json` | structuredstyles | `filepath`, `mimetype` | Meminta lease upload ke bucket S3 sementara untuk aset emoji. |
| POST | `/api/v1/subreddit/emoji_custom_size` | structuredstyles | `height`, `width` | Mengatur ukuran emoji kustom; mengosongkan lebar/tinggi menonaktifkannya. |
| GET | `/api/v1/subreddit/emojis/all` | read | — | Semua emoji sebuah subreddit, termasuk snoomoji bawaan Reddit. |

## Flair (17)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `[/r/subreddit]/api/clearflairtemplates` | modflair | `flair_type` | Menghapus semua template flair (link atau user) di subreddit. |
| POST | `[/r/subreddit]/api/deleteflair` | modflair | `name` | Menghapus flair seorang user di subreddit. |
| POST | `[/r/subreddit]/api/deleteflairtemplate` | modflair | `flair_template_id` | Menghapus satu template flair berdasarkan ID-nya. |
| POST | `[/r/subreddit]/api/flair` | modflair | `css_class`, `link`, `name`, `text` | Memberi atau mengubah flair user/link di subreddit (satu entitas per panggilan). |
| PATCH | `[/r/subreddit]/api/flair_template_order` | modflair | `flair_type`, `subreddit` | Memperbarui urutan template flair di subreddit. |
| POST | `[/r/subreddit]/api/flairconfig` | modflair | `flair_enabled`, `flair_position`, `flair_self_assign_enabled`, `link_flair_position`, `link_flair_self_assign_enabled` | Mengatur konfigurasi flair subreddit (aktif/nonaktif, posisi, self-assign). |
| POST | `[/r/subreddit]/api/flaircsv` | modflair | `flair_csv` | Mengubah flair banyak user sekaligus dalam satu panggilan (format CSV). |
| GET | `[/r/subreddit]/api/flairlist` | modflair | `after`, `before`, `count`, `limit`, `name`, `show`, `sr_detail` | Listing user di subreddit beserta flair yang terpasang pada mereka. |
| POST | `[/r/subreddit]/api/flairselector` | flair | `is_newlink`, `link`, `name` | Informasi opsi flair seorang user (flair selector). |
| POST | `[/r/subreddit]/api/flairtemplate` | modflair | `css_class`, `flair_template_id`, `flair_type`, `text`, `text_editable` | Membuat atau memperbarui template flair (API v1). |
| POST | `[/r/subreddit]/api/flairtemplate_v2` | modflair | `allowable_content`, `background_color`, `css_class`, `flair_template_id`, `flair_type`, `max_emojis`, `mod_only`, `override_css`, `text`, `text_color` (+1 lagi) | Membuat atau memperbarui template flair (API v2). |
| GET | `[/r/subreddit]/api/link_flair` | flair | — | Daftar link flair yang tersedia di subreddit. |
| GET | `[/r/subreddit]/api/link_flair_v2` | flair | — | Daftar link flair yang tersedia di subreddit (v2). |
| POST | `[/r/subreddit]/api/selectflair` | flair | `background_color`, `css_class`, `flair_template_id`, `link`, `name`, `return_rtson`, `text`, `text_color` | Memilih flair untuk user/link sendiri dari template yang tersedia. |
| POST | `[/r/subreddit]/api/setflairenabled` | flair | `flair_enabled` | Mengaktifkan atau menonaktifkan fitur flair di subreddit. |
| GET | `[/r/subreddit]/api/user_flair` | flair | — | Daftar user flair yang tersedia di subreddit. |
| GET | `[/r/subreddit]/api/user_flair_v2` | flair | — | Daftar user flair yang tersedia di subreddit (v2). |

## Gold / gilding (0)

Dokumentasi resmi versi berjalan **tidak lagi memiliki seksi Gold**: endpoint gilding
(`/api/v1/gold/gild/*`, `/api/give_gold` era lama) sudah dicabut dari dev/api. Yang tersisa
berkaitan dengan emas/award: listing GET `/user/username/gilded` (seksi Users) dan
listing `/subreddits/gold` (seksi Subreddits).

## Links & comments (25)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `/api/comment` | any | `recaptcha_token`, `return_rtjson`, `richtext_json`, `text`, `thing_id`, `video_poster_url` | Mengirim komentar baru, atau balasan ke sebuah pesan (scope tergantung induk: submit/privatemessages). |
| POST | `/api/del` | edit | `id` | Menghapus link atau komentar milik sendiri. |
| POST | `/api/editusertext` | edit | `return_rtjson`, `richtext_json`, `text`, `thing_id`, `video_poster_url` | Mengedit teks isi komentar atau self-post. |
| POST | `/api/follow_post` | subscribe | `follow`, `fullname` | Mengikuti atau berhenti mengikuti sebuah post. |
| POST | `/api/hide` | report | `id` | Menyembunyikan link dari tampilan listing default user. |
| GET | `[/r/subreddit]/api/info` | read | `id`, `sr_name`, `url` | Listing Thing berdasarkan fullname, URL, atau nama subreddit. |
| POST | `/api/lock` | modposts | `id` | Mengunci link/komentar agar tidak menerima komentar baru. |
| POST | `/api/marknsfw` | modposts | `id` | Menandai link sebagai NSFW. |
| GET | `/api/morechildren` | read | `children`, `depth`, `id`, `limit_children`, `link_id`, `sort` | Memuat komentar tambahan yang terlipat dari pohon komentar (stub "more"). |
| POST | `/api/report` | report | `additional_info`, `custom_text`, `from_help_desk`, `from_modmail`, `modmail_conv_id`, `other_reason`, `reason`, `rule_reason`, `site_reason`, `sr_name` (+2 lagi) | Melaporkan link, komentar, atau pesan. |
| POST | `/api/save` | save | `category`, `id` | Menyimpan link/komentar ke daftar simpanan user. |
| GET | `/api/saved_categories` | save | — | Daftar kategori tempat Thing tersimpan (saved categories). |
| POST | `/api/sendreplies` | edit | `id`, `state` | Mengaktifkan/menonaktifkan notifikasi balasan inbox untuk link/komentar. |
| POST | `/api/set_contest_mode` | modposts | `id`, `state` | Mengatur contest mode pada komentar sebuah link. |
| POST | `/api/set_subreddit_sticky` | modposts | `id`, `num`, `state`, `to_profile` | Menjadikan atau melepas link sebagai sticky subreddit. |
| POST | `/api/set_suggested_sort` | modposts | `id`, `sort` | Mengatur suggested sort untuk sebuah link. |
| POST | `/api/spoiler` | modposts | `id` | Menandai sebuah post sebagai spoiler. |
| POST | `/api/store_visits` | save | `links` | Menyimpan riwayat kunjungan (khusus pelanggan Reddit Premium). |
| POST | `/api/submit` | submit | `ad`, `app`, `collection_id`, `extension`, `flair_id`, `flair_text`, `g-recaptcha-response`, `kind`, `nsfw`, `post_set_default_post_id` (+11 lagi) | Mengirim link atau self-post ke subreddit. |
| POST | `/api/unhide` | report | `id` | Menampilkan kembali link yang disembunyikan. |
| POST | `/api/unlock` | modposts | `id` | Membuka kunci link/komentar. |
| POST | `/api/unmarknsfw` | modposts | `id` | Menghapus tanda NSFW dari link. |
| POST | `/api/unsave` | save | `id` | Membatalkan simpanan link/komentar. |
| POST | `/api/unspoiler` | modposts | `id` | Menghapus tanda spoiler dari sebuah post. |
| POST | `/api/vote` | vote | `dir`, `id`, `rank` | Memberi vote pada link/komentar (dir: 1 = upvote, -1 = downvote, 0 = batal). |

## Listings (8)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `/best` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Listing feed "best" personal (frontpage). |
| GET | `/by_id/names` | read | `names` | Listing link berdasarkan daftar fullname. |
| GET | `[/r/subreddit]/comments/article` | read (+RSS) | `article`, `comment`, `context`, `depth`, `limit`, `showedits`, `showmedia`, `showmore`, `showtitle`, `sort` (+4 lagi) | Pohon komentar untuk sebuah post (article). |
| GET | `/duplicates/article` | read (+RSS) | `after`, `article`, `before`, `count`, `crossposts_only`, `limit`, `show`, `sort`, `sr`, `sr_detail` | Daftar post lain yang mengirim URL yang sama (duplikat). |
| GET | `[/r/subreddit]/hot` | read (+RSS) | `g`, `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Listing post "hot" (frontpage atau subreddit). |
| GET | `[/r/subreddit]/new` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Listing post terbaru ("new"). |
| GET | `[/r/subreddit]/rising` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Listing post yang sedang naik ("rising"). |
| GET | `[/r/subreddit]/sort` | read (+RSS) | `t`, `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Stub pengalihan; varian terdokumentasi: [/r/subreddit]/top, [/r/subreddit]/controversial. |

## Live threads (22)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `/api/live/by_id/names` | read | `names` | Listing live thread berdasarkan daftar ID. |
| POST | `/api/live/create` | submit | `description`, `nsfw`, `resources`, `title` | Membuat live thread baru. |
| GET | `/api/live/happening_now` | read | `show_announcements` | Info live thread yang sedang difiturkan saat ini. |
| POST | `/api/live/thread/accept_contributor_invite` | livemanage | — | Menerima undangan menjadi kontributor live thread. |
| POST | `/api/live/thread/close_thread` | livemanage | — | Menutup live thread secara permanen. |
| POST | `/api/live/thread/delete_update` | edit | `id` | Menghapus sebuah update dari live thread. |
| POST | `/api/live/thread/edit` | livemanage | `description`, `nsfw`, `resources`, `title` | Mengatur konfigurasi live thread (perlu izin settings thread). |
| POST | `/api/live/thread/hide_discussion` | livemanage | `link` | Menyembunyikan thread diskusi dari sidebar live thread. |
| POST | `/api/live/thread/invite_contributor` | livemanage | `name`, `permissions`, `type` | Mengundang user lain menjadi kontributor live thread. |
| POST | `/api/live/thread/leave_contributor` | livemanage | — | Mengundurkan diri sebagai kontributor live thread. |
| POST | `/api/live/thread/report` | report | `type` | Melaporkan live thread. |
| POST | `/api/live/thread/rm_contributor` | livemanage | `id` | Mencabut status kontributor user lain. |
| POST | `/api/live/thread/rm_contributor_invite` | livemanage | `id` | Mencabut undangan kontributor yang belum diterima. |
| POST | `/api/live/thread/set_contributor_permissions` | livemanage | `name`, `permissions`, `type` | Mengubah permission kontributor atau undangan kontributor. |
| POST | `/api/live/thread/strike_update` | edit | `id` | Men-strike (menandai salah dan mencoret) isi sebuah update. |
| POST | `/api/live/thread/unhide_discussion` | livemanage | `link` | Menampilkan kembali thread diskusi yang disembunyikan. |
| POST | `/api/live/thread/update` | submit | `body` | Memposting update ke live thread. |
| GET | `/live/thread` | read (+RSS) | `after`, `before`, `count`, `is_embed`, `limit`, `stylesr` | Daftar update yang diposting dalam live thread ini. |
| GET | `/live/thread/about` | read | — | Info dasar sebuah live thread. |
| GET | `/live/thread/contributors` | read | — | Daftar kontributor sebuah live thread. |
| GET | `/live/thread/discussions` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Daftar submission Reddit yang menautkan live thread ini. |
| GET | `/live/thread/updates/update_id` | read | — | Detail sebuah update spesifik dalam live thread. |

## Misc (1)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `/api/v1/scopes` | any | `scopes` | Deskripsi semua scope OAuth2 Reddit. |

## Moderation (15)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `[/r/subreddit]/about/log` | modlog (+RSS) | `after`, `before`, `count`, `limit`, `mod`, `show`, `sr_detail`, `type` | Daftar aksi moderasi terbaru di subreddit (modlog). |
| GET | `[/r/subreddit]/about/location` | read | `after`, `before`, `count`, `limit`, `location`, `only`, `show`, `sr_detail` | Listing post relevan untuk moderator; location = reports, spam, modqueue, unmoderated, edited. |
| POST | `[/r/subreddit]/api/accept_moderator_invite` | modself | — | Menerima undangan menjadi moderator subreddit. |
| POST | `/api/approve` | modposts | `id` | Menyetujui (approve) link/komentar yang terfilter atau terlapor. |
| POST | `/api/distinguish` | modposts | `how`, `id`, `sticky` | Memberi tanda distinguish pada penulis sebuah Thing. |
| POST | `/api/ignore_reports` | modposts | `id` | Mengabaikan laporan mendatang untuk sebuah Thing. |
| POST | `/api/leavecontributor` | modself | `id` | Mengundurkan diri sebagai approved user/kontributor subreddit. |
| POST | `/api/leavemoderator` | modself | `id` | Mengundurkan diri sebagai moderator subreddit. |
| POST | `/api/remove` | modposts | `id`, `spam` | Menghapus (remove) link, komentar, atau pesan modmail. |
| POST | `/api/show_comment` | modposts | `id` | Menandai komentar agar tidak terlipat oleh crowd control. |
| POST | `/api/snooze_reports` | modposts | `id`, `reason` | Men-snooze laporan dari user pelapor untuk sebuah Thing. |
| POST | `/api/unignore_reports` | modposts | `id` | Membatalkan ignore reports untuk sebuah Thing. |
| POST | `/api/unsnooze_reports` | modposts | `id`, `reason` | Membatalkan snooze laporan dari user tertentu. |
| POST | `/api/update_crowd_control_level` | modposts | `id`, `level` | Mengubah level crowd control sebuah post. |
| GET | `[/r/subreddit]/stylesheet` | modconfig | — | Pengalihan ke stylesheet subreddit bila ada. |

## New modmail (19)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `/api/mod/bulk_read` | modmail | `entity`, `state` | Menandai semua percakapan modmail pada state tertentu sebagai terbaca (massal). |
| GET | `/api/mod/conversations` | modmail | `after`, `entity`, `limit`, `sort`, `state` | Daftar percakapan modmail untuk user yang login. |
| POST | `/api/mod/conversations` | modmail | `body`, `isAuthorHidden`, `srName`, `subject`, `to` | Membuat percakapan modmail baru untuk sebuah subreddit. |
| GET | `/api/mod/conversations/:conversation_id` | modmail | `conversation_id`, `markRead` | Semua pesan, aksi mod, dan metadata sebuah percakapan modmail. |
| POST | `/api/mod/conversations/:conversation_id` | modmail | `body`, `conversation_id`, `isAuthorHidden`, `isInternal` | Membuat pesan baru dalam sebuah percakapan modmail. |
| POST | `/api/mod/conversations/:conversation_id/approve` | modmail | `conversation_id` | Menyetujui user non-mod yang terkait dengan percakapan. |
| POST | `/api/mod/conversations/:conversation_id/archive` | modmail | `conversation_id` | Mengarsipkan percakapan modmail. |
| POST | `/api/mod/conversations/:conversation_id/disapprove` | modmail | `conversation_id` | Membatalkan persetujuan user pada percakapan. |
| DELETE | `/api/mod/conversations/:conversation_id/highlight` | modmail | `conversation_id` | Menghapus highlight dari percakapan modmail. |
| POST | `/api/mod/conversations/:conversation_id/highlight` | modmail | `conversation_id` | Menandai percakapan modmail sebagai highlighted. |
| POST | `/api/mod/conversations/:conversation_id/mute` | modmail | `conversation_id`, `num_hours` | Mem-mute user non-mod pada percakapan. |
| POST | `/api/mod/conversations/:conversation_id/temp_ban` | modmail | `conversation_id`, `duration` | Mengubah ban user percakapan menjadi ban sementara. |
| POST | `/api/mod/conversations/:conversation_id/unarchive` | modmail | `conversation_id` | Membatalkan arsip percakapan modmail. |
| POST | `/api/mod/conversations/:conversation_id/unban` | modmail | `conversation_id` | Membatalkan ban user pada percakapan. |
| POST | `/api/mod/conversations/:conversation_id/unmute` | modmail | `conversation_id` | Membatalkan mute user pada percakapan. |
| POST | `/api/mod/conversations/read` | modmail | `conversationIds` | Menandai daftar percakapan sebagai terbaca. |
| GET | `/api/mod/conversations/subreddits` | modmail | — | Daftar subreddit yang dimoderasi user dengan izin mail. |
| POST | `/api/mod/conversations/unread` | modmail | `conversationIds` | Menandai daftar percakapan sebagai belum terbaca. |
| GET | `/api/mod/conversations/unread/count` | modmail | — | Jumlah percakapan belum terbaca per state percakapan. |

## Modnote (moderator notes) (4)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| DELETE | `/api/mod/notes` | modnote | `note_id`, `subreddit`, `user` | Menghapus catatan moderator (mod note) bertipe NOTE. |
| GET | `/api/mod/notes` | modnote | `before`, `filter`, `limit`, `subreddit`, `user` | Daftar catatan moderator untuk seorang user di subreddit. |
| POST | `/api/mod/notes` | modnote | `label`, `note`, `reddit_id`, `subreddit`, `user` | Membuat catatan moderator baru untuk seorang user. |
| GET | `/api/mod/notes/recent` | modnote | `subreddits`, `users` | Catatan moderator terbaru; kedua parameter berupa daftar koma sama panjang. |

## Multireddits (multis) (12)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `/api/multi/copy` | subscribe | `description_md`, `display_name`, `expand_srs`, `from`, `to` | Menyalin sebuah multireddit (409 bila target sudah ada). |
| GET | `/api/multi/mine` | read | `expand_srs` | Daftar multireddit milik user sendiri. |
| GET | `/api/multi/user/username` | read | `expand_srs`, `username` | Daftar multireddit publik milik user lain. |
| DELETE | `/api/multi/multipath` | subscribe | `multipath`, `expand_srs` | Menghapus sebuah multireddit (alias: /api/filter/filterpath). |
| GET | `/api/multi/multipath` | read | `expand_srs`, `multipath` | Data dan daftar subreddit sebuah multireddit berdasarkan nama. |
| POST | `/api/multi/multipath` | subscribe | `model`, `multipath`, `expand_srs` | Membuat multireddit baru (409 bila sudah ada; alias: /api/filter/filterpath). |
| PUT | `/api/multi/multipath` | subscribe | `expand_srs`, `model`, `multipath` | Membuat atau memperbarui multireddit (alias: /api/filter/filterpath). |
| GET | `/api/multi/multipath/description` | read | `multipath` | Deskripsi (markdown) sebuah multireddit. |
| PUT | `/api/multi/multipath/description` | read | `model`, `multipath` | Mengubah deskripsi markdown sebuah multireddit. |
| DELETE | `/api/multi/multipath/r/srname` | subscribe | `multipath`, `srname` | Menghapus subreddit dari multireddit (alias: /api/filter/filterpath/r/srname). |
| GET | `/api/multi/multipath/r/srname` | read | `multipath`, `srname` | Data sebuah subreddit di dalam multireddit (alias filter padanannya). |
| PUT | `/api/multi/multipath/r/srname` | subscribe | `model`, `multipath`, `srname` | Menambah subreddit ke multireddit (alias filter padanannya). |

Alias filter (dirujuk silang `→` dari entri multipath di atas; handler yang sama
di bawah prefiks `/api/filter`, dipakai untuk filter feed berlangganan):

| Metode | Endpoint | Scope | Keterangan |
|---|---|---|---|
| DELETE | `/api/filter/filterpath` | subscribe | Alias dari endpoint multipath padanannya. |
| GET | `/api/filter/filterpath` | read | Alias dari endpoint multipath padanannya. |
| POST | `/api/filter/filterpath` | subscribe | Alias dari endpoint multipath padanannya. |
| PUT | `/api/filter/filterpath` | subscribe | Alias dari endpoint multipath padanannya. |
| DELETE | `/api/filter/filterpath/r/srname` | subscribe | Alias dari endpoint multipath padanannya. |
| GET | `/api/filter/filterpath/r/srname` | read | Alias dari endpoint multipath padanannya. |
| PUT | `/api/filter/filterpath/r/srname` | subscribe | Alias dari endpoint multipath padanannya. |

## Private messages (5)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `/api/compose` | privatemessages | `from_sr`, `g-recaptcha-response`, `subject`, `text`, `to` | Menangani penyusunan pesan — membuat thread pesan pribadi baru. |
| POST | `/api/del_msg` | privatemessages | `id` | Menghapus pesan dari tampilan inbox penerima. |
| POST | `/api/read_all_messages` | privatemessages | `filter_types` | Mengantrekan penandaan semua pesan user sebagai terbaca. |
| POST | `/api/read_message` | privatemessages | `id` | Menandai pesan pribadi sebagai sudah dibaca. |
| GET | `/message/where` | privatemessages (+RSS) | `mark`, `max_replies`, `mid`, `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Stub pengalihan; varian terdokumentasi: /message/inbox, /message/unread, /message/sent. |

## Search (1)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `[/r/subreddit]/search` | read (+RSS) | `after`, `before`, `category`, `count`, `include_facets`, `limit`, `q`, `restrict_sr`, `show`, `sort` (+3 lagi) | Pencarian link; global atau dibatasi ke subreddit (restrict_sr). Listing. |

## Subreddits (28)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| GET | `[/r/subreddit]/about/where` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail`, `user` | Stub pengalihan; varian terdokumentasi: [/r/subreddit]/about/banned, [/r/subreddit]/about/muted, [/r/subreddit]/about/wikibanned, [/r/subreddit]/about/contributors,… |
| POST | `[/r/subreddit]/api/delete_sr_banner` | modconfig | — | Menghapus banner mobile kustom subreddit. |
| POST | `[/r/subreddit]/api/delete_sr_header` | modconfig | — | Menghapus gambar header kustom subreddit. |
| POST | `[/r/subreddit]/api/delete_sr_icon` | modconfig | — | Menghapus ikon mobile kustom subreddit. |
| POST | `[/r/subreddit]/api/delete_sr_img` | modconfig | `img_name` | Menghapus satu gambar dari set gambar kustom subreddit. |
| GET | `/api/recommend/sr/srnames` | read | `omit`, `over_18`, `srnames` | (DEPRECATED) Subreddit rekomendasi untuk subreddit tertentu. |
| GET | `/api/search_reddit_names` | read | `exact`, `include_over_18`, `include_unadvertisable`, `query`, `search_query_id`, `typeahead_active` | Daftar nama subreddit yang diawali string kueri. |
| POST | `/api/search_reddit_names` | read | `exact`, `include_over_18`, `include_unadvertisable`, `query`, `search_query_id`, `typeahead_active` | Sama seperti GET-nya, via POST: nama subreddit berdasarkan awalan. |
| POST | `/api/search_subreddits` | read | `exact`, `include_over_18`, `include_unadvertisable`, `query`, `search_query_id`, `typeahead_active` | Daftar subreddit yang diawali string kueri. |
| POST | `/api/site_admin` | modconfig | `accept_followers`, `admin_override_spam_comments`, `admin_override_spam_links`, `admin_override_spam_selfposts`, `all_original_content`, `allow_chat_post_creation`, `allow_discovery`, `allow_galleries`, `allow_images`, `allow_polls` (+57 lagi) | Membuat atau mengonfigurasi subreddit (site admin). |
| GET | `[/r/subreddit]/api/submit_text` | submit | — | Teks pengiriman (submit text) sebuah subreddit. |
| GET | `/api/subreddit_autocomplete` | read | `include_over_18`, `include_profiles`, `query` | Daftar subreddit yang namanya diawali "query", beserta datanya. |
| GET | `/api/subreddit_autocomplete_v2` | read | `include_over_18`, `include_profiles`, `limit`, `query`, `search_query_id`, `typeahead_active` | Autocomplete nama subreddit dan profil untuk pencarian (v2). |
| POST | `[/r/subreddit]/api/subreddit_stylesheet` | modconfig | `op`, `reason`, `stylesheet_contents` | Memperbarui stylesheet subreddit. |
| POST | `/api/subscribe` | subscribe | `action`, `action_source`, `skip_initial_defaults`, `sr / sr_name` | Berlangganan atau berhenti berlangganan subreddit. |
| POST | `[/r/subreddit]/api/upload_sr_img` | modconfig | `file`, `formid`, `header`, `img_type`, `name`, `upload_type` | Mengunggah/mengganti gambar subreddit (header, ikon, banner). |
| GET | `/api/v1/subreddit/post_requirements` | submit | — | Persyaratan posting yang ditetapkan moderator subreddit. |
| GET | `/r/subreddit/about` | read | — | Informasi tentang sebuah subreddit (Thing t5). |
| GET | `/r/subreddit/about/edit` | modconfig | `created`, `location` | Pengaturan saat ini sebuah subreddit (khusus moderator). |
| GET | `/r/subreddit/about/rules` | read | — | Aturan (rules) subreddit saat ini. |
| GET | `/r/subreddit/about/traffic` | modconfig | — | Statistik trafik subreddit (hanya moderator subreddit tersebut). |
| GET | `[/r/subreddit]/sidebar` | read | — | Sidebar subreddit saat ini. |
| GET | `[/r/subreddit]/sticky` | read | `num` | Pengalihan ke salah satu post sticky subreddit (param num, default 1). |
| GET | `/subreddits/mine/where` | mysubreddits (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Subreddit yang terhubung dengan user (varian where: subscriber, contributor, moderator, streams). |
| GET | `/subreddits/search` | read (+RSS) | `after`, `before`, `count`, `limit`, `q`, `search_query_id`, `show`, `show_users`, `sort`, `sr_detail` (+1 lagi) | Mencari subreddit berdasarkan judul dan deskripsi. |
| GET | `/subreddits/where` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Semua subreddit; urutan dipilih param where (popular, new, gold, default). |
| GET | `/users/search` | read (+RSS) | `after`, `before`, `count`, `limit`, `q`, `search_query_id`, `show`, `sort`, `sr_detail`, `typeahead_active` | Mencari profil user berdasarkan judul dan deskripsi. |
| GET | `/users/where` | read (+RSS) | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Semua "user subreddits" (profil sebagai subreddit); urutan dipilih param where. |

## Users (12)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `/api/block_user` | account | `account_id`, `name` | Memblokir user (hanya aplikasi OAuth yang disetujui). |
| POST | `[/r/subreddit]/api/friend` | any | `ban_context`, `ban_message`, `ban_reason`, `container`, `duration`, `name`, `note`, `permissions`, `type` | Membuat relasi user↔user/subreddit (friend, moderator, contributor, banned, muted, wiki; scope tergantung type). |
| POST | `/api/report_user` | report | `details`, `reason` | Melaporkan user ke admin Reddit. |
| POST | `[/r/subreddit]/api/setpermissions` | modothers | `name`, `permissions`, `type` | Mengatur permission seorang user di subreddit (moderator, kontributor, wiki, banned). |
| POST | `[/r/subreddit]/api/unfriend` | any | `container`, `id`, `name`, `type` | Menghapus relasi user↔user/subreddit (unfriend, unban, dsb.). |
| GET | `/api/user_data_by_account_ids` | privatemessages | `ids` | Mengambil data ringkas akun dari daftar ID akun (t2_). |
| GET | `/api/username_available` | any | `user` | Cek apakah username tersedia untuk pendaftaran. |
| DELETE | `/api/v1/me/friends/username` | subscribe | `id` | Berhenti berteman dengan user (unfriend). |
| PUT | `/api/v1/me/friends/username` | subscribe | — | Membuat atau memperbarui relasi "friend" dengan user. |
| GET | `/api/v1/user/username/trophies` | read | `id` | Daftar trofi seorang user. |
| GET | `/user/username/about` | read | `username` | Informasi user, termasuk karma dan status gold. |
| GET | `/user/username/where` | history (+RSS) | `context`, `show`, `sort`, `t`, `type`, `username`, `after`, `before`, `count`, `limit` (+1 lagi) | Stub pengalihan; varian terdokumentasi: /user/username/overview, /user/username/submitted, /user/username/comments, /user/username/upvoted, /user/username/downvoted,… |

## Widgets (6)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `[/r/subreddit]/api/widget` | structuredstyles | `json` | Menambah widget ke subreddit; menerima payload JSON data widget. |
| DELETE | `[/r/subreddit]/api/widget/widget_id` | structuredstyles | `widget_id` | Menghapus widget dari subreddit (bila ada). |
| PUT | `[/r/subreddit]/api/widget/widget_id` | structuredstyles | `json`, `widget_id` | Memperbarui dan mengembalikan data sebuah widget. |
| POST | `[/r/subreddit]/api/widget_image_upload_s3` | structuredstyles | `filepath`, `mimetype` | Meminta lease upload ke bucket S3 untuk gambar widget. |
| PATCH | `[/r/subreddit]/api/widget_order/section` | structuredstyles | `json`, `section` | Memperbarui urutan widget pada sebuah section subreddit. |
| GET | `[/r/subreddit]/api/widgets` | structuredstyles | `progressive_images` | Semua widget sebuah subreddit. |

## Wiki (11)

| Metode | Endpoint | Scope | Parameter kunci | Keterangan |
|---|---|---|---|---|
| POST | `[/r/subreddit]/api/wiki/alloweditor/act` | modwiki | `act`, `page`, `username` | Mengizinkan/melarang user mengedit halaman wiki ini (act = add atau del). |
| POST | `[/r/subreddit]/api/wiki/edit` | wikiedit | `content`, `page`, `previous`, `reason` | Mengedit halaman wiki. |
| POST | `[/r/subreddit]/api/wiki/hide` | modwiki | `page`, `revision` | Mengalihkan visibilitas publik sebuah revisi halaman wiki. |
| POST | `[/r/subreddit]/api/wiki/revert` | modwiki | `page`, `revision` | Mengembalikan halaman wiki ke revisi tertentu. |
| GET | `[/r/subreddit]/wiki/discussions/page` | wikiread | `after`, `before`, `count`, `limit`, `page`, `show`, `sr_detail` | Daftar diskusi tentang halaman wiki ini (listing). |
| GET | `[/r/subreddit]/wiki/pages` | wikiread | — | Daftar halaman wiki dalam subreddit. |
| GET | `[/r/subreddit]/wiki/revisions` | wikiread | `after`, `before`, `count`, `limit`, `show`, `sr_detail` | Daftar halaman wiki yang baru diubah di subreddit. |
| GET | `[/r/subreddit]/wiki/revisions/page` | wikiread | `after`, `before`, `count`, `limit`, `page`, `show`, `sr_detail` | Daftar revisi sebuah halaman wiki (listing). |
| GET | `[/r/subreddit]/wiki/settings/page` | modwiki | `page` | Pengaturan permission saat ini untuk sebuah halaman wiki. |
| POST | `[/r/subreddit]/wiki/settings/page` | modwiki | `listed`, `page`, `permlevel` | Memperbarui permission dan visibilitas halaman wiki. |
| GET | `[/r/subreddit]/wiki/page` | wikiread | `page`, `v`, `v2` | Isi sebuah halaman wiki (param v/v2 untuk versi tertentu & diff). |

---

Total: **202 endpoint** dev/api + **7 alias filter** = **209 rute** terdokumentasi penuh,
plus 3 endpoint token/scope OAuth2 di atas. Seksi Collections dan Gold tidak lagi ada di
dokumentasi resmi berjalan (dijelaskan di seksinya masing-masing).

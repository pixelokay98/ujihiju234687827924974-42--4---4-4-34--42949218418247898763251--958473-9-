# BacaGratis — Peta Endpoint (hasil audit 2026-12-08)

Arsitektur: frontend SPA (React/Vite, dibangun dengan Lovable) di
`https://bacagratis.com`, backend **Supabase self-hosted** di
`https://api.bacagratis.com` (project ref `bejicowolnkzvrwspwki`, host
alternatif `bejicowolnkzvrwspwki.supabase.co`), aset statis/fallback di
`https://cdn.bacagratis.com`.

Kredensial klien yang dipakai frontend (dan semua panggilan di dokumen ini):

- Publishable (anon) key: `sb_publishable_ezK0-R8nHeF9n59-6Ap3uw_MI2qFBOv`
  — tertanam di bundle JS publik, memang untuk sisi klien.
- Header wajib: `apikey: <key>` dan `Authorization: Bearer <key>`.
- Sesi user: JWT Supabase Auth disimpan di localStorage browser dengan kunci
  `sb-bejicowolnkzvrwspwki-auth-token`.

Semua path di bawah digali dari bundle JS frontend (`assets/*.js`, 52 file)
lalu diuji langsung. Status yang dicatat adalah hasil uji nyata dari server
ini pada 2026-12-08, bukan tebakan.

---

## 1. REST PostgREST — `GET /rest/v1/<tabel>?select=*`

Auth: anon publishable key cukup, kecuali disebut lain. Paginasi standar
PostgREST: `limit`/`offset` (atau header `Range`), `Prefer: count=exact`
mengembalikan total di `Content-Range`.

### 1a. Terbaca penuh oleh anon (sudah ter-dump)

| Tabel | Total | Isi |
|---|---|---|
| `ebooks` | **1353** | Katalog ebook. Kolom: id, title, slug, author, description, category_id, cover_url, drive_file_id (`storage:<uuid>.pdf`), is_featured, is_visible, view_count, access_type, published_status, preview_enabled, preview_page_limit, preview_chapter_limit, allow_online_reading, allow_download, premium_start_at, premium_end_at, custom_paywall_message, show_premium_badge, show_in_premium_recommendations, allowed_plan_ids, published_at, created_at, updated_at. Semua 1353 baris yang terlihat anon: access_type=`free`, is_visible=true, published_status=`published`, allow_download & allow_online_reading=true. |
| `categories` | **27** | id, name, slug, created_at. Slug: finance, self-improvement, technology, psychology, business, religion, history, literature, education, manga, comic, science, novel, political-science, sociology, travel, horror, other, sports, romance, fantasy, mystery, young-adult, cooking, philosophy, economics, science-fiction. |
| `blog_posts` | **55** | id, title, slug, content (HTML penuh), excerpt, meta_description, category_id, is_published, lang, related_ebook_ids, created_at, updated_at. |
| `settings` | **15** | key/value. Termasuk `premium_enabled=true`, `premium_price=3500`, `premium_original_price=95000`, `premium_member_count=991`, `max_premium_devices=2`, `midtrans_client_key`, slot iklan. Urutkan dengan `order=key.asc` — tabel ini TIDAK punya `created_at` (order by created_at → error 42703). |
| `plans` | **3** | Paket premium: nama, slug, price, promo_price, duration_days, is_active, dll. Contoh: "Paket Bulanan" Rp12.000 (promo Rp6.500) / 30 hari. |
| `announcements` | **1** | Pengumuman situs (title, message, variant, is_active, starts_at, ends_at). |
| `ebook_ratings` | **6409** | Rating per ebook dari sesi anonim: id, ebook_id, rating (1–5), session_id, created_at. |

### 1b. Ada, tapi RLS mengembalikan 0 baris untuk anon (HTTP 200, `Content-Range: */0`)

Barisnya hanya terlihat oleh pemiliknya setelah login:

`premium_wishlists`, `premium_wishlist_albums` (rak/koleksi premium member),
`premium_orders` (pesanan Midtrans), `premium_devices` (sesi perangkat
premium), `ebook_requests` (request buku), `deleted_ebooks` (arsip ebook
terhapus), `page_views`, `page_view_logs`, `daily_visits`,
`visitor_sessions`, `subscription_logs`, `user_roles`.

### 1c. Ada, tapi anon ditolak di level grant (HTTP 401/403, code `42501` "permission denied for table")

Hanya bisa diakses lewat RPC di bawah atau dengan sesi login:

`ebook_comments`, `reader_profiles`, `reader_follows`,
`reader_monthly_stats`, `premium_referrals`.

### 1d. Terbukti TIDAK ada (HTTP 404, code `PGRST205` "Could not find the table")

`comments`, `profiles`, `user_profiles`, `community_profiles`, `follows`,
`reader_stats`. (Error PGRST205 untuk nama-nama ini justru membocorkan nama
tabel asli: `ebook_comments`, `reader_profiles`, `reader_follows`,
`reader_monthly_stats`, `user_roles`.)

### 1e. Spesifikasi OpenAPI

`GET /rest/v1/` dengan publishable key → **401**
`{"message":"Secret API key required","hint":"Only secret API keys can be used for this endpoint."}`
Skema tidak bisa diambil tanpa secret/service-role key.

---

## 2. RPC — `POST /rest/v1/rpc/<fungsi>` (body JSON)

### 2a. Publik (anon OK, sudah diuji)

| Fungsi | Parameter | Hasil |
|---|---|---|
| `search_ebooks_fuzzy` | `{"query": "..."}` | Pencarian fuzzy katalog; mengembalikan baris ebook lengkap. Dipakai halaman /search. |
| `get_ebooks_filtered_by_rating` | `{"min_rating": 4, "category_slug": null}` | Ebook dengan rating minimum, opsional per kategori. |
| `reader_monthly_leaderboard` | `{}` | Leaderboard pembaca bulan berjalan: rank, user_id, username, display_name, avatar_key, avatar_bg, reading_minutes, books_read, is_premium_verified. 20 baris saat diuji. |
| `community_get_me` | `{}` | Anon: HTTP 200 `{"profile": null, "unread_count": 0, "follower_count": 0, "favorite_ebooks": [], "following_count": 0, "pending_invites": [], "is_premium_verified": false}`. Dengan sesi: profil sendiri + favorit + notifikasi. |
| `community_notifications` | `{}` | Anon: `[]`. Dengan sesi: notifikasi user. |
| `community_ebook_comments` | `{"p_ebook_id": "<uuid>"}` | Semua komentar publik satu ebook. Satu-satunya jalan membaca komentar (tabelnya 42501). |
| `community_get_profile` | `{"p_username": "..."}` | Profil publik: user_id, username, display_name, avatar, follower_count, following_count, favorite_ebooks, is_premium_verified, is_following/follows_you/is_mutual. |
| `has_role` | `{"_user_id": "<uuid>", "_role": "admin"}` | Cek role. Tanpa `_user_id` → 404 PGRST202 (hint membocorkan tanda tangannya). Frontend memanggilnya setelah login untuk cek admin. |

### 2b. Khusus admin/finance — anon ditolak (HTTP 401, code `42501` "permission denied for function")

Diuji: `admin_list_subscriptions`, `finance_summary`.
Dari bundle, kelompok yang sama: `admin_adjust_subscription`,
`admin_grant_premium_atomic`, `admin_payment_stats`,
`admin_repair_premium_identity`, `admin_total_views`,
`finance_close_month`, `finance_monthly_report`, `finance_recalculate_fees`,
`finance_reconciliation`, `finance_timeseries`.

### 2c. Fungsi tulis/pelacak (ada di bundle; TIDAK dipanggil oleh audit ini)

`record_daily_visit`, `upsert_visitor_session`, `reader_sync_monthly_stats`
(sinkron statistik baca user login), `cleanup_stale_sessions`,
`apply_subscription`, `apply_pending_subscriptions`,
`community_mark_notifications_read`,
`premium_register_referral` (`{"p_code": "..."}` — dipanggil tepat setelah
login bila user mengisi kode referral).

---

## 3. Edge Functions — `/functions/v1/<nama>`

### 3a. Publik (anon OK, sudah diuji)

| Fungsi | Cara pakai | Hasil uji |
|---|---|---|
| `proxy-pdf` | `GET ?id=<ebook_id>` (+ `&download=1` untuk unduh), header apikey + Bearer publishable | **200 `application/pdf`** — PDF utuh ebook free (contoh teruji: 4.040.074 byte). Ini jalur baca online (dirender pdf.js di browser) DAN unduh. |
| `proxy-cover` | `GET ?id=<ebook_id>` | 200 `image/jpeg` (cover). Alias URL: `/api/ebook-cover/<id>.jpg`. |

### 3b. Dipanggil aplikasi (butuh konteks sesi/pembayaran)

| Fungsi | Body / peran |
|---|---|
| `check-midtrans-payment-status` | `{email, order_id?, fingerprint?, create_session, replace_oldest_device?}` → `{verified, is_premium, email, auth_session: {token_hash}, ...}`. **Inti login user** — lihat §5. |
| `create-midtrans-transaction` | Membuat transaksi pembayaran premium (Midtrans). |
| `cancel-midtrans-transaction` | Membatalkan transaksi. |
| `get-premium-buyers` | Daftar pembeli premium (konteks admin). |
| `moderate-ebook-comment` | `{action:"submit", ebook_id, visitor_id, display_name, content}` / `{action:"delete", comment_id, visitor_id}` — komentar pengunjung (bisa anonim, dimoderasi server). |

### 3c. Internal/admin (dirujuk bundle, tidak diuji — jalur kelola konten)

`upload-ebook`, `sync-google-drive`, `migrate-pdfs`, `fix-metadata`,
`fix-authors-vision`, `auto-categorize`, `generate-blog`, `cache-covers`,
`save-cover`, `clean-titles`, `integration-status`.

---

## 4. Storage & CDN

- Cover publik: `GET https://bejicowolnkzvrwspwki.supabase.co/storage/v1/object/public/covers/<ebook_id>.jpg`
  (pola sama lewat api.bacagratis.com). Bucket `covers` bersifat public-read.
- `GET /storage/v1/bucket` dengan anon → 200 `[]` (daftar bucket tidak dibuka).
- File PDF master tersimpan sebagai objek storage (`drive_file_id` =
  `storage:<uuid>.pdf`), tetapi TIDAK disajikan langsung ke publik —
  satu-satunya jalur publik adalah `proxy-pdf` (§3a).
- CDN `cdn.bacagratis.com`:
  - `GET /pdfs/<nama>.pdf` → **403** dari server ini (Cloudflare). Fungsi
    `r$()` di bundle membentuk URL ini, tapi jalur yang benar-benar dipakai
    reader adalah proxy-pdf.
  - `GET /fallback/{ebooks,categories,blog-posts,settings}.json` → **403**
    lewat CDN, tetapi **200 lewat origin frontend**
    `https://bacagratis.com/fallback/...` (salinan statis katalog untuk
    fallback frontend; sudah diarsipkan di `data/fallback_*.json`).

## 5. Auth — Supabase Auth di `/auth/v1`

Konfigurasi server (dari `GET /auth/v1/settings`, publik):

- Provider aktif: **email = true, google = true**; semua provider lain
  (facebook, github, apple, discord, phone, …) = false.
- `disable_signup: false` (pendaftaran server terbuka),
  `mailer_autoconfirm: false` (daftar via API butuh konfirmasi email).

Metode login yang benar-benar dipakai aplikasi yang terpasang:

1. **Login user biasa = "Masuk dengan email pembelian" (tanpa password,
   tanpa kode OTP).** Dialog *Masuk ke akun BacaGratis* hanya meminta
   **email** (+ kode referral opsional). Alurnya:
   `POST /functions/v1/check-midtrans-payment-status` `{email, fingerprint, create_session:true}`
   → server memeriksa apakah email itu punya pesanan premium Midtrans yang
   terverifikasi → bila ya, server menerbitkan `auth_session.token_hash`
   → klien menukar `POST /auth/v1/verifyotp {token_hash, type:"magiclink"}`
   → sesi Supabase (access_token + refresh_token) tersimpan di localStorage
   `sb-bejicowolnkzvrwspwki-auth-token`. Teks UI menegaskan: *"tidak perlu
   kode atau verifikasi email"*.
   - Batas perangkat: maks `max_premium_devices=2`; sidik jari browser di
     localStorage `bacagratis_premium_device_fingerprint`; ada alur
     "Gunakan perangkat ini" (`replace_oldest_device`) bila kuota penuh.
   - Email admin ditolak di sini: error `admin_login_required`.
   - Email tanpa pembelian premium terverifikasi: `verified/is_premium`
     tidak terpenuhi → tidak ada sesi yang diterbitkan.
2. **Login admin = email + password** di halaman `/admin`:
   `POST /auth/v1/token?grant_type=password` (`signInWithPassword`).
   Setelah masuk, admin dicek via RPC `has_role({_role:"admin"})`.
3. **Google OAuth**: provider aktif di server (`google=true`) dan endpoint
   standarnya `GET /auth/v1/authorize?provider=google`, tetapi TIDAK ada
   pemanggilan `signInWithOAuth`/`signUp` di seluruh bundle aplikasi yang
   terpasang — tidak dipakai UI saat ini.
4. Reset password: `POST /auth/v1/recover` tersedia di pustaka auth
   (dipakai konteks admin); bukan bagian dari alur login user biasa.

Endpoint terkait sesi:

- `GET /auth/v1/user` dengan publishable key → **401**
  `{"code":401,"error_code":"no_authorization",...}` — butuh Bearer JWT user.
- **Tidak ada endpoint publik untuk memeriksa apakah sebuah email sudah
  terdaftar.** Grant password mengembalikan error generik
  `Invalid login credentials` untuk email tak dikenal maupun password salah.
  Satu-satunya permukaan yang menjawab soal email adalah
  `check-midtrans-payment-status`, dan yang dijawab adalah status
  **pembelian premium** email itu (`verified`, `is_premium`), bukan status
  pendaftaran akun.

### Yang terkunci di balik sesi login (JWT user)

- Baris milik sendiri di `premium_wishlists` + `premium_wishlist_albums`
  (koleksi/rak premium), `premium_orders`, `premium_devices`.
- `community_get_me` versi penuh (profil, favorite_ebooks, follower,
  pending_invites), `community_notifications` berisi,
  `community_mark_notifications_read`, `reader_sync_monthly_stats`.
- Unduh/baca ebook yang access_type-nya premium (di katalog anon saat ini
  tidak ada satu pun yang terlihat — RLS menyembunyikannya bila ada).
- Panel `/admin` + RPC admin/finance (butuh role admin, bukan sekadar login).

### Kredensial/sesi yang dibutuhkan untuk membuka permukaan login

Salah satu dari:

- **Email pembelian premium** user sendiri (untuk akun user ini:
  alamat email akun yang diberikan user) — dimasukkan ke dialog Masuk di
  situs; server menerbitkan sesi via magiclink token_hash. Tidak ada
  password yang terlibat.
- **Atau** salinan sesi yang sudah login dari browser user: nilai
  localStorage `sb-bejicowolnkzvrwspwki-auth-token` (berisi access_token +
  refresh_token Supabase).
- Untuk admin: email + password akun admin (halaman /admin).

Audit ini TIDAK membuat akun, TIDAK mencoba login, dan TIDAK mengirim
email user ke endpoint mana pun — pemetaan di atas murni dari bundle JS
publik + konfigurasi auth publik.

---

## 6. Origin frontend (bacagratis.com) — permukaan non-API

- `GET /sitemap.xml` → 1.444 URL: 1.353 `/ebook/<slug>`, 55 `/blog/<slug>`,
  27 `/category/<slug>`, 9 halaman statis. **Cocok persis** dengan total
  REST di §1a (validasi silang katalog lengkap).
- `GET /fallback/{ebooks,categories,blog-posts,settings}.json` → 200
  (lihat §4).
- `POST /api/contact` `{name, email, message, website}` — formulir kontak
  (serverless di origin frontend). Tidak diuji kirim.
- Rute SPA: `/library`, `/search?q=`, `/ebook/<slug>`, `/category/<slug>`,
  `/blog`, `/blog/<slug>`, `/reading`, `/wishlist`, `/premium`, `/community`,
  `/admin`, `/about`, `/contact`, `/cara-download`, `/cara-download-ios`,
  `/disclaimer`, `/privacy-policy`, `/terms-and-conditions`.
- Halaman `/ebook/<slug>` dan `/category/<slug>` di-prerender (SEO shell)
  sehingga metadata dasar bisa dibaca tanpa JS, tapi sumber kebenaran
  tetap REST di §1.

## 7. Ringkasan uji negatif penting

- Path tebakan di root API (`/`, `/docs`, `/openapi.json`, `/books`,
  `/v1/books`) → 404 `{"error":"requested path is invalid"}` (router
  Supabase/Kong, bukan permukaan aplikasi).
- `/rest/v1/` (OpenAPI) → 401, butuh secret key.
- CDN langsung untuk PDF & fallback → 403 dari IP server ini.
- RPC admin/finance dengan anon → 401 permission denied.
- Tabel member dengan anon → 200 tapi 0 baris (RLS) atau 42501 (grant).

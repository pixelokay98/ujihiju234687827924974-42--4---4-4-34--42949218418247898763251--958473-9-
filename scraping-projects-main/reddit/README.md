# Reddit Scraper — Audit Akses & Pemetaan Menyeluruh

Audit permukaan data Reddit untuk proyek scraping, 2026-12-05.
**Status: pemetaan menyeluruh SELESAI (2026-12-05); panen data
DIHENTIKAN atas keputusan user (2026-12-05) — rutenya sudah terpetakan
lengkap, jadi data bisa dipanen ulang kapan pun per kebutuhan. Hasil
parsial yang sudah terpanen (23.804 post, 42 MB, 295 jendela selesai)
tersimpan lokal dan panen bisa dilanjutkan persis dari titik itu
(marker `.done` utuh).**
Dokumen pendamping: `ENDPOINTS.md` (peta API resmi Reddit),
`ARCTIC_SHIFT.md` (peta lengkap Arctic Shift API), dan `SESSION_API.md`
(permukaan `.json` berbasis sesi login — terbukti lewat browser user sendiri).

Hasil pemetaan menyeluruh:

- **API resmi Reddit: 202 endpoint** terdokumentasi penuh dari dokumentasi
  klasik dev/api (semua keluarga: account, announcements, captcha, emoji,
  flair, links & comments, listings, live threads, misc, moderation,
  new modmail, modnote, multis, private messages, search, subreddits, users,
  widgets, wiki) + **7 alias `/api/filter/*`** = **209 rute**, masing-masing
  dengan metode, scope OAuth, parameter kunci, dan keterangan. Seksi
  Collections & Gold sudah tidak ada di dokumentasi resmi berjalan
  (dijelaskan di ENDPOINTS.md).
- **Arctic Shift: 20 endpoint** terverifikasi ulang terhadap README API
  resmi di repo `ArthurHeitmann/arctic_shift`, lengkap dengan semua
  parameter (termasuk `format` json/rss/jsonfeed) dan indeks dumps-nya.

## Peta akses

### Terkunci dari lingkungan ini (IP datacenter) — terbukti dengan probe

| Jalur | Hasil |
|---|---|
| `www.reddit.com/*.json` | **403** — halaman blokir HTML; blokir berbasis IP |
| `curl_cffi` impersonasi Chrome ke www.reddit.com | **403** — TLS impersonation tidak menolong (bukan blokir fingerprint) |
| `oauth.reddit.com` tanpa token | **403** |
| RSS (`*.rss`) | **429** |
| `old.reddit.com/*.json` | 200 tetapi **HTML**, bukan JSON |

Probe tersimpan di `probe_cffi.py`. Kesimpulan: tanpa kredensial OAuth, API resmi
Reddit tidak bisa dipakai sama sekali dari mesin ini.

### Terbuka — Arctic Shift (arsip publik)

`https://arctic-shift.photon-reddit.com` menjawab tanpa autentikasi apa pun dan
mengembalikan JSON post/komentar asli (skema sama dengan API Reddit). Data dari
**Juni 2005 sampai sekarang**, nyaris real-time (diarsipkan saat post dibuat,
score difinalkan ±36 jam). Batas utama: `limit` 100/panggilan pada search
(atau `"auto"` s/d 1000), rate limit tidak resmi (header `X-RateLimit-*`;
pelanggaran → 429), query berat bisa timeout 422 — perkecil limit / ulangi.

## Dua jalur yang tersedia

1. **Arctic Shift — panen arsip (jalur utama, tanpa kredensial).**
   Search posts/comments by subreddit/author/keyword/tanggal, lookup by ID
   (maks 500), pohon komentar, agregasi, data subreddit & user agregat,
   time series. Cocok untuk dataset historis besar per subreddit/user.
   Untuk volume sangat besar tersedia juga monthly dumps .zst (torrent).
2. **API resmi live — butuh app OAuth buatan user.**
   User membuat app (tipe `web app`) di reddit.com/prefs/apps, lalu token
   dari `POST /api/v1/access_token` (endpoint ini teruji LIVE dari lingkungan
   ini — menjawab 401 OAuth2 yang benar untuk kredensial dummy) dipakai ke
   `oauth.reddit.com` (100 query/menit/client).
   **Status jalur ini: TERTAHAN di akun.** Pembuatan app untuk akun user
   (Organic-Law7298, login Google) gagal dua kali dengan error
   "Max clients have been reached" meski akun tidak punya app sama sekali —
   halaman apps sendiri menyatakan penggunaan API harus didaftarkan dulu,
   dan akunnya masih baru (karma 1). Endpoint login/auth-nya sendiri sudah
   terpetakan & teruji semua (authorize, access_token semua grant,
   revoke_token, scopes, login klasik) — sample probe-nya di
   `data/samples/auth/`.
3. **Permukaan sesi (login browser user) — terbukti, tanpa app.**
   Dari browser user yang sudah login (IP residensial), permukaan `.json`
   klasik menjawab normal: daftar langganan (45 entri), friends, multireddit,
   saved, riwayat akun. Terdokumentasi penuh + sample nyata di
   `SESSION_API.md` dan `data/samples/session/`. Daftar langganan dari jalur
   inilah yang menjadi target panen kedua (lihat di bawah).

## Struktur data

```
data/samples/   Sample JSON asli dari Arctic Shift (diambil 2026-12-05)
  posts_search_indonesia.json            posts/search?subreddit=indonesia (5 post terbaru)
  comments_search_indonesia.json         comments/search?subreddit=indonesia (5 komentar)
  subreddits_search_prefix_indonesia.json subreddits/search?subreddit_prefix=indonesia (5)
  users_search_spez.json                 users/search?author=spez (agregat user)
  posts_search_author_spez.json          posts/search?author=spez (5 post)
  posts_ids_lookup.json                  posts/ids?ids=1yd5wkl (lookup 1 post)
  comments_tree.json                     comments/tree (pohon komentar 1 post r/indonesia)
  comments_aggregate_spez_yearly.json    comments/search/aggregate per tahun (author spez)
  time_series_global_posts_year.json     time_series global/posts/count per tahun (21 baris)
```

Skrip: `probe_cffi.py` (bukti blokir jalur resmi), `fetch_samples.py`
(pengambil 6 sample pertama, berjeda 2 detik antar-request),
`fetch_samples2.py` (3 sample tambahan pemetaan menyeluruh, berjeda 3 detik).
Catatan lapangan: agregasi posts r/indonesia per bulan kena timeout 422 dua
kali (subreddit besar) — agregasi per author berjalan normal.

## Panen data — Reddit Indonesia menyeluruh (2026-12-05, dihentikan)

Target: semua subreddit bertema Indonesia, dipanen lewat Arctic Shift oleh
`harvest.py` (stdlib murni, **resumable** — aman dihentikan & dijalankan ulang;
jendela yang selesai ditandai `.done` dan dilewati).

Tiga fase:

- **Fase A — enumerasi.** `subreddits/search` dengan `subreddit_prefix` untuk
  36 awalan (indonesia, indo, jakarta, bandung, …, papua), dedupe
  case-insensitive → **2.617 subreddit unik** tersimpan di
  `data/subreddits_indonesia.jsonl` (metadata lengkap, urut subscriber).
  Pencarian awalan menangkap banyak positif palsu (solo* = solo travel/Solo
  Leveling, java* = pemrograman, indore* = kota di India, dst.) — **1.894
  nama disaring keluar** dengan alasan per nama di
  `data/excluded_subreddits.json`, menyisakan **723 subreddit Indonesia
  asli** yang dipanen (terbesar r/indonesia, 993.364 subscriber).
  (Di repo GitHub berkas excluded itu tersimpan terpecah 4 bagian —
  `excluded_subreddits_part1..4.json` — karena batas ukuran per push;
  gabungan keempatnya identik dengan berkas lokal ini.)
- **Fase B — estimasi.** Untuk tiap subreddit: total post & komentar per tahun
  via `posts|comments/search/aggregate` (`aggregate=created_utc`,
  `frequency=year`; endpoint ini **wajib** diberi `after`/`before`).
  Hasil + total estimasi di `data/harvest_plan.json`. Subreddit raksasa yang
  agregasinya timeout dicatat `status: "unknown"` dan tetap dipanen per
  jendela waktu di Fase C.
- **Fase C — panen.** Per subreddit (subscriber terbanyak dulu), per jenis
  (posts lalu comments), per **jendela bulan**: `posts|comments/search`
  `limit=auto`, `sort=asc`. Jeda ±1 detik antar-request; 429 → tunggu sesuai
  `X-RateLimit-Reset` (default 60 detik); 422 → jendela dibagi dua
  (rekursif s/d 1 hari). Jalur cepat `run_indonesia.py` memanen r/indonesia
  lebih dulu selagi Fase B berjalan; marker `.done` bersama mencegah kerja
  ganda. Optimasi Fase C: untuk subreddit berstatus `ok` di Fase B, jendela
  bulan yang tahunnya (dan tahun tetangganya) nol semua menurut agregat
  tahunan dilewati — data tidak hilang, hanya request kosong yang dihemat;
  subreddit `unknown` tetap dipindai penuh per bulan.

Hasil panen:

```
data/subreddits_indonesia.jsonl   Metadata 2.617 subreddit (Fase A)
data/harvest_plan.json            Estimasi per subreddit + total (Fase B)
data/posts/<subreddit>.jsonl      Semua post satu subreddit (Fase C)
data/comments/<subreddit>.jsonl   Semua komentar satu subreddit (Fase C)
data/.done/<sub>__<jenis>__<YYYY-MM>.done   Marker jendela selesai
harvest.log                       Log proses utama (satu baris per jendela)
harvest_indonesia.log             Log jalur cepat r/indonesia
```

Melanjutkan panen: sejak 2026-12-05 panen berjalan sebagai **7 worker
paralel** — `run_indonesia.py` (jalur cepat r/indonesia) + 4 worker
`run_chunk.py data/subreddits_indonesia.jsonl <0-3> 4 0.4 indonesia` +
2 worker `run_chunk.py data/my_subreddits.jsonl <0-1> 2 0.4` — semua
berbagi marker `.done` yang sama, diawasi watchdog berkala. Sejak
perbaikan 2026-12-05 10:30 WIB, jendela yang gagal karena jaringan
dilewati TANPA ditandai `.done` (dicoba lagi di run berikutnya) dan
worker tidak mati karenanya.

## Panen kedua — subreddit langganan user (mulai 2026-12-05)

Daftar langganan akun user diambil lewat permukaan sesi
(`data/my_subscriptions_raw.json`: 45 entri = 44 subreddit + 1 profil
user). Metadata ke-44 subreddit di `data/my_subreddits.jsonl`
(24 lengkap dari Arctic Shift, 20 minimal karena endpoint search-nya
timeout 422 — tetap dipanen). Lima terbesar: r/pussy (3,28 jt),
r/milf (3,15 jt), r/OnlyFans101 (3,14 jt), r/lesbians (2,41 jt),
r/squirting (2,32 jt) subscriber — agregat tahunan kelimanya timeout
422 (`status: unknown` di `data/my_subs_estimates.json`), jadi total
panennya diperkirakan beberapa kali lipat r/indonesia dan menjadi
bagian terlama proyek ini.

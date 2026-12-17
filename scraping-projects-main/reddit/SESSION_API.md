# API Berbasis Sesi (Login Browser) — Reddit

Permukaan `.json` klasik Reddit yang menjawab dengan **cookie sesi login** (bukan
OAuth2, bukan app). Berbeda dari API resmi di `ENDPOINTS.md` dalam satu hal
menentukan: dari IP datacenter (lingkungan agen) permukaan ini mengembalikan
halaman blokir HTML, tetapi dari **browser user sendiri yang sudah login**
(IP residensial) semuanya menjawab JSON normal. Jadi jalur pengambilan datanya
adalah browser user; agen tidak memegang cookie-nya.

Terbukti live 2026-12-05 pada akun **Organic-Law7298** (login Google), lewat
Chrome user di PC.

## Cara pakai

- Base: `https://www.reddit.com` + path `.json` di bawah.
- Autentikasi: sesi login browser (cookie `reddit_session`/`token_v2` yang
  diterbitkan Reddit saat user login, termasuk login via Google).
- Paginasi listing: `?limit=N` (maks 100) + `&after=<fullname>` dari respons
  sebelumnya; selesai bila `data.after` bernilai null.
- Batas laju permukaan ini tidak dipublikasikan; dari browser user pemakaian
  normal tidak pernah dibatasi dalam pengujian.

## Endpoint yang terverifikasi

| Endpoint | Isi | Hasil pada akun ini |
|---|---|---|
| `GET /subreddits/mine/subscriber.json` | Semua subreddit yang diikuti akun, termasuk profil user yang diikuti (`subreddit_type: "user"`) | 45 entri: 44 subreddit + 1 profil (`u/pikomlok`); satu halaman, `after: null` — daftar lengkapnya di `data/my_subscriptions_raw.json` |
| `GET /api/v1/me/friends.json` | Daftar friends (sistem pertemanan lama) | `UserList` kosong — following gaya baru tidak muncul di sini, melainkan di daftar langganan sebagai profil `u_*` |
| `GET /api/multi/mine.json` | Multireddit / custom feed milik akun | 1 multi privat: **Pjhu** (`/user/organic-law7298/m/pjhu`, dibuat 2024-07-19, 0 subreddit di dalamnya) |
| `GET /user/{username}/saved.json` | Post & komentar yang disimpan akun (kind `t3`/`t1` bercampur) | 3 item, semua `t3` — r/holdthemoan, r/jigglybutts, r/pokies; `after: null` (sudah semua) |
| `GET /user/{username}/submitted.json` | Semua post milik akun | Kosong (`dist: 0`) — akun belum pernah memposting |
| `GET /user/{username}/comments.json` | Semua komentar milik akun | Kosong (`dist: 0`) — akun belum pernah berkomentar |
| `GET /user/{username}/overview.json` | Gabungan submitted + comments (ada di peta resmi, belum diambil sampelnya) | — |

Catatan: tiga endpoint terakhir bersifat publik per nama user (tidak butuh sesi
untuk akun publik), tetapi dari lingkungan agen tetap terblokir IP — sesi
browser user adalah satu-satunya jalur yang terbukti dari setup ini.

## Sample

Di `data/samples/session/`:

- `friends.json` — respons utuh apa adanya (kosong).
- `multireddits_mine.json` — respons utuh apa adanya (1 multi).
- `saved_summary.json` — ringkasan setia: JSON satu halaman penuh tidak
  disalurkan lewat laporan browser, jadi file ini menyimpan `dist`, `after`,
  dan field item (kind/subreddit/author/title) persis seperti dilaporkan.
- `submitted_empty.json`, `comments_empty.json` — struktur Listing
  direkonstruksi dari nilai nyata yang dilaporkan (dist 0, after null).

## Hubungan dengan jalur lain

- Daftar langganan dari permukaan ini dipakai sebagai target panen:
  44 subreddit-nya dipanen lewat Arctic Shift (lihat `README.md`, berkas
  `data/my_subreddits.jsonl`, proses `run_my_subs.py`).
- Permukaan ini TIDAK memberi akses API terprogram dari server agen — untuk
  itu tetap perlu app OAuth2, yang pembuatan app-nya tertahan batas akun
  ("Max clients have been reached", tercatat di `README.md`).

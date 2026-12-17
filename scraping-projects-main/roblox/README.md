# Roblox Web API — Dokumentasi & Sample

Proyek dokumentasi permukaan API web **Roblox** (`*.roblox.com`), dibuat
2026-12-04 mengikuti pola proyek scraping sebelumnya: peta endpoint dari
sumber resmi + satu sample data nyata per keluarga endpoint publik.
**Tanpa login, tanpa cookie `.ROBLOSECURITY`, tanpa kredensial apa pun** —
endpoint yang butuh sesi hanya didokumentasikan, tidak dieksekusi.

Berbeda dengan MangaDex (satu API, satu spec), Roblox **tidak punya API
tunggal**: permukaannya adalah puluhan service mandiri di subdomain
`roblox.com` (users, groups, games, catalog, thumbnails, …), masing-masing
dengan versi, model, dan kebijakan auth sendiri.

## Isi

| Berkas | Isi |
|---|---|
| `ENDPOINTS.md` | Peta **608 route** dari dokumentasi rujukan resmi per-domain, dikelompokkan per service, dengan status auth per route + bagian service tanpa dokumentasi resmi |
| `data/domain_docs/` | Salinan 31 berkas rujukan resmi (`create.roblox.com/docs/cloud/reference/domains/<service>.md`) yang menjadi sumber peta |
| `data/raw/` | Respons mentah utuh: 73 berkas sample/probe |
| `data/samples/` | Sama dengan berkas raw (daftar utuh; 15 berkas yang dulu dipotong maks. 3 item diambil ulang utuh pada 2026-12-09) |
| `data/sample_index.json` | Indeks nama sample → method, URL, status HTTP |
| `probe_services.py` | Probe keberadaan service (root + `/docs` untuk 36 kandidat subdomain) |
| `fetch_domain_docs.py` | Pengunduh berkas rujukan domain resmi (49 kandidat slug) |
| `parse_docs.py` | Parser berkas rujukan → inventaris route terstruktur |
| `sample.py` + `sample_fixup.py` | Pengambilan sample berantai + perbaikan transport via curl |
| `gen_endpoints.py` | Generator `ENDPOINTS.md` dari inventaris + klasifikasi auth hasil uji live |
| `profile_stalk.py` | Alat dossier profil publik: satu username/userId → satu JSON dossier dari semua sumber publik (lihat bagian terakhir) |
| `data/profiles/` | Dossier hasil `profile_stalk.py` (`Roblox.json` = user 1, `builderman.json` = user 156) |

## Status verifikasi (2026-12-04)

| Aspek | Hasil |
|---|---|
| Keterjangkauan | ✅ Mayoritas service menjawab dengan curl/urllib + User-Agent mirip browser, tanpa header lain |
| Service dengan docs rujukan resmi | **31 service** |
| Total route terdokumentasi | **608 route** (terbesar: auth 95, groups 87, gameinternationalization 66, develop 36, twostepverification 31, avatar 30) |
| Klasifikasi auth route | ±187 publik/pra-login · ±141 GET butuh sesi/izin · 215 tulis sesi+CSRF · 65 endpoint kredensial (auth) |
| Sample tersimpan | **73 berkas**: 49× HTTP 200, 1× 302 (assetdelivery), sisanya bukti dinding auth (12× 401, 7× 403, 2× 404), 1× 503 (chat), 1× gagal transport total (marketplace) |
| Service tanpa docs resmi yang diprobe | chat, marketplace, search, discovery, economycreator, textfilter, voice, billing + 11 slug lain yang 404 di katalog rujukan |

## Rantai sample

Seed: user `1` (akun "Roblox"), user `156` (builderman), group `1`.
Dari user 1: profil, pencarian user, riwayat username builderman, counts
friends/followers/following, presence (POST publik), konfigurasi avatar +
daftar asset yang dipakai → **asset 301811432** menjadi kunci rantai
katalog/ekonomi/marketplace/thumbnail/inventory. Dari daftar game user 1:
**universe 295594** ("Chaos Canyon", rootPlace 14403) menjadi kunci rantai
games/badges/develop/thumbnail game. Group 1 menjadi kunci rantai
groups/economy.

## Pola X-CSRF-Token (tulis)

Semua POST/PATCH/DELETE di luar tiga POST publik terverifikasi mengikuti
pola yang sama: panggilan pertama tanpa token dijawab
`403 {"code":0,"message":"XSRF token invalid"}` **disertai header respons
`x-csrf-token`**; panggilan diulangi dengan header `X-CSRF-TOKEN: <token>`
itu. Untuk aksi milik akun, token saja tidak cukup — tetap wajib cookie
sesi `.ROBLOSECURITY`. Bukti live: `POST catalog/v1/catalog/items/details`
mengeluarkan token lewat header, tetapi pengulangan **tanpa sesi** tetap
ditolak 403, jadi endpoint itu dalam praktiknya terikat sesi. Tiga POST
yang terverifikasi benar-benar publik tanpa pola ini: lookup user by id,
lookup user by username (users), dan presence.

## Rate limit & etika

- Proyek ini berjalan ≤2 req/detik (jeda 0,55 detik) dengan limit kecil
  di semua daftar; **tidak ada respons 429** yang ditemui selama audit.
- Beberapa POST gagal di level transport lewat urllib dari lingkungan ini
  tetapi berhasil lewat curl (dicatat apa adanya; sample final memakai
  curl untuk panggilan tersebut). Host `marketplace.roblox.com` gagal
  total di kedua jalur (koneksi ditutup server, curl exit 52).
- Gambar thumbnail **tidak diunduh** — yang disimpan hanya JSON berisi
  URL-nya. Isi aset dari assetdelivery juga tidak diunduh (hanya status
  redirect/lokasi CDN).

## Keunikan & kegagalan yang ditemukan (apa adanya)

- **Badges**: route yang dicari-cari ternyata terbelah — daftar badge per
  user (`GET badges/v1/users/{userId}/badges`) kini **401** persis seperti
  yang diduga di awal audit (`code 9002`, "Authentication token is
  missing", untuk user 1 maupun 156), sedangkan badge per universe
  (`/v1/universes/{universeId}/badges`) dan badge by id
  (`/v1/badges/{badgeId}`) **publik 200**. Itulah route publik yang benar.
- **Friends terbelah serupa**: counts (friends/followers/followings)
  publik 200, tetapi daftarnya terblokir — followers/followings 401,
  daftar friends 403 dengan pesan aneh "Request Context Failure:
  response code is not 200" (kedua user uji). Metadata friends juga 401.
- **Docs vs praktik berbeda dua arah** (seperti Statistics di MangaDex):
  `games/v1/games/multiget-place-details` terdokumentasi sebagai bacaan
  biasa tetapi menjawab **401**; sebaliknya
  `games/v1/games/multiget-playability-status` ditulis "untuk user yang
  terautentikasi" tetapi menjawab **200 publik**.
- **Route legacy yang masih hidup tanpa terdokumentasi**:
  `GET games/v1/games/votes?universeIds=` (200) dan
  `GET economy/v2/assets/{assetId}/details` (200) tidak ada di dokumentasi
  rujukan saat ini. Pencarian katalog legacy `search.roblox.com/catalog/json`
  juga masih 200.
- **Inventory user 1**: `can-view-inventory` = `false`, dan `is-owned`
  menjawab 403 — tetapi daftar **collectibles tetap publik 200** (kebocoran
  kecil yang konsisten: collectibles memang diperlakukan publik).
- **Catalog**: `GET /v2/search/items/details` hanya menerima
  `limit` ∈ {10, 28, 30, 60, 120} — di luar itu 400 dengan pesan yang
  menyebut nilai yang diizinkan.
- **accountinformation roblox-badges 404**: `GET /v1/users/{userId}/roblox-badges`
  menjawab `404 NotFound` untuk kedua user uji (route terdokumentasi,
  sample-nya adalah badan 404 itu sendiri).
- **chat tidak sehat dari sini**: `/docs` dan probe
  `POST /v2/get-user-conversations` sama-sama 503
  (`code 9007`, "Service Instances Unavailable").
- **marketplace tidak terjangkau**: host menutup koneksi untuk semua
  jalur dari lingkungan ini; route `GET /v1/productinfo` hanya bisa
  didokumentasikan dari referensi komunitas, tanpa sample.
- **assetdelivery**: v1 menjawab 302 redirect ke URL CDN bertanda tangan,
  v2 menjawab JSON berisi lokasi yang sama. Aset terbatas (id 1818)
  menjawab 409 "User is not authorized to access Asset."
- **Yang dulu publik sekarang terkurung**: `premiumfeatures
  validate-membership`, `trades metadata`, `trades can-trade-with`,
  `followings universes`, dan seluruh notifications menjawab 401.
- **Dokumentasi berpindah rumah**: halaman `/docs` per service kini
  menyajikan Creator Hub; sumber kanonis yang bisa diparse adalah berkas
  Markdown per domain di `create.roblox.com/docs/cloud/reference/domains/`.
  Jalur Swagger JSON lama (`/docs/json`, `/swagger/docs/v1`, dst.) semuanya
  404. Berkas `presence.md` resmi bahkan tidak mencantumkan `api_base_url`.
- **auth adalah service terbesar** (95 route: login v1–v3, signup, passkey,
  2SV, recovery, SSO, Xbox) — seluruhnya endpoint kredensial/sesi, tidak
  satu pun dieksekusi.

## Profil publik (stalking) — apa saja yang terlihat

`profile_stalk.py <username|userId>` merangkai semua sumber publik di
bawah ini menjadi satu dossier JSON di `data/profiles/<username>.json`
(username di-resolve lewat POST publik `users/v1/usernames/users`).
Terbukti pada dua akun uji: user 1 ("Roblox") dan user 156 (builderman,
di-resolve dari username). Semua panggilan ≤2 req/detik, tanpa kredensial.

| Kategori data | Sumber endpoint | Status |
|---|---|---|
| Profil inti: nama, display name, bio/description, tanggal dibuat, status banned, verified badge | `GET users/v1/users/{userId}` | ✅ Publik |
| Riwayat username sebelumnya | `GET users/v1/users/{userId}/username-history` | ✅ Publik |
| Umur akun | Dihitung dari `created` pada profil | ✅ Turunan |
| Jumlah friends / followers / following | `GET friends/v1/users/{userId}/{friends,followers,followings}/count` | ✅ Publik (angkanya saja) |
| **Daftar** friends / followers / following | `GET friends/v1/users/{userId}/friends` (403), `/followers` & `/followings` (401) | 🔒 Berdinding sesi — **terbuka dengan sesi login** (dibuktikan 2026-12-04, lihat bawah) |
| Presence: status online/in-game/in-studio, lokasi terakhir, placeId/universeId bila sedang bermain, lastOnline | `POST presence/v1/presence/users` | ✅ Publik (kedua akun uji sedang Offline/"Website", lastOnline tidak diisi API) |
| Konfigurasi avatar: tipe (R6/R15), skala tubuh, warna tubuh, emote | `GET avatar/v1/users/{userId}/avatar` | ✅ Publik |
| Aset yang sedang dipakai + nama/pembuat/harga tiap aset | `GET avatar/v1/users/{userId}/currently-wearing` → detail per aset `GET economy/v2/assets/{assetId}/details` (route legacy publik) | ✅ Publik |
| URL thumbnail avatar (headshot, bust, full body) | `GET thumbnails/v1/users/avatar-headshot`, `/avatar-bust`, `/avatar` | ✅ Publik (URL saja, gambar tidak diunduh) |
| Keanggotaan grup + nama peran + rank + flag pemilik grup | `GET groups/v2/users/{userId}/groups/roles` | ✅ Publik (builderman: pemilik Builders Club, Turbo Builders Club, dan grup Builderman; rank 250 di grup Staff) |
| Bendera keterbukaan inventory (`canView`) | `GET inventory/v1/users/{userId}/can-view-inventory` | ✅ Publik |
| Daftar collectibles (limited) + total RAP (recentAveragePrice) | `GET inventory/v1/users/{userId}/assets/collectibles` | ✅ Publik **bahkan saat `canView=false`** (user 1: canView=false, tetapi 2.000+ collectibles terbaca; dossier berhenti di batas 20 halaman sehingga total RAP-nya batas bawah). Isi inventory non-collectibles mengikuti `canView` |
| Game favorit user | `GET games/v2/users/{userId}/favorite/games` | ✅ Publik (builderman: 11 game; user 1: 0) |
| Game buatan user | `GET games/v2/users/{userId}/games` | ✅ Publik (user 1: Chaos Canyon, Rocket Arena, Crossroads; builderman: 0) |
| **Daftar badge yang dimiliki user** | `GET badges/v1/users/{userId}/badges` → 401 `code 9002` | 🔒 Berdinding sesi (terverifikasi untuk user 1 dan 156; yang publik hanya badge per universe dan badge per id) |
| Status teks profil / isi inventory privat | — | 🔒 Tidak tersedia publik: status bukan bagian respons profil publik, dan inventory non-collectibles tertutup bila `canView=false` |

## Pembuktian sesi (2026-12-04)

Dengan sesi login pemilik akun (cookie diekspor utuh dari browser pemilik,
dipakai sekali jalan, tidak disimpan), ketiga daftar yang berdinding itu
terbuka penuh lewat `fetch_lists.py`:

- Akun pemilik: friends 35 (utuh), followers 0, followings 0
- builderman (156): followers & followings disample 200 entri (2 halaman,
  paginasi cursor terbukti; total followers 69,9 jt tidak diambil habis)
- Roblox (1): followers disample 200 entri
- User 4852 (dari followings builderman): friends 31 (utuh) — membuktikan
  daftar teman pihak ketiga juga terbaca selama sesi aktif

Pelajaran teknis: nilai `.ROBLOSECURITY` yang disalin manual gagal 401
karena 4 karakter bergeser saat penyalinan; ekspor Netscape utuh yang
di-parse mesin langsung diterima (200). Selalu parse dari ekspor, jangan
salin manual. Data tersimpan di `data/raw_loggedin/` + `data/samples_loggedin/`
dan identitas akun di `data/member/` (tanpa kredensial apa pun).

## Badge per user — celah tertutup (2026-12-04)

Route `GET badges/v1/users/{userId}/badges` yang anonimnya 401 (code 9002)
ternyata **terbuka penuh dengan sesi login** (`fetch_badges.py`): akun
pemilik 60 badge, builderman 31 badge, user 4852 2 badge, Roblox (1) 0.
Data di `data/raw_loggedin/badges_*.json` + `data/samples_loggedin/`.
Dengan ini seluruh keluarga daftar (teman, followers, following, badge)
sudah terbukti dua arah: berdinding anonim, terbuka bersesi.

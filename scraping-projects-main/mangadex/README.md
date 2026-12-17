# MangaDex API — Dokumentasi & Sample

Proyek dokumentasi API publik **MangaDex** (`https://api.mangadex.org`),
dibuat 2026-12-04 mengikuti pola proyek scraping sebelumnya: peta endpoint
lengkap dari sumber resmi + satu sample data nyata per keluarga endpoint
publik. **Tanpa kunci API, tanpa login, tanpa kredensial apa pun** — API
ini memang terbuka untuk baca.

## Isi

| Berkas | Isi |
|---|---|
| `ENDPOINTS.md` | Peta 113 operasi dari spec OpenAPI resmi, dikelompokkan per tag, dengan parameter kunci dan status auth per route |
| `data/openapi.yaml` | Salinan spec resmi (OpenAPI 3.0.3, API v5.13.1) dari `https://api.mangadex.org/docs/static/api.yaml` |
| `data/raw/` | Respons mentah utuh: 25 berkas JSON sample + `ping.txt` |
| `data/samples/` | Sama dengan berkas raw (daftar utuh; 14 berkas yang dulu dipotong/di-trim diambil ulang utuh pada 2026-12-09, termasuk statistics_manga_batch yang kini sama persis dengan respons mentahnya) |
| `data/sample_index.json` | Indeks nama sample → berkas |
| `sample.py` | Skrip pengambilan sample utama (berantai dari daftar manga) |
| `sample_lists.py` | Skrip susulan: perburuan custom list publik + indeks |

## Status verifikasi (2026-12-04)

| Aspek | Hasil |
|---|---|
| Keterjangkauan | ✅ `/ping` → `pong`; `GET /manga` → 200, tanpa header khusus selain User-Agent |
| Total route di spec | **113 operasi** (22 grup tag) |
| Publik menurut spec | 26 operasi (22 GET + login/refresh/legacy/delete-code POST) |
| Publik dalam praktik | 26 + **7 lagi** (keluarga Statistics 6 + report reasons) yang ditandai auth di spec tetapi menjawab 200 tanpa token |
| Auth-only (tidak dieksekusi) | 80 operasi tulis/akun — didokumentasikan di ENDPOINTS.md sebagai "butuh login" |
| Sample tersimpan | **25 keluarga endpoint** (semua HTTP 200) |
| Sample gagal | 3: `GET /list/{id}`, `GET /list/{id}/feed`, `POST /legacy/mapping` (rincian di bawah) |

## Rantai sample

Satu manga nyata menjadi akar rantai: "I Met the Male Lead in Prison"
(`dc07afaa-643a-4bf4-a9d0-b21ecc101736`) → feed chapter EN (14 chapter) →
satu chapter → `/at-home/server/{chapter}` (node
`cmdxd98sb0x3yprd.mangadex.network`, hash chapter + daftar nama berkas
halaman kualitas penuh & data-saver — **gambar tidak diunduh**, hanya
JSON-nya) → cover, author, artist, grup scanlation, uploader → statistik
manga/grup/chapter → 77 tag → aggregate, rekomendasi, relasi, manga acak.

## Kegagalan & celah (apa adanya)

- **Custom list publik tidak ditemukan**: `GET /user/{id}/list` menjawab
  200 tetapi kosong untuk 8 user yang terantai (uploader chapter + anggota
  grup). Akibatnya `GET /list/{id}` dan `GET /list/{id}/feed` — keduanya
  publik menurut spec — belum punya sample; endpoint-nya terdokumentasi
  penuh di ENDPOINTS.md.
- **`POST /legacy/mapping` timeout**: dua percobaan (batas 60 dan 90
  detik) tidak dijawab server dari lingkungan ini. Endpoint pemetaan ID
  lama ini memang dikenal sangat lambat; tidak ada data yang disimpan.

## Rate limit & etika

- MangaDex membatasi ±5 req/detik per IP untuk API dan lebih ketat untuk
  `/at-home` (maks. 40 req/menit per IP); proyek ini berjalan <3 req/detik
  dengan jeda 0,45 detik antar panggilan.
- Hasil `/at-home/server` tidak boleh di-cache >30 menit (baseUrl node
  bersifat sementara); proyek ini hanya menyimpan satu respons sebagai
  sample dokumentasi.
- Semua panggilan memakai User-Agent deskriptif
  `MuseScraper/1.0 (personal documentation project)`.

## Keunikan yang ditemukan

- **Spec tertinggal dari praktik**: seluruh keluarga `/statistics/*` dan
  `GET /report/reasons/{category}` ditandai wajib auth di spec, tetapi
  publik dalam praktik (terverifikasi). Sebaliknya `GET /user` (daftar
  user) memang wajib auth.
- **Author = artist**: satu entitas `author`; peran dibedakan dari jenis
  relasi pada manga (`author` vs `artist` di `relationships`).
- **Ekspansi relasi** lewat `includes[]` adalah pola sentral: tanpa itu,
  `relationships` hanya berisi `{id, type}`; dengan itu, objek terkait
  ikut disisipkan lengkap.
- Paginasi `limit`/`offset` (bukan cursor), dengan `total` selalu
  disertakan — memudahkan audit kelengkapan.
- Rekomendasi: ringkasan spec menyebut "up to 20", respons nyata berisi
  24 entri saat pengambilan.
- Statistik manga menyertakan distribusi skor 1–10, rating bayesian,
  jumlah follow, dan jumlah balasan komentar forum per entitas.
- Tidak ada permukaan berbayar sama sekali: tidak ada premium, pembayaran,
  atau DRM di API ini — kontras penuh dengan Spotify/CoC.

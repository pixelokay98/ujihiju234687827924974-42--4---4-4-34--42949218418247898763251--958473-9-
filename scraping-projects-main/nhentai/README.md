# nhentai Scraper — Audit API v2

Audit permukaan data nhentai untuk proyek scraping, 2026-12-05.
**Status: audit SELESAI. Panen massal belum dimulai (keputusan terpisah).**
Dokumen pendamping: `ENDPOINTS.md` (peta lengkap 143 operasi dari
`openapi.json` resmi yang tersimpan di repo ini).

## Ringkasan verdict

| Permukaan | Status |
|---|---|
| Web `nhentai.net` | **Terblokir** — Cloudflare challenge ("Just a moment...", 403) dari lingkungan ini |
| API v1 (`/api/...`) | **PENSIUN** — semua route menjawab 403 teks "Use new API https://nhentai.net/api/v2/docs" |
| API v2 (`/api/v2/...`) | **TERBUKA** — seluruh permukaan baca menjawab tanpa autentikasi (lihat di bawah) |
| CDN gambar (`i1–i4` / `t1–t4.nhentai.net`) | **TERBUKA** — berkas nyata terunduh utuh & valid (bukti WebP tersimpan) |

## API v2 — angka kunci

- Spec resmi: OpenAPI 3.1.0 (FastAPI), `openapi.json` 281 KB tersimpan di
  folder ini. Dokumentasi Swagger di `/api/v2/docs`.
- **124 path, 143 operasi.** Keluarga: moderation 63, galleries 18,
  taxonomy 18, auth 9, user 7, zones 5, tags 4, blacklist 3, comments 3,
  users 3, favorites 2, gts 2, search 1, cdn 1, config 1, captcha 1,
  pow 1, root 1.
- Spec MENDEKLARASIKAN dua autentikasi — `Authorization: User <token>`
  (sesi) dan `Authorization: Key <api_key>` (API key dari pengaturan
  akun) — dan menandai hampir semua endpoint baca sebagai wajib auth.
  **Kenyataan teruji: deklarasi itu tidak ditegakkan untuk baca.**
  Search, daftar gallery, detail, related, komentar, tagged, popular,
  random, dan bahkan taxonomy/stats semuanya menjawab **200 anonim**.
  Yang benar-benar menolak anonim hanya permukaan akun: `GET /api/v2/user`
  dan `GET /api/v2/favorites` → 401 `{"error": "Authentication required"}`
  (sample tersimpan). Endpoint tulis/moderasi tidak diuji (di luar audit
  baca) dan diasumsikan terkunci sesuai spec.
- Respons paginasi seragam: `{result, num_pages, per_page, total}`.
  Error berbentuk `{error: ...}`; 429 dideklarasikan di spec untuk
  endpoint baca utama.

## Total katalog (menurut API, 2026-12-05)

- **Gallery: 666.323** — dari `total` pada `GET /api/v2/galleries`
  (cara hitung: response paginasi membawa `total` + `num_pages`;
  tidak perlu query khusus). Sebagai pembanding, search `naruto`
  memberi total 2.823.
- Taksonomi (`total` pada `GET /api/v2/tags/{type}`): artist **33.461**,
  group **25.433**, character **18.099**, tag **4.804**, parody **4.424**,
  language **15**, category **3**.
- Detail gallery membawa semua yang dibutuhkan panen: judul (en/jp),
  `media_id`, daftar tag ter-resolve (bukan hanya id), `num_pages`,
  `num_favorites`, tanggal unggah, dan daftar halaman berisi path berkas
  + dimensi + path thumbnail per halaman.

## Pengiriman gambar (CDN) — terbukti

Host resmi diumumkan API sendiri lewat `GET /api/v2/cdn` / `/config`:
image `https://i1..i4.nhentai.net`, thumbnail `https://t1..t4.nhentai.net`
(host lama `i.nhentai.net` / `t.nhentai.net` juga masih menjawab).
Pola URL (path persis dari field API):

```
thumbnail gallery : {thumb_server}/galleries/{media_id}/thumb.webp
halaman penuh     : {image_server}/galleries/{media_id}/{n}.webp
thumbnail halaman : {thumb_server}/galleries/{media_id}/{n}t.webp
sampul            : {image_server}/galleries/{media_id}/cover.webp.webp
```

Bukti nyata (gallery 699530, media_id 4349636): thumbnail terunduh utuh
200 `image/webp` 23.836 byte (WebP valid 500×751) dan halaman 1 utuh
200 `image/webp` 153.486 byte (1280×1923, persis dimensi di API) —
tersimpan sebagai `data/samples/thumb_proof.webp` dan
`data/samples/page1_proof.webp`.

Catatan lingkungan: transfer lewat urllib dari mesin ini sering putus
di tengah (IncompleteRead pada ~16 KB / ~130 KB, pola yang sama seperti
proyek Reddit) — host-nya menjawab benar, hanya alirannya terpotong.
`curl --retry` menyelesaikan unduhan sampai utuh. Panen gambar nanti
wajib memakai pengunduh yang tahan putus + verifikasi ukuran.

## Kelayakan panen

- **Skala:** 666 ribu gallery. Metadata saja (detail per gallery) =
  666 ribu panggilan API ≈ pada laju sopan 1 req/detik ≈ 7–8 hari;
  daftar `GET /api/v2/galleries` per_page besar memangkasnya jauh
  (per_page teruji 5; batas atasnya belum diuji). Gambar penuh adalah
  orde yang sama sekali lain (rata-rata belasan halaman per gallery,
  ~150 KB/halaman → terabyte) — panen gambar total tidak realistis;
  yang realistis: metadata tuntas + gambar per pilihan.
- **Rate limit teramati:** ±40 panggilan audit berjeda ±2 detik —
  **tidak ada 429 sama sekali**. Spec mendeklarasikan 429, jadi batas
  itu ada; angka pastinya tidak dipublikasikan. Jeda sopan + backoff
  wajib dipertahankan.
- **Keandalan koneksi:** API sesekali memutus respons di tengah
  (RemoteDisconnected/IncompleteRead) — retry sederhana selalu berhasil
  pada percobaan ke-2 selama audit. Mesin panen harus retry per item
  dan resumable per gallery, pola yang sama seperti proyek-proyek
  sebelumnya.

## Sample

30 berkas JSON di `data/samples/` (setiap respons disimpan mentah dengan
_status HTTP-nya) + 2 bukti WebP: root, cdn, config, captcha (Turnstile),
pow (proof-of-work, difficulty 16), zones, search, daftar gallery,
popular, random, detail, related, komentar + hitungannya, tagged,
tags per 7 tipe + by-slug + by-ids + search (POST), gts new-tags,
taxonomy link-services + stats, dan dua bukti batas anonim (401 user &
favorites). Kedua berkas WebP (`thumb_proof.webp`, `page1_proof.webp`)
hanya tersimpan lokal — berkas biner tidak ikut ke repo Git.

## Panduan Pakai Cepat (untuk proyek berikutnya)

Semua resep di bawah terverifikasi 2026-12-05. Base: `https://nhentai.net`.
Endpoint baca **tidak butuh autentikasi apa pun** (abaikan deklarasi auth
di spec — yang benar-benar menolak anonim hanya `GET /api/v2/user` dan
`GET /api/v2/favorites`, 401).

1. **Enumerasi katalog penuh** — `GET /api/v2/galleries?page=N&per_page=100`.
   Respons selalu berbentuk `{result, num_pages, per_page, total}`;
   `total` saat audit = 666.323, jadi ±6.664 halaman pada per_page 100.
   Item daftar berisi `id`, `media_id`, judul EN/JP, `num_pages`,
   `num_favorites`, `tag_ids`.
2. **Pencarian** — `GET /api/v2/search?query=<teks>&sort=<...>&page=N`
   (bentuk respons sama seperti daftar). Sintaks query mengikuti
   pencarian web nhentai (nama tag/artist/parody sebagai frasa).
3. **Detail satu gallery** — `GET /api/v2/galleries/{id}`: judul lengkap,
   `media_id`, daftar `tags` (dengan tipe & nama), `pages` (path + dimensi
   tiap halaman), `num_pages`, `num_favorites`, `upload_date`.
   Pendampingnya: `/related` (gallery terkait) dan
   `/comments?page=N&per_page=M` + `/comments/count` (komentar).
4. **Gallery per tag** — cari dulu id tag-nya lewat
   `GET /api/v2/tags/{tag|artist|character|parody|group|language|category}`
   (berpaginasi, ada juga by-slug dan by-ids), lalu
   `GET /api/v2/galleries/tagged?tag_id=<id>&page=N`.
5. **Gambar** — host jangan di-hardcode: panggil `GET /api/v2/cdn` untuk
   daftar server aktif (saat audit: gambar `i1–i4.nhentai.net`, thumbnail
   `t1–t4.nhentai.net`; host lama `i.`/`t.` juga masih menjawab). Pola URL
   dari `media_id` mana pun: thumbnail `{server}/galleries/{media_id}/thumb.webp`,
   halaman ke-n `{server}/galleries/{media_id}/{n}.webp`,
   thumbnail halaman `{server}/galleries/{media_id}/{n}t.webp`,
   sampul `{server}/galleries/{media_id}/cover.webp.webp`.
   Path persis per gallery juga tersedia di respons detail
   (`thumbnail.path`, `cover.path`, `pages[].path`).
6. **Etika & keandalan** — beri jeda ±1–2 detik antar-request (batas resmi
   tidak dipublikasikan; spec menyebut 429 tapi audit tidak pernah
   menerimanya). Unduhan dari lingkungan ini sering putus di tengah
   (IncompleteRead) — pakai `curl --retry` atau retry sendiri dan
   verifikasi ukuran/dimensi terhadap respons API.
7. **Jalan buntu yang tidak usah dicoba lagi** — web `nhentai.net`
   (Cloudflare challenge dari IP datacenter) dan API v1
   (`/api/...` pensiun, menjawab "Use new API"). Semua kebutuhan baca
   lewat v2.

Contoh minimal (Python stdlib) mengambil semua id katalog:

```python
import json, time, urllib.request

BASE = "https://nhentai.net"
def get(path):
    req = urllib.request.Request(BASE + path,
        headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

page = 1
while True:
    d = get(f"/api/v2/galleries?page={page}&per_page=100")
    for g in d["result"]:
        print(g["id"], g["media_id"], g["english_title"])
    if page >= d["num_pages"]:
        break
    page += 1
    time.sleep(1)
```

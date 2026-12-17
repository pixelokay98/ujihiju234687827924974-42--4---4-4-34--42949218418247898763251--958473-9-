# Audit Cosplaytele (cosplaytele.com + Telegram @cosplaytele2)

Audit permukaan publik mengikuti standar proyek scraping user (tahap 1–3:
verifikasi identitas, audit permukaan, dokumentasi + sampel). Panen penuh
(metadata saja, tanpa berkas foto) dipilih user 2026-12-09 dan **selesai
2026-12-11** — hasil di bagian "Hasil panen" di bawah.

## Identitas terverifikasi (dari sumber primer, 2026-12-09)

- Situs: **Cosplaytele** — tagline "Fast - Security - Free". Arsip set foto
  cosplay; tiap post berformat *cosplayer – karakter – franchise* dengan
  jumlah foto di judul (contoh terverifikasi: `Machi馬吉 – Demon Sister
  "103 photos"`).
- Platform: **WordPress 7.2** (meta generator), tema **Flatsome** +
  flatsome-child, di belakang **Cloudflare** dengan cache **LiteSpeed**.
  Header homepage memuat `link: <https://cosplaytele.com/wp-json/>;
  rel="https://api.w.org/"`.
- Kanal Telegram: **@cosplaytele2**, nama tampil "Cosplaytele",
  **167K subscribers** (angka pada pratinjau publik t.me/s). Pola post
  kanal: teks "<Cosplayer> cosplay <Karakter> – <Franchise>" + tautan ke
  post situs + album foto dari CDN Telegram (cdn5.telesco.pe). ID post
  kanal terbaru saat audit: 9563.
- Author situs tunggal: user id 1 (slug `yanhanna`, nama tampil "Sophia").

## Arsitektur

- Konten = post type standar WP `post` (tidak ada custom post type).
  Hanya dua taksonomi: `category` dan `post_tag`, dipakai campuran:
  - Kategori (656): jenis/gaya konten (Cosplay Nude 2.952 post, Cosplay
    Free Style 2.714, Game 2.012, Video Cosplay 1.393) **dan** nama
    cosplayer (mis. Machi馬吉, 27 post).
  - Tag (342): franchise (Genshin Impact 518, Azur Lane 234, Honkai Star
    Rail 186) dan atribut (Nun 76).
- Galeri foto tiap post di-host sendiri:
  `wp-content/uploads/<tahun>/<bulan>/<Nama>-<n>_result.webp`
  (post contoh: 103 gambar; total entri gambar di sitemap: 354.948).
- Tautan unduh set penuh ada di dalam konten post, pola terverifikasi:
  **GoFile** `https://gofile.io/d/<id>` dan **SoraFolder**
  `https://sorafolder.com/d/<token>`, plus tautan Telegram.
- Plugin yang terdeteksi dari namespace REST: Yoast SEO (sitemap +
  head), WordPress Popular Posts, LiteSpeed Cache, Contextual Related
  Posts, Ajax Search Lite.

## Angka katalog (dua jalur, apa adanya)

| Jalur | Hasil |
|---|---|
| WP REST header `x-wp-total` | **5.742 post** (58 halaman @100) |
| Sitemap Yoast (6 berkas post-sitemap) | **5.282 `<loc>`** = 5.281 post + 1 homepage |

Kedua jalur **tidak cocok persis** (selisih 461). Sitemap hanya memuat URL
yang dianggap layak indeks oleh Yoast dan berkasnya ter-cache, sedangkan
header REST menghitung semua post terbit — perbedaan dicatat apa adanya,
bukan dirata-rata. Angka pendukung dari header REST yang sama: kategori
656, tag 342, media 398.747, halaman 10, user 1, komentar 0 (komentar
ditutup: `comment_status: closed` pada post).

## Hasil panen (selesai 2026-12-11 04:22 WIB)

Scraper `cosplaytele_scraper.py` (fase `posts|taxonomies|telegram|media|all`,
resumable, berhenti total bila 429/403; tes 13/13 di
`test_cosplaytele_scraper.py`). Metadata saja — berkas foto tidak diunduh.
Hitungan final (baris = ID unik, 0 duplikat):

| Berkas | Baris | Ukuran | Catatan |
|---|---|---|---|
| `data/posts.jsonl` | **5.742/5.742** | 186 MB | semua post terbit |
| `data/categories.jsonl` | **656/656** | 420 KB | masuk git |
| `data/tags.jsonl` | **342/342** | 208 KB | masuk git |
| `data/telegram_posts.jsonl` | **3.096** | 5,7 MB | ID 1–9.563 kanal @cosplaytele2 |
| `data/media.jsonl` | **384.759** | 245 MB | dari klaim header 398.747 (lihat bawah) |
| `data/failed_items.jsonl` | 19 | 3 KB | halaman media kosong; masuk git |

Selisih media 13.988 **terjelaskan penuh, bukan kehilangan data**: semua
3.988 halaman media sudah dilewati; 340 halaman sparse mengembalikan
<100 item (item tersaring pasca-query di sisi WordPress, kekurangan
12.088 di luar sisa halaman terakhir) dan 19 halaman kosong di tengah
rentang tercatat di `failed_items.jsonl` (1.900) — 12.088 + 1.900 =
13.988 persis. Item tersaring itu tidak pernah dikembalikan API publik,
jadi 384.759 adalah maksimum yang bisa diambil.

Data besar (posts, media, telegram) diterbitkan sebagai arsip Release
`cosplaytele-data`; yang masuk git hanya kode, dokumentasi, sampel, dan
data kecil (categories, tags, failed_items).

Pelajaran operasional panen ini: fetch dari service systemd ke
cosplaytele.com selalu timeout (dari shell 1–2 detik, kode/env sama) —
panen berjalan sebagai proses `setsid nohup` dengan pengawas relaunch
3 menit; stall egress diatasi retry sabar di dalam scraper
(`fetch_resilient`, 40×, timeout 45 detik); halaman daftar WP bisa
sparse/kosong di tengah rentang sehingga deteksi selesai memakai flag
fase di state, bukan hitungan vs `x-wp-total`.

## Batas

- Hanya permukaan publik; tanpa akun, tanpa login, tanpa melewati
  autentikasi, tanpa data member.
- Permukaan terkunci hanya dicatat: halaman `membership-registration` /
  `membership-profile`, rute REST admin (settings/plugins/themes/
  users/me), dan tautan invite grup Telegram privat (`t.me/+…`) yang
  muncul di dalam konten post.
- Isi set foto tidak diunduh; yang didokumentasikan adalah metadata post
  dan pola tautannya. Sampel adalah respons API/halaman apa adanya
  termasuk URL media (aturan sampel baru user).

## Berkas

- `README.md`, `ENDPOINTS.md` — dokumentasi audit.
- `probe1.py` — probe post type + total via header REST.
- `count_sitemap.py` — hitung URL sitemap (jalur kedua; unduhan sitemap
  besar ±10 MB/berkas, jalankan dengan sabar).
- `probe2.py` — total taksonomi/media + pola unduh dari konten post.
- `probe3.py` — detail taksonomi, media, popular-posts, feed, Telegram.
- `fetch_samples.py` — pengambilan 16 sampel live ke `data/samples/`.
- `cosplaytele_scraper.py` — scraper panen penuh berfase, resumable.
- `test_cosplaytele_scraper.py` — tes scraper (13/13 lulus).
- `data/*.jsonl` — hasil panen (lihat tabel di atas; yang besar di
  Release `cosplaytele-data`, bukan git).
- `data/samples/` — 16 berkas sampel (14 JSON ber-wrapper
  `{request, status, headers, body}`, `feed_rss.xml`, `sitemap_index.xml`,
  dan `telegram_preview.json` hasil ekstraksi terstruktur pratinjau
  publik; HTML mentah Telegram ada di `data/raw/`).
- `data/raw/` — bukti mentah audit (HTML homepage, indeks REST, sitemap
  post ±57 MB, HTML Telegram). **Tidak diupload ke GitHub.**

## Menjalankan ulang

```bash
cd ~/workspace/cosplaytele-scraper
python3 probe1.py          # identitas REST + total header
python3 fetch_samples.py   # segarkan sampel (jeda ±1 detik antar request)
```

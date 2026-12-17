# Pornhub Scraper — metadata katalog publik

Audit + panen metadata publik Pornhub lewat API Webmasters resmi-publik dan sitemap.
Tanpa akun, tanpa login, tanpa data member, tanpa unduh file video.

## Hasil audit (2026-12-11, terverifikasi live)
- API Webmasters JSON tanpa auth: search, video_by_id, is_video_active, categories
  (243), tags per huruf (list=a: 473.642 tag), stars (23.341), stars_detailed,
  deleted_videos.
- Search: 30 video/halaman, halaman unik hanya sampai ±250–280 per ordering
  (di atas itu mengulang halaman terakhir) → maks ±7.800 video per ordering.
- Sitemap: 333 berkas; 304 berkas video × 15.000 URL ≈ 4,56 juta URL video;
  channels 2.087 URL. Ini jalur total katalog dua jalur: hitungan sitemap vs
  batas search yang terukur.
- Respons kadang HTML interstitial intermiten; retry berjeda memulihkan JSON.
  Belum ada 429 selama audit. Laju terukur ±1,5–2,5 dtk/request + jeda 1,2 dtk.

## Cakupan panen (pilihan user: PANEN PENUH, 2026-12-11)
Fase `pornhub_scraper.py` (resumable, state di `data/state.json`, dedupe video_id,
berhenti bersih saat 429):
1. `categories` → `data/categories.json`
2. `tags` a–z0–9 → `data/tags_<huruf>.json.gz`
3. `stars` + `stars_detailed` → `data/stars*.jsonl`
4. `videos`: **fokus cewek-only** (permintaan user 2026-12-11, menggantikan
   rencana 4 ordering umum + 243 kategori × 10 halaman) — 70 kategori dari
   daftar resmi `data/categories.json`: inti `lesbian`, `solo-female`,
   `masturbation`, `squirt`, `female-orgasm`, `fingering`, `scissoring`,
   `sapphic`, plus semua subkategori `*-lesbian` (kecuali varian
   futanari/trans). Tiap kategori dipanen dalam sampai halaman unik habis
   (halaman pendek/kosong atau pengulangan halaman terakhir terdeteksi dari
   video_id pertama), maks 280 halaman/kategori, dedupe →
   `data/videos.jsonl`. Catatan: `masturbation`/`squirt`/`fingering` adalah
   kategori resmi yang diminta user; isinya dominan cewek tapi API tidak
   menjamin 100% tanpa cowok di tiap video.
5. `sitemaps`: 333 berkas → `data/sitemaps/*.txt.gz` (semesta URL katalog)

Estimasi fase video baru: maks 70 × 280 = 19.600 request bila semua kategori
mentok (realistis jauh di bawah itu — subkategori kecil habis lebih awal dan
dedupe antar-subkategori tinggi); pada laju terukur ±2,7–3,7 dtk/request
termasuk jeda, skenario mentok ±15–20 jam khusus fase video.
Yang TIDAK termasuk: metadata per-video untuk 4,56 juta URL sitemap
(`video_by_id` satu-satu = berbulan-bulan) dan file video.

## Menjalankan ulang
```
python3 pornhub_scraper.py --phase all     # resumable, aman diulang
python3 -m unittest discover tests         # 11 tes
```
Sampel live di `data/samples/` (12 berkas; `12_stars_first100.json` dipotong
100 entri pertama dari respons penuh 23.341 agar ringan, sisanya apa adanya).
## Hasil panen final (selesai 2026-12-12, terverifikasi dari berkas data)
- Categories: 243 (`data/categories.json`, ikut di repo)
- Tags: 7.633.352 tag, 36 berkas a–z0–9 (`data/tags_*.json.gz`)
- Stars: 23.341 unik (`data/stars.jsonl`, ikut di repo);
  stars_detailed: 28.143 unik (`data/stars_detailed.jsonl`)
- Videos (fokus cewek-only, 70 kategori): 36.119 video unik dari 2.770
  halaman kategori (`data/videos.jsonl`, ±155,7 MB)
- Sitemaps: 333 berkas, total 4.868.679 URL (`data/sitemaps/*.txt.gz`;
  2 sitemap kosong: sitemap_g_vids197, sitemap_g_vids209)
- Gagal: 12 halaman videos per kategori (interstitial/403/503/504),
  tanpa 429. Total data ±227,2 MB.
Data besar diterbitkan sebagai arsip Release `pornhub-data`; repo hanya
memuat kode, dokumentasi, sampel, categories, sitemap_index, dan stars.

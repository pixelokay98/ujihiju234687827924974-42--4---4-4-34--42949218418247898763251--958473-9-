# Otakudesu

Audit permukaan publik 2026-12-09. Domain aktif terverifikasi live: **https://otakudesu.digital/** (HTTP 200, Next.js). Domain lama otakudesu.blog dan otakudesu.best menjawab 403 dari server audit, otakudesu.cloud 523; otakudesu.cl hidup tetapi WordPress dengan desain berbeda (diduga klon, tidak dipakai).

## Hasil audit
- Total katalog **3.374 judul**, cocok dua jalur: sitemap.xml memuat 3.374 URL `/anime/<slug>`, dan `/all` berpaginasi 141 halaman × 24 kartu dengan 14 kartu di halaman terakhir (140×24+14=3.374).
- Sitemap total 3.529 URL (anime 3.374, genre 87, tahun 47, type 6, status 3, root 12).
- robots.txt: Allow /, Disallow /search, /bookmarks, /random.
- Bukan WordPress (tidak ada wp-content; /wp-json/ jatuh ke halaman biasa), /api/anime 404. Aset poster di /api/assets/posters/<hash>.jpg.
- Sampel metadata live: 12 berkas JSON di `data/samples/`.

## Batas
Hanya metadata katalog publik (slug, judul, tipe, tahun, genre kartu, jumlah episode tertera). Tautan stream/download episode tidak diambil dan tidak disimpan. Tanpa melewati autentikasi, tanpa data member.

## Skrip
- `otakudesu_scraper.py` — panen metadata kartu `/all?page=N`, resumable (`data/state.json`), dedupe per slug, jeda bawaan 1,2 detik, berhenti bersih pada 429/galal jaringan, penanda `data/catalog.done`. Output `data/catalog.jsonl`.
- `test_otakudesu_scraper.py` — 2 tes lokal fake server, lulus 2026-12-09.

Jalankan ulang (setelah cakupan panen diputuskan):
```bash
python3 otakudesu_scraper.py            # penuh, ±141 halaman
python3 otakudesu_scraper.py --max-pages 5
```

## Estimasi panen metadata
Laju terukur audit ±0,9–1,8 detik/request + jeda 1,2 detik. Panen penuh 141 halaman ≈ 141 × ±2,5 detik ≈ **±6 menit**. Panen sebagian (mis. 20 halaman pertama/ongoing) ≈ ±1 menit.
Status: dokumentasi + sampel selesai 2026-12-09; tanpa panen penuh atas keputusan Akwila.

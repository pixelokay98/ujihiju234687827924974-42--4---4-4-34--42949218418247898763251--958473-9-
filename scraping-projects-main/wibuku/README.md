# Wibuku

Aplikasi Android **Wibuku - Nonton Anime** (`wibuku.app.wibuku`):
streaming anime subtitle Bahasa Indonesia, gratis, dengan download
offline, riwayat tontonan, dan notifikasi update.

## Ruang lingkup

Folder ini memetakan permukaan Wibuku mengikuti standar proyek
scraping dan audit API: hanya permukaan publik, tanpa akun, tanpa
login, tanpa melewati autentikasi, tanpa data member. Audit isi APK
1.4.9 menemukan **108 endpoint unik** di antarmuka Retrofit aplikasi
(lihat [ENDPOINTS.md](ENDPOINTS.md)) dengan base URL
`https://panel.wibuku.app/` terverifikasi live; endpoint katalognya
terkunci autentikasi `device_hash`, jadi belum ada panen katalog. Scraper yang berjalan saat ini memanen
metadata listing Google Play.

## Sumber data

- Listing: `https://play.google.com/store/apps/details?id=wibuku.app.wibuku`
- Peta permukaan publik: [ENDPOINTS.md](ENDPOINTS.md)

## Script

| File | Fungsi |
|---|---|
| `wibuku_scraper.py` | Ambil snapshot metadata listing Google Play |
| `test_wibuku_scraper.py` | Uji lokal melawan listing tiruan |

```bash
python3 wibuku_scraper.py                            # snapshot terbaru
python3 -m unittest test_wibuku_scraper -v           # tes lokal
```

Opsi lain: `--data-dir`, `--url`.

## Output

| File | Isi |
|---|---|
| `data/app.jsonl` | Satu snapshot listing per baris (judul, deskripsi, rating, jumlah rating, tanggal update, waktu ambil) |
| `data/app.done` | Penanda snapshot terakhir diambil |

Data `.jsonl` tidak di-commit (`.gitignore` root), mengikuti konvensi repo.

## Status

- Terverifikasi live 9 Des 2026: judul "Wibuku - Nonton Anime",
  rating ±4,33 dari ±353 ribu rating, terakhir diperbarui 10 Nov 2026.
- Scraper lulus uji lokal dan probe live listing.
- Audit APK 9 Des 2026: 108 endpoint unik terpetakan dari kode
  (anime 6, clan 35, friend 16, user 16, chat 14, lainnya 21);
  base URL panel.wibuku.app terverifikasi live, katalog terkunci
  autentikasi, sampel respons di data/samples/.
- Katalog/stream: belum dipanen; cakupan panen menunggu keputusan user
  setelah audit.

# Peta permukaan publik Otakudesu

Base: https://otakudesu.digital — dicek live 2026-12-09. Tanpa autentikasi untuk semua halaman di bawah. Tautan stream/download tidak dicatat isinya.

## Terverifikasi live (HTTP 200)
| Metode | Path | Isi |
|---|---|---|
| GET | `/` | Beranda, kartu anime, genre, tahun |
| GET | `/all`, `/all?page=N` | Semua anime, 24 kartu/halaman, 141 halaman |
| GET | `/status/ongoing`, `/status/tamat` | Katalog per status |
| GET | `/genre/<slug>` | Katalog per genre (87 genre di sitemap) |
| GET | `/tahun/<yyyy>`, `/type/tv`, `/type/movie` | Filter tahun/tipe |
| GET | `/trending`, `/newest`, `/updated` | Daftar urutan |
| GET | `/search` | Pencarian/filter (Disallow di robots.txt, tidak dipanen) |
| GET | `/anime/<slug>` | Detail anime: metadata + daftar episode (pola URL saja) |
| GET | `/about`, `/contact`, `/copyright`, `/legal`, `/privacy-policy`, `/terms-of-service`, `/premium` | Halaman statis |
| GET | `/robots.txt`, `/sitemap.xml` | 3.529 URL; 3.374 di antaranya /anime/ |
| GET | `/api/assets/posters/<hash>.jpg` | Aset poster (ditemukan di HTML) |

Kartu katalog (`article.anime-card[data-anime]`) memuat slug, judul, tipe, tahun, genre, jumlah episode tertera — inilah yang dipanen scraper.

## Ditemukan di halaman, tidak diuji/dipakai
- Login/Daftar, Bookmark (`/bookmarks`, Disallow), Random (`/random`, Disallow) — permukaan akun, di luar batas.
- Host unduhan terpisah terlihat di halaman detail — tidak dicatat tautannya, sesuai batas tanpa stream/download.
- `/api/anime` → 404; tidak ada API JSON publik atau WordPress REST yang ditemukan.

## Domain lain yang dicek 2026-12-09
otakudesu.blog 403, otakudesu.best 403, otakudesu.cloud 523, otakudesu.watch/.my/.hair tidak terjangkau, otakudesu.cl 200 (WordPress, desain berbeda, diduga klon).

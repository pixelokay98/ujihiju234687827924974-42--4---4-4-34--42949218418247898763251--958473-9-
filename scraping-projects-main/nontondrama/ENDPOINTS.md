# Peta permukaan publik NontonDrama

Base: https://tv1.nontondrama.vip — dicek 2026-12-11. Beranda dan katalog
terverifikasi dari indeks pencarian (crawl 2026-12-09 s.d. 2026-12-07);
akses live dari server audit terblokir Cloudflare ("Your request was
blocked."), jadi pola yang belum terlihat langsung ditandai belum
terverifikasi dan tidak ditebak. Tautan stream/download tidak dicatat isinya.

## Terverifikasi dari indeks pencarian
| Metode | Path | Isi |
|---|---|---|
| GET | `/` | Beranda: Terbaru, Series West, Series Asian, Terpopuler, Rekomendasi, filter tahun |
| GET | `/year/<yyyy>` | Katalog per tahun, ±24 kartu/halaman; 2025 = 34 halaman |
| GET | `/<slug>-<yyyy>` | Detail judul, mis. `/the-judge-from-hell-2024`: tanggal rilis, kategori, status, rating, pengguna, episode terbaru, genre, sinopsis, trailer, series terkait |
| GET | `https://www.youtube.com/embed/<id>` | Trailer tertanam di halaman detail |
| GET | `/robots.txt` | Terverifikasi live 2026-12-11 (lihat bawah) |
| GET | `/sitemap.xml` | Tercantum di robots.txt; isi belum diambil (terblokir live) |

Kartu katalog memuat rating, tahun, jumlah episode (`EPS <n>`) atau durasi
film (`HD hh:mm`), season (`S.<n>`), genre, judul — inilah yang dipanen scraper.

## Belum terverifikasi (terblokir live dari server audit)
- Pola pagination katalog: kandidat `?page=N`, `/page/N`, `?halaman=N`.
  Scraper mencoba ketiganya berurutan dan hanya memakai pola yang terbukti
  mengembalikan judul baru.
- URL menu kategori (Series West/Asian, Terpopuler), genre, negara.
- Form pencarian: action/method/parameter belum terlihat.
- API JSON/XHR: belum ditemukan; halaman yang terindeks berbentuk HTML.
  Belum bisa dipastikan tidak ada API di baliknya.
- Host poster: belum tercatat (og:image diambil apa adanya oleh scraper).

## robots.txt (live, 2026-12-11)
- Blok Cloudflare Managed: `User-agent: *` dengan
  `Content-Signal: search=yes,ai-train=no,use=reference` dan `Allow: /`;
  banyak crawler AI/pelatihan diberi `Disallow: /` (GPTBot, ClaudeBot,
  CCBot, meta-externalagent, dll.), termasuk kelompok AI Agents
  (ChatGPT-User, Claude-User, Perplexity-User, dll.).
- Penutup: `User-agent: *`, `Disallow:` kosong,
  `Sitemap: https://tv1.nontondrama.vip/sitemap.xml`.
- Scraper mengecek robots.txt dengan user-agent-nya sendiri dan berhenti
  bila path dilarang; user-agent scraper bukan crawler AI yang terdaftar.

## Jalur verifikasi yang sudah dicoba (2026-12-11)
- Subdomain alternatif `tv.nontondrama.vip`: `/year/2025` dan `/sitemap.xml`
  sama-sama dialihkan ke `tv1.nontondrama.vip` lalu terblokir Cloudflare
  ("Your request was blocked." / "Attention Required! | Cloudflare").
- Wayback Machine CDX (`url=tv1.nontondrama.vip/*`): 0 URL terarsip,
  tidak ada pola yang bisa dikelompokkan dari arsip.
- Indeks pencarian: hanya beranda, `/year/<yyyy>`, dan detail
  `/<slug>-<yyyy>` yang terindeks; pola lain tidak ditemukan.
- Kesimpulan sementara: verifikasi pagination/menu/pencarian/API menunggu
  jaringan yang tidak terblokir (mis. jaringan pemilik repo) atau
  whitelist pemilik situs. Script sudah adaptif untuk pagination.

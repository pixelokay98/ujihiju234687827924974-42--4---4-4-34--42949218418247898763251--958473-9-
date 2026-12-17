# BacaGratis Scraper — Dump Penuh bacagratis.com

Dump publik lengkap situs **BacaGratis** (https://bacagratis.com) —
perpustakaan ebook Indonesia berbasis Supabase (frontend SPA React di
bacagratis.com, API di api.bacagratis.com). Peta endpoint lengkap ada di
[ENDPOINTS.md](ENDPOINTS.md); dokumen ini ringkasan proyek + cara
menjalankan ulang.

## Hasil dump (2026-12-08)

Metadata — selesai, terverifikasi dua jalur (REST `Content-Range` dan
`sitemap.xml` frontend, angkanya cocok persis):

| Data | Total | File |
|---|---|---|
| Ebook (metadata lengkap) | **1.353** | `data/ebooks.jsonl` |
| Post blog (konten HTML penuh) | **55** | `data/blog_posts.jsonl` |
| Kategori | **27** | `data/categories.json` |
| Rating ebook (sesi anonim) | **6.409** | `data/ebook_ratings.jsonl` |
| Settings situs | 15 | `data/settings.json` |
| Paket premium (plans) | 3 | `data/plans.json` |
| Pengumuman | 1 | `data/announcements.json` |
| Leaderboard pembaca (RPC) | 20 baris | `data/leaderboard.json` |
| Komentar publik per ebook | via RPC | `data/comments.jsonl` (dari `dump_comments.py`) |
| Isi buku (PDF utuh) | 1.353 target | `data/pdfs/<slug>.pdf` + `data/pdf_manifest.jsonl` |

Arsip pendukung di `data/`: `sitemap.xml` (1.444 URL),
`fallback_ebooks.json`, `fallback_categories.json`,
`fallback_blog-posts.json`, `fallback_settings.json` (salinan fallback
statis milik frontend sendiri), `sample_ebook.json`.

Isi buku disajikan publik: semua 1.353 ebook yang terlihat anon berstatus
free + allow_download, dan edge function `proxy-pdf` mengembalikan PDF
utuh tanpa login. Dump PDF berjalan sekuensial sopan dan resume-safe;
progres terakhir selalu bisa dibaca di `dump_pdfs.log` dan
`data/pdf_manifest.jsonl`.

## Yang TIDAK bisa diambil tanpa login (by design, terdokumentasi)

- Koleksi/rak member (`premium_wishlists`, `premium_wishlist_albums`),
  pesanan (`premium_orders`), perangkat premium (`premium_devices`) —
  RLS: anon dapat 200 tapi 0 baris.
- `ebook_comments`, `reader_profiles`, `reader_follows`,
  `reader_monthly_stats`, `premium_referrals` — grant anon ditolak
  (42501); komentar & profil publik tetap bisa dibaca lewat RPC
  `community_ebook_comments` / `community_get_profile` (sudah dipakai).
- RPC admin & finance — 401 permission denied untuk anon.
- Login user situs ini unik: **bukan password**, melainkan email
  pembelian premium yang diverifikasi server (Midtrans) lalu ditukar
  sesi magiclink. Detail lengkap + kredensial/sesi apa yang dibutuhkan
  ada di ENDPOINTS.md §5. Proyek ini tidak membuat akun dan tidak
  mencoba login.

## Skrip

| Skrip | Fungsi |
|---|---|
| `dump_metadata.py` | Semua tabel publik + leaderboard RPC → `data/*.json(l)`. Resume-safe (dedupe by id). |
| `dump_pdfs.py` | PDF setiap ebook via `proxy-pdf` → `data/pdfs/`. Resume-safe via manifest; lewati yang sudah utuh. |
| `dump_comments.py` | Komentar publik semua ebook via RPC → `data/comments.jsonl`. Resume-safe via `data/comments_checked.json`. |
| `probe2.py`, `probe3.py` | Skrip audit/probe tahap awal (OpenAPI, tabel auth-gated, RPC, edge function, CDN). |

Jalankan:

```bash
cd ~/workspace/bacagratis-scraper
python3 dump_metadata.py     # metadata (±5 menit)
python3 dump_pdfs.py         # PDF (lama; aman di-interupsi & dilanjutkan)
python3 dump_comments.py     # komentar (setelah ebooks.jsonl ada)
```

Semua skrip: sekuensial, jeda kecil antar request, header
`apikey`/`Authorization` memakai publishable key publik dari bundle JS
frontend, dan **berhenti total bila kena HTTP 429**.

## Struktur folder

```
bacagratis-scraper/
├── README.md, ENDPOINTS.md
├── dump_metadata.py, dump_pdfs.py, dump_comments.py
├── probe2.py, probe3.py, probe3_out.json
├── home.html                # hasil recon awal
├── assets/                  # 52 file bundle JS frontend (sumber audit)
└── data/                    # semua hasil dump (lihat tabel di atas)
    └── pdfs/                # PDF per ebook
```

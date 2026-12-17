# Pornhub — Peta Endpoint Publik (audit 2026-12-11)

Batas: hanya permukaan publik, tanpa akun/login/data member, tanpa unduh file video.
Semua endpoint di bawah terverifikasi live dari server ini kecuali ditandai sebaliknya.
Catatan perilaku: respons kadang berupa halaman HTML interstitial (200, bukan JSON) secara
intermiten; retry dengan jeda mengembalikan JSON. Belum pernah kena 429 selama audit.

## API Webmasters (JSON, tanpa auth)

Base: `https://www.pornhub.com/webmasters/`

| Endpoint | Parameter | Respons | Status |
|---|---|---|---|
| `GET /search` | `search`, `page`, `category`, `tags[]`, `stars[]`, `ordering` (featured/newest/mostviewed/rating), `period` (weekly/monthly/yearly/alltime), `thumbsize` | `{videos:[...30 item]}` | ✅ live |
| `GET /video_by_id` | `id` (viewkey), `thumbsize` | `{video:{...}}` | ✅ live |
| `GET /is_video_active` | `id` | `{active:{video_id,is_active}}` | ✅ live |
| `GET /categories` | — | `{categories:[{id,category}]}` — 243 kategori | ✅ live |
| `GET /tags` | `list=<huruf>` (wajib; tanpa list → error 3002) | `{tagsCount,tags:[...]}` — list=a saja 473.642 tag | ✅ live |
| `GET /stars` | — | `{stars:[{star:{star_name}}]}` — 23.341 nama | ✅ live |
| `GET /stars_detailed` | — | `{stars:[{star:{star_name,star_thumb,star_url,gender,videos_count_all}}]}` | ✅ live (respons besar, ±11 dtk; kadang HTML interstitial) |
| `GET /deleted_videos` | `page` | `{videos:[{vkey,deleted_on}]}` | ✅ live |
| `GET /video_embed_code` | `id` | HTML halaman (bukan JSON embed) dari server ini | ⚠️ teruji, hasil HTML |

Field video: `duration, views, video_id, rating, ratings, title, url, default_thumb,
thumb, publish_date, thumbs[], tags[], pornstars[], categories[], segment`.

### Batas paging search (terukur)
- 30 video per halaman, tidak ada field total.
- Halaman unik sampai kisaran 250–280; halaman ≥280 mengulang halaman terakhir
  (video pertama sama di page 280/300/500/1000). Jadi satu ordering maks ±7.800 video.
- Katalog penuh (jutaan) tidak bisa dipanen metadata-nya lewat search; jalur katalog
  lengkap adalah sitemap (URL saja) + `video_by_id` per video (tidak praktis untuk jutaan).

## Sitemap (katalog URL publik)

`GET /sitemaps.xml` → 333 berkas sitemap (✅ live):
- `sitemap_g_vids1..304.xml` — video umum, 15.000 URL/berkas (terukur di vids1) → ±4,56 juta URL video
- `sitemap_g_shorties1..9.xml`, `sitemap_playlists1..8.xml`, `sitemap_models1..7.xml`
- `sitemap_channels.xml` — 2.087 channel (terukur), `sitemap_pornstars.xml`,
  `sitemap_tags.xml`, `sitemap_core.xml`, `sitemap_lang.xml`

## Permukaan terkunci / tidak disentuh
- Login/member, upload, komentar member, pesan: dicatat saja, tidak diuji.
- File video/stream: tidak diunduh sesuai batas proyek.
- `robots.txt` publik dan dibaca; sitemap dirujuk dari sana.

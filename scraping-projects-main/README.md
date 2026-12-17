# scraping-projects

Kumpulan proyek web scraping — satu folder per situs/proyek. Setiap proyek berisi
kode scraper (Python, resumable), README berisi peta endpoint/API dan status, serta
data hasil dalam ukuran kecil. Data besar (JSONL ratusan MB) tidak masuk git;
data tersebut diterbitkan sebagai arsip di GitHub Releases per proyek.

## Proyek

| Folder | Situs | Status |
|---|---|---|
| `komiku/` | komiku.org | Selesai 2026-12-03 |
| `shinigami/` | s1.shinigami.mx (api.shinigami.io) | Selesai 2026-12-03 |
| `westmanga/` | v1.westmanga.my / v1.westmanga.top | Ditutup 2026-12-04 — apa adanya (proxy habis): detail 6.995/6.995, halaman 78.527/329.882 |
| `elevenlabs/` | api.elevenlabs.io | Selesai 2026-12-04 — audit API (583 operasi) + TTS via API key |
| `doujindesu/` | doujin.desu.xxx | Selesai 2026-12-04 — 10.770 judul, 55.600 chapter, komentar + reaksi tuntas |
| `reddit/` | arctic-shift.photon-reddit.com (+ API resmi) | Pemetaan selesai 2026-12-05 — 209 rute resmi, 20 endpoint Arctic Shift, permukaan sesi; panen dihentikan atas keputusan user (parsial 23.804 post tersimpan lokal) |
| `nhentai/` | nhentai.net/api/v2 | Selesai 2026-12-05 — audit API v2 (143 operasi, katalog 666.323 gallery, semua baca terbuka tanpa auth) + panduan pakai; tanpa panen massal |
| `hitomi/` | ltn.gold-usergeneratedcontent.net | Selesai 2026-12-05 — audit permukaan data (nozomi int32 BE, gallery .js, algoritma gambar gg.js terbukti); katalog 1.253.270 gallery; host data lama *.hitomi.la mati |
| `bilibili/` | api.bilibili.com | Selesai 2026-12-05 — audit API web: WBI terbukti (wbi.py), search/popular/ranking/komentar/danmaku/bangumi terbuka; view 412 risk-control per-IP, space -352 |
| `nekopoi/` | nekopoi.care/wp-json | Selesai 2026-12-05 — audit WP REST + API kustom plugin (9.558 post, seri via /series, stream playmogo, unduh 5 host × 4 resolusi) + panduan pakai |
| `javsubid/` | javsubid.asia/wp-json/themevideo/v1 | Selesai 2026-12-05 — audit API tema (6.077 video = kode JAV, aktris 1.943, studio 275; stream mycloudz/streamtape/lulustream) + panduan pakai |
| `javhdporn/` | javhdporn.net (HTML via browser) | Selesai 2026-12-05 — audit terhalang Cloudflare Managed Challenge dari server; struktur situs terpeta via jalur browser (kategori, taksonomi, search); total katalog & host media belum terbukti |
| `anilist/` | graphql.anilist.co | Scraper siap 2026-12-09 — metadata anime+manga via GraphQL (resumable, dedupe per id); panen dari server Muse ditolak 403, belum ada data |
| `musicbrainz/` | musicbrainz.org/ws/2 | Dokumentasi + sampel selesai 2026-12-09 — metadata musik via WS/2 (resumable, dedupe per MBID, jeda 1,1 dtk); terverifikasi live; tanpa panen penuh (keputusan user), 16 file sampel per entitas di `data/samples/` |
| `bacagratis/` | bacagratis.com (api.bacagratis.com) | Audit selesai, dump berjalan — endpoint terpetakan penuh dari bundle frontend (Supabase self-hosted); metadata tuntas (1.353 ebook, 55 blog, 27 kategori, 6.409 rating); unduhan PDF hampir tuntas, komentar menyusul |
| `animelovers/` | com.aniverseid.animelovers (apps.animekita.org) | Selesai 2026-12-10 — APK Flutter dibedah, 11 endpoint katalog PHP publik terverifikasi; katalog + detail 4.818/4.818 tuntas; data besar di Release `animelovers-data` |
| `wibuku/` | panel.wibuku.app + play.google.com (wibuku.app.wibuku) | Audit APK 2026-12-09 — 108 endpoint unik terpetakan dari kode 1.4.9, base URL terverifikasi live, katalog terkunci autentikasi device_hash; scraper metadata listing Play |
| `otakudesu/` | otakudesu.digital | Dokumentasi + sampel selesai 2026-12-09 — katalog 3.374 judul terverifikasi dua jalur (sitemap + /all 141 halaman), tanpa API JSON publik; scraper metadata kartu katalog resumable, 12 sampel; tanpa panen penuh (keputusan user) |
| `omnifyanime/` | anime.omnifylabs.sbs | Audit 2026-12-09 — root v1.5.0 memuat 41 entri endpoint anime+komik; API key Akwila terverifikasi live (41/41 entri endpoint tersampel 200, katalog 4.865 judul, limit 80/jendela), sampel data tersanitasi; dokumentasi+sampel saja, tanpa panen penuh |
| `coomer/` | coomer.st | Audit 2026-12-09 — 60 operasi terpetakan dari bundle frontend + OpenAPI tertanam, 19 endpoint publik terverifikasi live, katalog 220.004 kreator (onlyfans/fansly/candfans); metadata saja tanpa media, dokumentasi+sampel, tanpa panen |
| `mangadex/` | api.mangadex.org | Dokumentasi + sampel selesai 2026-12-05 — 113 operasi API resmi terpetakan, sampel live apa adanya |
| `roblox/` | apis.roblox.com | Dokumentasi selesai 2026-12-05 — 608 rute, 31 layanan terpetakan; sampel publik apa adanya |
| `clashofclans/` | api.clashofclans.com | Dokumentasi selesai 2026-12-05 — 35 rute API resmi; sampel live terblokir whitelist IP Supercell |
| `spotify/` | api.spotify.com + permukaan web | Ditutup 2026-12-03 — audit API + sampel; chart terblokir |
| `ytmusic/` | music.youtube.com | Ditutup 2026-12-03 — audit permukaan; audio terblokir poToken/BotGuard |
| `getcontact/` | getcontact.com | Klien terbukti live 2026-12-05 — lookup nomor sendiri (display name + tag); kredensial sesi tidak masuk repo |
| `cosplaytele/` | cosplaytele.com + t.me/s/cosplaytele2 | Selesai 2026-12-11 — audit WP REST (250 rute) + panen penuh metadata: 5.742 post, 656 kategori, 342 tag, 3.096 post Telegram, 384.759 media (dari klaim 398.747; selisih 13.988 = halaman sparse/kosong pasca-query, tercatat di failed_items.jsonl); data besar di Release `cosplaytele-data` |
| `nontondrama/` | tv1.nontondrama.vip | Dokumentasi + scraper metadata selesai 2026-12-11 — katalog per tahun (2025: 34 halaman), detail judul + episode terbaru; akses live dari server audit terblokir Cloudflare, verifikasi via indeks pencarian + robots.txt live; tanpa stream/download, tanpa panen penuh |
| `hot51/` | com.sagadsg.user.mady501857 (api.apidsh.com) | Dokumentasi audit saja 2026-12-11 — audit statis APK mod HOT51 PRO 1.1.599: 199 kandidat path API, 21 berpenanda /public/, 0 endpoint katalog publik terverifikasi (gateway menolak request anonim, bukti sampel HTTP 488/errorCode 406); tanpa scraper/panen, ditutup karena jalan lanjut melanggar batas autentikasi |

| `pornhub/` | pornhub.com (API Webmasters + sitemap) | Selesai 2026-12-12 — panen metadata publik penuh: 243 kategori, 7.633.352 tag, 23.341 star (+28.143 detailed), 36.119 video unik fokus cewek-only (70 kategori), sitemap 333 berkas/4.868.679 URL; tanpa login, tanpa unduh video; data besar di Release `pornhub-data` |

## Konvensi

- Setiap scraper bersifat resumable: progres dicatat di file `.done`, aman dihentikan dan dilanjutkan.
- Kredensial (token sesi, cookie, kata sandi proxy) tidak pernah ditulis ke repo —
  selalu dibaca dari stdin atau environment variable.
- Data member (bookmark, notifikasi, riwayat akun) adalah data pemilik akun sendiri.

## Rilis data

Arsip data lengkap per proyek ada di tab Releases:
`komiku-data`, `shinigami-data`, `westmanga-data`, `doujindesu-data`,
`coomer-data`, `animelovers-data`, `cosplaytele-data`, `pornhub-data`.

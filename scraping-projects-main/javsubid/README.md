# JavSubID — Audit Permukaan Data

Audit dilakukan 2026-12-05 dari lingkungan server ini, tanpa akun/cookie.
Peta teknis lengkap ada di `SURFACE.md`; berkas ini ringkasan + panduan
pakainya.

## Ringkasan verdict

JavSubID (javsubid.asia, streaming/download JAV Subtitle Indonesia) adalah
WordPress yang isinya praktis **tidak** berada di WP REST:
`content.rendered` post hanya berisi paragraf sinopsis (kadang kosong).
Seluruh data video hidup di **API kustom tema `themevideo/v1`** —
terstruktur penuh, tanpa parsing HTML sama sekali:

Base: `https://javsubid.asia/wp-json/themevideo/v1` — semua GET,
tanpa auth, selalu 200.

## Angka katalog (dari /stats, terverifikasi)

- **Video: 6.077** — modelnya 1 post = 1 video = 1 kode JAV
  (tidak ada seri/episode; pencarian kode spesifik selalu 1 hasil)
- Aktris 1.943 (endpoint `/actresses` mengembalikan 1.869 dalam satu
  panggilan), studio 275, label/prefix 2.120, tags 3.858–3.869
- Kategori WP hanya 4: Sub Indo 3.401, Reduce Mosaic 2.346, Raw 329,
  Uncategorized 1 (jumlahnya persis 6.077)
- WP standar: posts 6.077, pages 13, media 6.366, komentar total 3

## Endpoint API kustom (17 route, terverifikasi)

- `/stats` — total video/aktris/studio/label dalam satu panggilan
- `/videos` — daftar video; `per_page=100` teruji → 61 halaman
- `/video/{id}` — juga menerima **slug dan kode JAV**
  (mis. `/video/IPZZ-993`)
- `/latest`, `/popular`, `/random`
- `/search?q=` — parameternya `q` (`keyword=` → 400 missing_keyword)
- `/genres` + `/genre/{slug}`
- `/actresses` (satu panggilan penuh), `/actress/{slug}`
- `/studios`, `/labels`, `/tags`

Item video memuat: code, label (prefix), release_date, duration,
views, genres, keywords, actresses, studios, series_list, streams,
downloads, trailer, poster. Detail menambah synopsis, screenshots,
gallery, related.

## Streaming, unduh, gambar

- Stream embed (bukan direct, bukan HLS): `mycloudz.cc/v/`,
  `streamtape.net/e/`, `lulustream.fit/e/`
- Unduh: host yang sama (streamtape `/v/`, mycloudz `/d/`,
  lulustream `/e/`), dibungkus `javsubid.asia/safelink/{slug}`
- Trailer: HLS DMM/Fanza lewat proxy tema
  (`/wp-content/themes/themevideo/inc/trailer-proxy.php`)
- Poster: `javdatabase.com/covers`; screenshot: `pics.dmm.co.jp`

## Mirror (teramati, bukan target)

`javsubid.bar` — wp-json 401. `javsubidn.tv` — wp-json 200 tapi bernama
"JAV SUB INDO" dan **tanpa** themevideo; hanya `.asia` yang punya API ini.

## Panduan Pakai Cepat (untuk proyek berikutnya)

1. **Sensus katalog** — `/videos?per_page=100` (61 halaman) atau
   gabungkan `/stats` untuk angka kontrolnya. Tidak perlu WP REST.
2. **Detail video** — `/video/{kode}` langsung dengan kode JAV-nya;
   semua field penting sudah terstruktur (termasuk streams/downloads).
3. **Jelajah taksonomi** — `/actresses`, `/studios`, `/labels`,
   `/genres`, `/tags` masing-masing satu/dua panggilan penuh.
4. **Jangan** mengandalkan `content.rendered` WP — di situs ini isinya
   hanya sinopsis. WP REST hanya berguna untuk media & pencarian kasar.
5. **Etika** — jeda ±1 detik; API ini murah disajikan tapi tetap sopan.

## Sample

28 berkas di `data/samples/`: indeks WP, stats, daftar + detail video
(termasuk lookup per kode), taksonomi lengkap API kustom, sample WP
standar, dan bukti endpoint tertutup.

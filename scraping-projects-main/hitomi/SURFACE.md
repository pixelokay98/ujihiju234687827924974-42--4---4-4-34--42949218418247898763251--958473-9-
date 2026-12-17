# SURFACE.md — Peta Permukaan hitomi.la (audit sisi-server, 2026-12-05)

Semua klaim ditandai: **[SERVER]** terbukti langsung dari lingkungan server ini,
**[JS]** dari analisis kode JavaScript resmi situs, **[BELUM]** belum terverifikasi.

## Temuan utama

Situs produksi **sudah bermigrasi dari `ltn.hitomi.la` ke
`ltn.gold-usergeneratedcontent.net`** sebagai host data. Di `common.js`:

```js
const domain2 = 'gold-usergeneratedcontent.net';
var domain = (/^dev\./.test(document.location.hostname.toString())
  ? 'dev.hitomi.la' : 'ltn.'+domain2);
```

Seluruh aset (JS/CSS), `gg.js`, berkas `.nozomi`, dan data gallery dirujuk ke
host `gold-usergeneratedcontent.net` itu — dan host tersebut **menjawab normal
dari server ini**. Yang terblokir dari lingkungan ini hanyalah subdomain data
lama di bawah `*.hitomi.la` (lihat verdict blokir di bawah). Komentar di
`search.js` masih menulis `ltn.hitomi.la/...`, tetapi kode yang berjalan
memakai variabel `domain` di atas. **[JS + SERVER]**

## Peta host

| Host | Peran | Dari server ini |
|---|---|---|
| `hitomi.la` (www) | Shell HTML SPA (index, gallery, reader) | **200** — index 5.092 B, reader 5.349 B, gallery 5.790 B. TIDAK menyajikan data: `/gg.js` → 404, `/galleries/1.json` → 404, `/favicon.ico` → 404 **[SERVER]** |
| `ltn.gold-usergeneratedcontent.net` | Host data aktif: aset JS/CSS, gg.js, nozomi, gallery JS, indeks versi | **Menjawab penuh** (detail di bawah) **[SERVER]** |
| `w1/w2.gold-usergeneratedcontent.net` | Gambar ukuran penuh (webp) | w2 terbukti 200 untuk gambar nyata (229.548 B, image/webp); root w1 → 404 (host hidup) **[SERVER]** |
| `a.gold-usergeneratedcontent.net` | Host dasar gambar sebelum penulisan-ulang subdomain | Root → 404 (host hidup) **[SERVER]** |
| `atn/btn.gold-usergeneratedcontent.net` | Thumbnail (skema `tn`) | Dua varian path tn yang dicoba → 404; path persis thumbnail **belum terverifikasi** **[SERVER]** |
| `ltn.hitomi.la` | Host data lama (masih dirujuk komentar JS & kebiasaan lama) | **Terblokir** — lihat bukti teknis **[SERVER]** |
| `tn/a/b/aa/ba.hitomi.la` | Subdomain gambar skema lama | **Terblokir** — semuanya curl (52) Empty reply from server, root maupun /favicon.ico **[SERVER]** |
| `tagindex.hitomi.la` | Indeks saran pencarian + statistik tag | **Menjawab sebagian**: HEAD `/` → 403, tetapi GET `/global.json` → **200** (JSON statistik tag) **[SERVER]** |
| `master.hitomi.la` | Penghitung/ads (`hitomic()`, `/pc/{id}`) | Hanya dari JS; tidak diuji **[JS]** |
| `nozomi.la` | Tautan "nozomiurl" di footer | HEAD `/` → 200; isi tidak diambil **[SERVER]** |

## Yang disajikan `ltn.gold-usergeneratedcontent.net` (semua [SERVER])

- Semua aset halaman: `common.js` (14.831 B), `gg.js` (21.471 B),
  `galleryblock.js`, `paging.js`, `search.js`, `searchlib.js`, `reader.js`,
  CSS, logo — HTTP 200.
- Nozomi: `GET /index-all.nozomi` dengan `Range: bytes=0-99` → **206**,
  content-type `application/x-nozomi`; varian terkompresi `/n/index-all.nozomi`
  juga 206.
- Data gallery: `GET /galleries/4380522.js` → **200** (1.535 B).
- Versi indeks: `/galleriesindex/version` → 200 (`1796453434`),
  `/languagesindex/version` → 200, `/nozomiurlindex/version` → 200;
  `/tagindex/version` → 404 (versi tagindex tinggal di host tagindex).
- TIDAK disajikan di host ini: `/galleryblock/{id}.html` → 404 (nginx/1.31.10)
  dan `/galleries/{id}.json` → 404 — padahal `galleryblock.js` merujuk
  fragmen `galleryblock/{id}.html` dari `domain` yang sama. Kemungkinan
  fragmen itu hanya ada di `ltn.hitomi.la` (terblokir) atau jalurnya sudah
  berganti; dari server tidak bisa dibuktikan. **[SERVER vs JS — discrepansi dicatat apa adanya]**

## Format nozomi — [SERVER + JS, konsisten]

- Berkas `.nozomi` polos = deretan **int32 big-endian** berisi gallery ID,
  tanpa header. Bukti langsung: 100 byte pertama `index-all.nozomi`
  ter-decode bersih menjadi `4380522, 4380516, 4380515, 4380514, …`
  (menurun = gallery terbaru dulu). Kode membacanya persis sama:
  `view.getInt32(i*4, false /* big-endian */)` (`galleryblock.js`,
  `search.js::get_galleryids_from_nozomi`).
- Klien mengambilnya per halaman dengan **Range request**: 25 gallery/halaman
  × 4 byte; total item dibaca dari header `Content-Range` ÷ 4
  (`galleryblock.js`).
- Pola alamat (dari `nozomi_address_from_state` di `search.js` dan
  `galleryblock.js`; awalan terkompresi `n/` dari
  `compressed_nozomi_prefix = 'n'` di `searchlib.js`):
  - `//{domain}/{tag}-{language}.nozomi`
  - `//{domain}/{area}/{tag}-{language}.nozomi` (area: tag, artist, series,
    character, group, male, female, language, type, …)
  - `//{domain}/n/popular/{orderbykey}-{language}.nozomi`,
    `//{domain}/n/{area}/popular/{key}/{tag}-{language}.nozomi`
- Berkas indeks pencarian berbeda dari nozomi polos: ada **header int32 BE =
  jumlah id**, diikuti id-id int32 BE (`search.js` ±baris 506–522, untuk node
  indeks `.data`). Indeks tag/galleries adalah struktur B-tree
  (`max_node_size = 464`, `B = 16` di `searchlib.js`); kunci istilah =
  4 byte pertama SHA-256 istilah (`hash_term`), node di
  `{domain}/galleriesindex/galleries.{versi}.index` / `.data`,
  `tagindex/…`, `languagesindex/…`, `nozomiurlindex/…`.
- Saran pencarian (autocomplete) diambil dari host tagindex:
  `//tagindex.hitomi.la/{field}/{huruf}/{huruf}/….json` **[JS]**;
  `GET //tagindex.hitomi.la/global.json` terbukti 200 berisi statistik
  `[istilah, jumlah, namespace]` — contoh: `["doujinshi",707008,"type"]`,
  `["japanese",577870,"language"]`. **[SERVER]**

## Data gallery — [SERVER]

`GET //{domain}/galleries/{id}.js` mengembalikan skrip
`var galleryinfo = {…}` (bukan JSON polos — pola `.json` lama 404).
Isi sample 4380522: `date`, `type` ("imageset"), `language`,
`language_localname`, `title`, `japanese_title`, `galleryurl`,
`files[]` = `{hash (64 hex), name ("1.webp"), width, height, hasavif}`,
`artists[]`, `characters[]`, `parodys[]`, `groups[]` (tiapnya `{nama, url}`),
`related[]` (daftar id), `scene_indexes`, `video`. `reader.js` memuatnya via
`$.getScript('//'+domain+'/galleries/'+galleryid+'.js')`.

## Algoritma URL gambar (gg.js) — [JS + terbukti ujung-ke-ujung di SERVER]

`gg.js` (versi terbaca saat audit; `gg.b = '1796454001/'`):

- `gg.s(hash)`: ambil 3 hex terakhir hash `/(..)(.)$/`, tukar posisi →
  `parseInt(m[2]+m[1], 16)` desimal.
- `gg.m(g)`: tabel switch raksasa atas `g` (nilai dari 3 hex ekor hash yang
  sama) → 0 atau 1; memilih cabang subdomain.
- `full_path_from_hash(hash) = gg.b + gg.s(hash) + '/' + hash`
  (`common.js`).
- `subdomain_from_url(url, base, dir)`: untuk dir `webp` host menjadi
  `w{1+gg.m(g)}`, untuk `avif` `a{1+gg.m(g)}`; dengan base (mis. `tn`)
  menjadi `{a|b}{base}` sesuai `gg.m(g)`. Semua di domain
  `gold-usergeneratedcontent.net`; `url_from_url()` menulis ulang host
  `*.hitomi.la`/`*.gold-usergeneratedcontent.net` lama ke skema ini.
- Bukti ujung-ke-ujung: file pertama gallery 4380522,
  hash `ec2cfb52…f6ca52c` → g=3154, `gg.m(g)=1` →
  `https://w2.gold-usergeneratedcontent.net/1796454001/3154/ec2cfb52….webp`
  → **HTTP 200, 229.548 byte, image/webp** dari server ini (dihitung dengan
  skrip `compute_gg.js` yang mengevaluasi `gg.js` asli).
- Thumbnail: skema `tn` (`real_full_path_from_hash` = `{hex1}/{hex2}/{hash}`)
  dicoba pada host `btn.gold-usergeneratedcontent.net` dengan dua varian
  path — keduanya 404. Path thumbnail persis **belum terverifikasi** dari
  server. **[BELUM]**

## Pola URL halaman (www, hitomi.la)

- Gallery: `/{type}/{slug}-{language}-{id}.html` — contoh terbukti 200:
  `/imageset/hako-privaty-english-4380522.html` (dari field `galleryurl`).
  **[SERVER]**
- Reader: `/reader/{id}.html` → 200, memuat `reader.js`. **[SERVER]**
- Listing: `/{area}/{tag}-{language}.html` dan variannya; konstanta
  `separator='-'`, `extension='.html'` (`searchlib.js`); contoh dari HTML/JS:
  `/alltags-a.html`, `/allartists-a.html`, `/allseries-a.html`,
  `/allcharacters-a.html`, `/index-{language}.html`,
  `/tag/female:{tag}-all.html`, `/date/published-all.html`. **[JS/HTML]**
- Halaman www hanyalah shell: daftar gallery diisi klien dari nozomi +
  fragmen galleryblock; tidak ada daftar gallery di HTML statis. **[SERVER]**

## Struktur SPA (ringkas)

HTML tipis (dimuat dari www) → JS dari host ltn-gold: `common.js`
(domain, gg, konstruksi URL), `gg.js` (tabel subdomain), `galleryblock.js`
(paging nozomi → blok gallery), `paging.js`, `searchlib.js` + `search.js`
(pencarian: nozomi per area + indeks B-tree di tagindex/galleriesindex),
`reader.js` (reader: muat `galleries/{id}.js` lalu gambar via gg),
`language_support.js`, `limitlists.js`, `moveimage.js`, `decode_webp.js`.
Iklan/analytics disuntikkan terpisah (`hitomic()` → `master.hitomi.la`,
skrip pihak ketiga di HTML) dan tidak relevan untuk data.

## Verdict blokir `*.hitomi.la` dari lingkungan ini — [SERVER]

Untuk `ltn.hitomi.la` (dan sama untuk `tn`, `a`, `b`, `aa`, `ba`):

1. Koneksi keluar lewat egress proxy: `CONNECT ltn.hitomi.la:443` →
   **`HTTP/1.1 200 Connection Established`**.
2. **Handshake TLS 1.3 selesai penuh** (Server hello, Certificate,
   CERT verify, Finished — semua diterima; trace tersimpan di
   `data/samples/ltn_verbose_trace.txt`).
3. Segera setelah handshake, koneksi **ditutup tanpa satu byte pun respons
   HTTP**: curl (52) `Empty reply from server` (pada klien/percobaan lain
   muncul sebagai error 56 / RemoteDisconnected — gejala yang sama:
   koneksi diputus paksa pasca-koneksi).

Jadi blokirnya bukan DNS, bukan proxy, bukan TLS — server/CDN di sisi sana
menutup koneksi dari IP egress lingkungan ini setelah TLS terbentuk.
Sesuai batas tugas, **tidak ada upaya mengelak** (tanpa proxy berbayar /
kredensial). Dan ternyata tidak perlu: permukaan data yang sama kini
disajikan situs sendiri lewat domain `gold-usergeneratedcontent.net` yang
terbuka dari sini.

## Sample yang disimpan (data/samples/)

- `index.html` — shell halaman utama www.
- `reader_4380522.html`, `gallerypage_4380522.html` — shell reader & gallery.
- `js_gg.js`, `js_common.js`, `js_galleryblock.js`, `js_paging.js`,
  `js_search.js`, `js_searchlib.js`, `js_reader.js`, `js_limitlists.js`,
  `js_language_support.js`, `js_moveimage.js`, `js_decode_webp.js`,
  `js_js.cookie.js` — seluruh JS kunci dari host ltn-gold.
- `index-all.nozomi.head100.bin` — 100 byte pertama nozomi indeks
  (25 id int32 BE).
- `gallery_4380522.js` — data gallery nyata (galleryinfo).
- `tagindex_global.json` — statistik tag dari tagindex.hitomi.la.
- `galleryblock_4380522_404.html`, `gallery_4380522_json_404.html` — bukti
  404 kedua path itu di host gold.
- `ltn_verbose_trace.txt` — trace curl -v blokir ltn.hitomi.la.

Skrip audit: `probe_hosts.py`, `probe_data.py`, `compute_gg.js`
(di workspace proyek).

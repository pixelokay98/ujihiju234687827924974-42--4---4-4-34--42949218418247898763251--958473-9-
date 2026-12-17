# hitomi.la — Audit Permukaan Data

Audit dilakukan 2026-12-05 dari lingkungan server ini. Peta teknis lengkap
ada di `SURFACE.md`; berkas ini ringkasan + panduan pakainya.

## Ringkasan verdict

Hitomi **tidak punya API resmi** — seluruh datanya disajikan sebagai berkas
statis oleh host data, dan situsnya sendiri adalah pembaca (reader) berkas
itu. Temuan terpenting: **host data sudah bermigrasi**. Situs produksi saat
ini memakai `ltn.gold-usergeneratedcontent.net` (dari `common.js` resmi:
`domain2 = 'gold-usergeneratedcontent.net'`, `domain = 'ltn.'+domain2`), dan
host itu **menjawab penuh dari server ini tanpa autentikasi apa pun**.
Subdomain data lama di bawah `*.hitomi.la` (`ltn`, `tn`, `a`, `b`, `aa`,
`ba`) sudah mati untuk lingkungan ini: dari server, koneksi ditutup paksa
setelah handshake TLS selesai (bukti: `data/samples/ltn_verbose_trace.txt`);
dari browser, namanya bahkan tidak ter-resolve lagi (NXDOMAIN).

## Angka kunci

- **Total katalog: 1.253.270 gallery** — ukuran `index-all.nozomi`
  5.013.080 byte ÷ 4 byte per ID. ID teratas saat audit: 4.380.522
  (ID tidak rapat — banyak yang sudah terhapus).
- Statistik tag global terbuka di `tagindex.hitomi.la/global.json`
  (pengecualian: subdomain ini masih hidup), mis. type doujinshi 707.008.
- Versi indeks gallery (`/galleriesindex/version`): `1796453434`.

## Tiga bahan baku

1. **Nozomi** — berkas indeks biner: deretan **int32 big-endian tanpa
   header**, satu ID gallery per 4 byte (terbukti langsung dari byte
   pertama `index-all.nozomi`). Diambil dengan HTTP Range; total entri
   dari `Content-Range`. Pola alamat: `/index-{language}.nozomi`,
   `/{tag}-{language}.nozomi`, `/{area}/...`, dan varian terkompresi
   berawalan `n/` untuk popular. Berkas indeks pencarian berbeda: ada
   header jumlah (dari analisis `search.js` — lihat SURFACE.md).
2. **Data gallery = JavaScript, bukan JSON** —
   `GET /galleries/{id}.js` → `var galleryinfo = {...}`: judul, files[]
   (hash 64-hex + dimensi + flag avif tiap halaman), artists, characters,
   parodys, groups, tags, related, `galleryurl`. Path lama
   `/galleries/{id}.json` menjawab 404.
3. **Gambar** — URL tidak tertulis di data; harus **dihitung** dengan
   `gg.js` (21 KB, tersimpan di sample): `gg.b` = awalan versi
   (`'1796454001/'` saat audit), `gg.s(hash)` menukar 3 hex terakhir hash
   menjadi desimal, `gg.m(g)` memilih subdomain (`w{1+m}` untuk webp,
   `a{1+m}` untuk avif, host `*tn` untuk thumbnail) di bawah domain
   gold-usergeneratedcontent.net. Terbukti ujung-ke-ujung: gambar webp
   ukuran penuh nyata terunduh utuh (229.548 byte) memakai `compute_gg.js`
   (penjalin gg.js asli, ikut di repo ini).

## Yang belum terverifikasi (jujur)

- Path thumbnail persis: dua varian skema `tn` yang dicoba di host gold
  menjawab 404 — ditandai [BELUM] di SURFACE.md.
- Fragmen `galleryblock/{id}.html`: 404 di host gold walau dirujuk JS.

## Panduan Pakai Cepat (untuk proyek berikutnya)

Base data: `https://ltn.gold-usergeneratedcontent.net`. Tanpa auth.

1. **Semua ID katalog** — unduh `GET /index-all.nozomi` (5 MB) lalu
   unpack sebagai int32 big-endian (`struct.unpack('>%di' % (len//4))`),
   atau paginasi dengan header `Range: bytes=a-b` (situs memakai 25 ID
   per halaman tampilan; untuk panen, blok besar lebih efisien).
2. **Daftar per tag/area** — ganti nama berkas nozomi sesuai pola di
   atas; daftar tag & jumlahnya dari `tagindex.hitomi.la/global.json`.
3. **Metadata satu gallery** — `GET /galleries/{id}.js`, buang awalan
   `var galleryinfo = `, sisanya JSON murni.
4. **Gambar satu halaman** — ambil `gg.js` versi terbaru lebih dulu
   (`gg.b` berubah dari waktu ke waktu), lalu hitung URL dari hash di
   `galleryinfo.files[n].hash` memakai logika `gg.s`/`gg.m` — atau
   jalankan `compute_gg.js` (Node) yang membungkus gg.js aslinya.
5. **Etika** — berkas bersifat statis dan murah disajikan; tetap beri
   jeda sopan dan pakai Range, jangan mengunduh ulang indeks penuh
   untuk perubahan kecil (cek `/galleriesindex/version`).
6. **Jalan buntu** — semua subdomain data `*.hitomi.la` (mati),
   `/galleries/{id}.json` (404, sudah diganti `.js`), web tidak
   menyajikan data sama sekali (hanya shell HTML).

## Sample

Di `data/samples/`: HTML shell index/gallery/reader, seluruh JS kunci
situs (`gg`, `common`, `reader`, `search`, `searchlib`, `galleryblock`,
dll.), satu data gallery asli (`gallery_4380522.js`), statistik tag
global, jejak teknis blokir host lama, dan bukti-bukti 404. Potongan
biner `index-all.nozomi.head100.bin` (100 byte pertama indeks) hanya
tersimpan lokal — berkas biner tidak ikut ke repo Git.

# Bilibili — Audit API Web

Audit dilakukan 2026-12-05 dari lingkungan server ini, tanpa akun/cookie.
Peta teknis lengkap ada di `SURFACE.md`; berkas ini ringkasan + panduan
pakainya. Penandatangan WBI siap pakai ada di `wbi.py`.

## Ringkasan verdict

Permukaan baca publik Bilibili (`api.bilibili.com`) **sebagian besar
terbuka** dari server ini: pencarian, popular, ranking, info UP, video
terkait, komentar, danmaku, dan bangumi semua menjawab `code=0`. Dua
batasan jujur: endpoint detail video (`view`) **terblokir risk-control
per-IP** (HTTP 412 / `code=-412` "request was banned") — tetap 412 walau
ditandatangani WBI dengan header lengkap, jadi ini soal IP, bukan soal
tanda tangan — dan endpoint space UP kini menuntut sidik perangkat JS
selain WBI (`code=-352`). Angka video (stat) tetap bisa didapat dari
payload popular/ranking/search, dan daftar part video (cid) bisa lewat
`player/pagelist` tanpa `view`.

## WBI — terbukti

Skema tanda tangan untuk endpoint `wbi`: ambil `wbi_img` dari
`GET /x/web-interface/nav` (nama berkas `img_url`/`sub_url` = img_key &
sub_key), turunkan mixin_key dengan tabel permutasi 64 elemen resmi,
urutkan parameter + `wts`, saring karakter `!'()*` dari nilai, lalu
`w_rid = md5(query + mixin_key)`. Implementasi terverifikasi di `wbi.py`;
bukti: search bertanda tangan mengembalikan hasil asli (keyword `naruto`:
video pertama BV1HgkmzFEo5, `numResults=1000`).

## Skala (jujur)

`numResults` pencarian **mentok tepat di 1000** (50 halaman) untuk semua
kata kunci uji — itu plafon pelaporan, bukan total katalog. Bilibili
tidak punya berkas indeks total seperti nozomi-nya Hitomi; enumerasi
realistis hanya irisan teratas lewat popular/ranking/pencarian per kata
kunci/related. Jangan menyebut angka 1000 sebagai "total video".

## Terbukti terbuka (code=0, sample di data/samples/)

- Search: `/x/web-interface/search/all/v2`, `/search/type` (video &
  media_bangumi) — semua bertanda tangan WBI
- web-interface: `nav`, `popular` (ps/pn), `ranking/v2` (100 item),
  `card?mid=` (info UP + jumlah follower), `archive/related`,
  `player/pagelist` (daftar part → cid, tanpa view)
- Komentar & danmaku: `/x/v2/reply/main`, `/x/v2/reply`,
  `comment.bilibili.com/{cid}.xml`, `/x/v1/dm/list.so`
- PGC/bangumi: `/pgc/web/rank/list`, `/pgc/view/web/season?season_id=`
  (metadata + episode lengkap)

## Terblokir / berubah (apa adanya)

- `view`: 412/-412 persisten di IP ini. 412 juga **bisa menyebar
  sementara** ke endpoint lain bila laju request menumpuk, lalu pulih
  sendiri — jaga jeda.
- `space/wbi/arc/search` & `space/wbi/acc/info`: -352 风控校验失败
  walau sudah WBI — kini juga menuntut parameter sidik perangkat
  (keluarga `dm_img_*`) yang dihasilkan JS halaman; teka-teki lanjutan
  bila suatu hari dibutuhkan. Info UP tetap bisa lewat `card?mid=`.
- `archive/stat`: 404 non-JSON (tampak dipindah/dipensiunkan).

## Streaming — terbukti bisa

`GET /x/player/playurl` (tanpa tanda tangan) mengembalikan stream DASH
(video + audio terpisah) dan varian durl (MP4 satu berkas); byte medianya
terbukti mengalir dari CDN bilivideo (HTTP 206, header MP4 valid —
`probe_playurl.py`). Plafon anon berlaku: meminta 1080p tetap diberi
480p; resolusi penuh butuh login. Menariknya, playurl **tidak** ikut
terkena 412 yang memblokir `view`.

## Panduan Pakai Cepat (untuk proyek berikutnya)

Base: `https://api.bilibili.com`. Header `User-Agent` peramban +
`Referer: https://www.bilibili.com/` di semua panggilan.

1. **Tanda tangani dulu** — untuk endpoint berlabel wbi dan search:
   pakai `wbi.py` (ambil nav segar tiap sesi; kunci WBI berganti).
2. **Cari video** — `/x/web-interface/search/all/v2?keyword=&page=`
   bertanda tangan; ingat plafon 1000 hasil — pecah kata kunci per
   kategori/kata untuk irisan berbeda.
3. **Jelajah tanpa search** — `popular?ps=&pn=` dan `ranking/v2`
   tidak butuh tanda tangan.
4. **Metadata video** — `view` mungkin 412 dari IP datacenter: ambil
   stat dari item popular/ranking/search, daftar part dari
   `player/pagelist?bvid=`, video terkait dari `archive/related`.
5. **Komentar & danmaku** — komentar `/x/v2/reply/main?oid={aid}&type=1`,
   danmaku XML dari cid: `comment.bilibili.com/{cid}.xml`.
6. **Bangumi** — `/pgc/view/web/season?season_id=` (season_id bisa dari
   search type media_bangumi).
7. **Etika** — jeda ±1 detik; 412 adalah sinyal berhenti, bukan untuk
   diakali dengan membanjiri ulang.
8. **Putar/unduh video** — cid dari `player/pagelist`, lalu
   `/x/player/playurl?bvid=&cid=&fnval=80` (DASH) atau `fnval=0`
   (MP4 utuh); tanpa tanda tangan; kualitas anon mentok 480p.

## Sample

22 berkas di `data/samples/`: JSON tiap endpoint terbukti (termasuk
playurl DASH) + XML danmaku asli + respons batas (412 view, -352 space,
-400 card) sebagai bukti.

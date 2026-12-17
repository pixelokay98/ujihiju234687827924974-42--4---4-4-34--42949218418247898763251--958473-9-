# Bilibili — Peta Permukaan API Publik (audit 2026-12-05)

Semua panggilan di bawah dilakukan **anonim, tanpa akun/cookie**, dari IP
server ini, dengan jeda ±1–2 detik. Bukti mentah: 21 berkas di
`data/samples/`. Penandatanganan WBI diimplementasikan di `wbi.py`
(terbukti bekerja, lihat §1).

## 1. WBI — terbukti bekerja

- `GET /x/web-interface/nav` → 200, `code=-101` (anon wajar),
  `data.wbi_img.img_url`/`sub_url` di `i0.hdslb.com/bfs/wbi/*.png`;
  nama berkas = img_key/sub_key.
- mixin_key diturunkan dengan tabel permutasi standar 64 elemen
  (ambil 32 char pertama); tanda tangan = urutkan param + `wts`,
  buang karakter `!'()*` dari nilai, `w_rid = md5(query + mixin_key)`.
  Implementasi: `wbi.py` (saat audit: img_key `7cd08494…`, sub_key
  `4932caff…`, mixin_key `ea1db124af3c7062474693fa704f4ff8` — kunci ini
  berotasi, selalu ambil segar dari nav).
- **Bukti:** search bertanda tangan WBI mengembalikan hasil asli
  (§3). WBI **tidak** membuka endpoint yang kena risk-control per-IP
  (§2) dan **tidak cukup** untuk space (§5).

## 2. Temuan risk-control (412 / -412) — per-IP, bukan per-endpoint

- `GET /x/web-interface/view?bvid=...` → **HTTP 412, `code=-412`
  "request was banned"** — terjadi pada probe awal, dan **tetap 412
  setelah ditandatangani WBI dengan header lengkap**. Ini blokir
  risk-control terhadap IP egress ini, bukan soal autentikasi.
- Di tengah satu run panjang, `search/type` untuk
  `search_type=media_bangumi` sempat ikut menjawab 412/-412; setelah
  jeda dan pada run terpisah endpoint yang sama menjawab `code=0`
  dengan hasil asli. Jadi 412 bisa **menyebar sementara saat laju
  panggilan menumpuk** — jeda nyata wajib dijaga, dan kemunculan 412
  harus dibaca sebagai sinyal berhenti, bukan untuk diakali.
- Konsekuensi: data yang biasanya datang dari `view` (cid, stat,
  owner) harus diambil dari jalur lain — terbukti bisa: `popular`/
  `ranking` membawa field yang sama (aid, bvid, cid tidak, tapi cid
  didapat dari `/x/player/pagelist`), dan komentar/danmaku tidak
  butuh `view` sama sekali.

## 3. Search — terbuka dengan WBI ✓

| Endpoint | Param kunci | WBI | Status terbukti |
|---|---|---|---|
| `GET /x/web-interface/search/all/v2` | `keyword`, `page` | wajib praktis | 200 `code=0`; hasil asli: video pertama "NARUTO VS ITACHI – THE LEGENDARY SHINOBI BATTLE!" (`BV1HgkmzFEo5`, VibeXOfficial) untuk keyword `naruto`; respons berisi blok per tipe (video, bangumi, user, dll.) |
| `GET /x/web-interface/search/type` | `search_type=video`, `keyword`, `page` | ya | 200 `code=0`, hasil asli |
| `GET /x/web-interface/search/type` | `search_type=media_bangumi`, `keyword`, `page` | ya | 200 `code=0` pada run terpisah (3 hasil untuk `naruto`; hasil pertama season_id 6384); sempat 412 sesaat di run panjang (lihat §2) |

Catatan skala search: `numResults` **mentok di 1000** dan `numPages`
di 50 untuk semua kata kunci yang diuji (`naruto`, `minecraft`,
`周杰伦`, `news` — semuanya tepat 1000). Angka itu plafon pelaporan
search, BUKAN total video sebenarnya; search tidak bisa dipakai
menghitung katalog.

## 4. web-interface (video) — sebagian besar terbuka ✓

| Endpoint | Param kunci | WBI | Status terbukti |
|---|---|---|---|
| `GET /x/web-interface/nav` | — | sumber kunci | 200 `code=-101` (anon) |
| `GET /x/web-interface/popular` | `ps`, `pn` | tidak | 200 `code=0`; item membawa bvid, aid, owner.mid, stat lengkap |
| `GET /x/web-interface/ranking/v2` | `rid` (0 = semua), `type=all` | tidak | 200 `code=0`; 100 item per panggilan |
| `GET /x/web-interface/view` | `bvid`/`aid` | dicoba, tetap gagal | **412 `code=-412`** (risk-control per-IP, §2) |
| `GET /x/web-interface/card` | `mid` | tidak | 200 `code=0` (UP 燕云十六声官方, follower 1.199.432 pada sample) |
| `GET /x/web-interface/card` | `bvid` | ya/tidak sama saja | `code=-400` pada video uji (kemungkinan tipe kontennya — video siaran ulang live; varian `mid` yang terbukti) |
| `GET /x/web-interface/archive/stat` | `bvid` maupun `aid` | — | **404 non-JSON** pada kedua varian dari lingkungan ini (endpoint tampak sudah dipindah/dipensiunkan; angka stat yang sama tersedia di payload popular/ranking/view) |
| `GET /x/web-interface/archive/related` | `bvid` | tidak | 200 `code=0` |
| `GET /x/player/pagelist` | `bvid` | tidak | 200 `code=0` — jalur cid tanpa `view` (sample: cid 44178014881) |

## 5. Space (halaman UP) — WBI saja tidak cukup ✗

| Endpoint | Param kunci | Status terbukti |
|---|---|---|
| `GET /x/space/wbi/arc/search` | `mid`, `ps`, `pn` (+ WBI) | 200 `code=-352` "风控校验失败" (risk-control check failed) **meski sudah ditandatangani WBI** |
| `GET /x/space/wbi/acc/info` | `mid` (+ WBI) | 200 `code=-352`, sama |

Verdict: sejak penguatan risk-control, kedua endpoint ini juga
menuntut parameter sidik-perangkat yang dibangkitkan JS resmi
(keluarga `dm_img_*`) di samping WBI. Tanpa mereproduksi sidik itu,
daftar video per-UP dan info UP **tidak terbuka** dari jalur ini.
Info dasar UP tetap bisa didapat dari `/x/web-interface/card?mid=`.

## 6. Komentar & danmaku — terbuka penuh ✓

| Endpoint | Param kunci | Status terbukti |
|---|---|---|
| `GET /x/v2/reply/main` | `type=1`, `oid=aid`, `mode=3`, `ps` | 200 `code=0` |
| `GET /x/v2/reply` | `type=1`, `oid=aid`, `pn`, `ps` | 200 `code=0` |
| `GET https://comment.bilibili.com/{cid}.xml` | cid dari pagelist | 200, XML danmaku asli (43.004 byte pada sample; `<d p="...">` berisi teks + cap waktu) |
| `GET /x/v1/dm/list.so` | `oid=cid` | 200, isi sama dengan XML di atas (43.004 byte) |

## 7. PGC / Bangumi — terbuka ✓

| Endpoint | Param kunci | Status terbukti |
|---|---|---|
| `GET /pgc/web/rank/list` | `season_type=1`, `day=3` | 200 `code=0` |
| `GET /pgc/view/web/season` | `season_id` | 200 `code=0` — terbukti pada season 6384 (火影忍者舞台剧…): metadata + daftar episode lengkap di `result.episodes` |

`season_id` bisa diperoleh dari search `media_bangumi` (§3) atau
rank list di atas.

## 8. Skala & enumerasi — catatan jujur

- **Tidak ada indeks katalog total** seperti nozomi-nya Hitomi:
  Bilibili tidak menerbitkan berkas indeks/daftar semua video.
- Plafon search: 1000 hasil terpapar per kata kunci (50 halaman × 20)
  — enumerasi lewat search per kata kunci/kategori hanya mengambil
  irisan teratas, bukan katalog penuh.
- Jalur enumerasi yang realistis: `popular` (paginasi `pn`, tanpa
  total resmi), `ranking/v2` (100 per kategori `rid` × hari), search
  bertanda tangan per kata kunci/kategori, dan rantai `related`.
  Total video Bilibili (miliaran) tidak dapat dihitung dari API
  publik; angka apa pun dari jalur ini adalah sample, bukan sensus.

## 9. Ringkasan verdict

- **Terbuka & terbukti:** nav (+WBI), search (WBI), popular, ranking,
  card (mid), related, pagelist, reply ×2, danmaku ×2, pgc rank +
  season. 21 sample tersimpan.
- **Terblokir risk-control per-IP:** `view` (412/-412 persisten di
  IP ini, WBI tidak menolong).
- **Kurang syarat risk-control:** space arc/info (-352; butuh
  parameter sidik-perangkat JS di luar WBI).
- **Tidak ditemukan:** `archive/stat` (404 pada dua varian param).

## Addendum 2026-12-05 — Streaming (playurl) TERBUKTI

Ditanya user setelah audit utama; dibuktikan `probe_playurl.py`:

- `GET /x/player/playurl?bvid=&cid=&fnval=80&qn=80` **tanpa tanda tangan**
  → code=0. DASH: 4 trek video + 3 trek audio (sample:
  `data/samples/playurl_dash.json`; sampel diambil ulang utuh 2026-12-09
  sesuai aturan sampel baru, URL media lengkap dengan parameter bertanda
  tangan CDN apa adanya).
- Byte media **benar-benar mengalir** dari CDN bilivideo: Range request ke
  baseUrl video & audio → HTTP 206, `video/mp4`, header `ftypiso5` valid.
- Varian `fnval=0` (durl, MP4 satu berkas) juga code=0 dan byte-nya
  mengalir (uji: video 2.054 dtk, total 210.827.732 byte).
- Batas anon: meminta qn=80 (1080p) tetap diberi trek 480p (852×480,
  quality id 32) — resolusi di atas plafon anon butuh login. playurl
  TIDAK ikut terkena 412 yang memblokir `view`.

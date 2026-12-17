# OmnifyAnime

REST API metadata/streaming anime, donghua, dan komik dari OmnifyLabs di
`https://anime.omnifylabs.sbs/` (versi 1.5.0, status online, terverifikasi
live 2026-12-09).

## Hasil audit

- Root publik `GET /` memuat 41 entri endpoint contoh (26 anime,
  15 komik) beserta cara autentikasi. Peta lengkapnya di `ENDPOINTS.md`.
- `GET /health` publik dan sehat; `/docs` dan `/openapi.json` menjawab 404.
- Endpoint data terkunci API key: 8 endpoint representatif yang diuji
  tanpa key semuanya menjawab HTTP 401 `UNAUTHORIZED`.
- API key milik Akwila terverifikasi live 2026-12-09 (tersimpan sebagai
  konektor `custom.omnifyanime`, header `X-API-Key`; nilai key tidak
  ditulis ke repo). 9 endpoint representatif anime+komik menjawab 200
  dengan key, termasuk `/anime/list` dengan total katalog 4.865 judul
  dan `/anime/genres` 98 genre. Sisa 32 entri kemudian disampel satu
  per satu pada hari yang sama, semuanya 200, sehingga 41 dari 41
  entri root kini punya sampel data. Header rate limit: limit 80 request per
  jendela (durasi jendela tidak dinyatakan).
- Sampel root, health, 404, galat autentikasi, dan sampel data
  ada di `data/samples/`. Sampel data disimpan apa adanya termasuk
  URL media dan tautan stream (34 sampel yang semula disamarkan
  diambil ulang utuh pada 2026-12-09 mengikuti aturan sampel baru).
- Belum ada panen penuh; Akwila memilih dokumentasi dan sampel saja
  pada 2026-12-09.
  Estimasi panen metadata katalog: 98 halaman pada per_page=50, jeda
  1,3 detik, ±2–3 menit bila limit 80/jendela tidak menghalangi.

## Skrip

- `omnifyanime_scraper.py` — memanen metadata katalog `GET /anime/list`
  berpaginasi (resumable lewat `data/state.json`, dedupe id/slug, penanda
  `data/anime.done`, jeda bawaan 1,3 detik, berhenti bersih pada
  401/403/429). Tidak mengambil stream.
- `test_omnifyanime_scraper.py` — tes terhadap server palsu lokal.

## Menjalankan ulang

```bash
export OMNIFYANIME_API_KEY=<key milik sendiri>
python3 omnifyanime_scraper.py
```

Tanpa `OMNIFYANIME_API_KEY` scraper berhenti dengan pesan jelas. Key hanya
dibaca dari environment dan dikirim sebagai header `X-API-Key`; jangan
tulis key ke repo. Header respons menyatakan limit 80 request per jendela (durasi tidak
dinyatakan), jadi jeda bawaan dijaga 1,3 detik dan scraper berhenti
bersih pada 429.

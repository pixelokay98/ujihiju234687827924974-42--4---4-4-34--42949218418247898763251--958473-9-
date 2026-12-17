# ElevenLabs — Audit API

Pemetaan permukaan API ElevenLabs dari spesifikasi OpenAPI resminya + probe langsung
tanpa kredensial (4 Desember 2026). Bagian dari seri proyek "scraping web" user:
mendokumentasikan API sebuah layanan dari sumber resminya, dengan sample data asli
hanya untuk yang terbukti publik.

## Temuan ringkas

- Spesifikasi OpenAPI resmi **publik**: `https://api.elevenlabs.io/openapi.json`
  membalas 200 tanpa autentikasi apa pun (3.034.438 byte). Salinannya disimpan di sini
  sebagai `openapi.json` — seluruh peta endpoint berasal dari file ini.
- Total permukaan API: **428 path, 583 operasi**, terkelompok dalam **38 grup** (tag utama).
  Grup terbesar: Agents Platform (208), smb (86), workspace (33), (untagged) (29),
  studio (23), voices (21), dubbing + Dubbing (20 + 17). Daftar lengkap per operasi ada
  di `ENDPOINTS.md`.
- Model auth di spesifikasi tidak lazim: **tidak ada** `securitySchemes` dan tidak ada
  field `security` per operasi. Sebagai gantinya, **579 dari 583 operasi** mendeklarasikan
  parameter header `xi-api-key` (di skema bertanda opsional, tetapi deskripsinya menyatakan
  key "required by most endpoints"). Hanya **4 operasi** yang sama sekali tidak
  mendeklarasikannya (lihat ENDPOINTS.md).
- Probe nyata tanpa key (detail di `data/auth_walls.md`) membuktikan sebagian kecil
  permukaan memang terbuka publik:
  - `GET /v1/voices` → 200: daftar 21 voice premade bawaan.
  - `GET /v1/voices/settings/default` → 200: pengaturan voice default. (Ini salah satu
    dari 4 operasi tanpa parameter key di spesifikasi — konsisten.)
  - `GET /v1/voices/accents` → 200: 328 aksen.
  - `GET /v1/shared-voices` → anonim dibatasi maksimal 3 voice
    (pesan error: *"You must be logged in to fetch more than 3 voices."*);
    `?page_size=3` membalas 200 dan mengungkap `total_count: 24865` voice publik
    di Voice Library.
  - `POST /v1/convai/llm-usage/calculate` → 200: kalkulator harga publik, 117 entri
    harga LLM (skema request-nya memang bernama `LLMUsageCalculatorPublicRequestModel`).
- Sisanya terkunci API key: 13 endpoint GET representatif yang dicoba membalas **401**
  dengan pesan standar *"Neither authorization header nor xi-api-key received"* —
  termasuk `GET /v2/voices` (padahal v1-nya publik) dan `GET /v1/voices/{voice_id}`
  (daftarnya publik, detailnya tidak).
- Dua keanehan anonim: `GET /v1/models` dan `GET /v1/dubbing` membalas **404**, bukan 401 —
  server memetakan pemanggil anonim ke identitas semu `1anonymous1`
  (`workspace_not_found` / `user_not_found`).

## Struktur folder

```
elevenlabs-scraper/
├── README.md          ← file ini
├── ENDPOINTS.md       ← peta lengkap 583 operasi per grup + klasifikasi auth per spesifikasi
├── openapi.json       ← salinan spesifikasi OpenAPI resmi (sumber peta)
└── data/
    ├── auth_walls.md  ← hasil probe tanpa key: yang 200, yang 401/404, dan pesannya
    └── samples/       ← respons JSON asli dari endpoint yang terbukti publik
        ├── get_v1_voices.json
        ├── get_v1_voices_settings_default.json
        ├── get_v1_voices_accents.json
        ├── get_v1_shared-voices_page_size_3.json
        └── post_v1_convai_llm-usage_calculate.json
```

## Batas audit (kejujuran cakupan)

- Audit ini hanya mencakup **API** (`api.elevenlabs.io`) berdasarkan spesifikasi resmi +
  ±20 probe GET representatif dan 1 POST kalkulator read-only. Website `elevenlabs.io`
  di luar API **tidak** diaudit.
- Tidak ada API key yang dibuat/dipakai, tidak ada login, dan tidak ada endpoint
  pengubah data yang dipanggil. Status auth untuk 583 operasi di `ENDPOINTS.md` adalah
  klasifikasi **menurut spesifikasi**; yang terverifikasi perilaku-nyata tanpa key hanya
  endpoint yang tercatat di `data/auth_walls.md`.
- Angka `total_count: 24865` untuk shared voices adalah nilai dari respons API saat
  probe dijalankan (4 Desember 2026) dan bisa berubah.

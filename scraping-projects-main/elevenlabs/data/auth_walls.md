# Probe tanpa API key — hasil nyata (4 Desember 2026)

Semua panggilan di bawah dibuat dengan `curl` ke `https://api.elevenlabs.io` **tanpa** header
`xi-api-key` dan tanpa kredensial apa pun. Respons 200 dengan data asli disimpan sebagai file
di `data/samples/`; sisanya dicatat di sini (tidak disimpan satu-satu).

## Berhasil tanpa key (200, data asli → disimpan sebagai sample)

| Method & path | Status | File sample | Isi |
|---|---|---|---|
| `GET /v1/voices` | 200 | `get_v1_voices.json` | 21 voice `premade` bawaan (nama, voice_id, kategori, label, dsb.) |
| `GET /v1/voices/settings/default` | 200 | `get_v1_voices_settings_default.json` | Pengaturan voice default (stability 0.5, similarity_boost 0.75, speed 1.0, …) |
| `GET /v1/voices/accents` | 200 | `get_v1_voices_accents.json` | 328 aksen (bahasa + kode aksen) |
| `GET /v1/shared-voices?page_size=3` | 200 | `get_v1_shared-voices_page_size_3.json` | 3 dari total 24.865 voice publik di Voice Library (`total_count: 24865`) |
| `POST /v1/convai/llm-usage/calculate` | 200 | `post_v1_convai_llm-usage_calculate.json` | Kalkulator harga LLM publik: 117 entri harga per model (body contoh: `{"prompt_length":1000,"number_of_pages":0,"rag_enabled":false}`) |

## Auth wall (401) — pesan error standar

Mayoritas membalas pola yang sama:
`{"detail":{"type":"authentication_error","code":"unauthorized","message":"Neither authorization header nor xi-api-key received, please provide one.","status":"needs_authorization",...}}`

| Method & path | Status | Catatan |
|---|---|---|
| `GET /v2/voices` | 401 | Berbeda dari `/v1/voices` yang publik — v2 terkunci |
| `GET /v1/voices/{voice_id}` | 401 | Daftar voice publik, tetapi detail per voice terkunci (dicoba dengan voice_id dari daftar publik itu sendiri) |
| `GET /v1/voices/collections` | 401 | |
| `GET /v1/user` | 401 | |
| `GET /v1/user/subscription` | 401 | |
| `GET /v1/history` | 401 | |
| `GET /v1/studio/projects` | 401 | |
| `GET /v1/dubbing/project` | 401 | |
| `GET /v1/pronunciation-dictionaries` | 401 | |
| `GET /v1/convai/agents` | 401 | |
| `GET /v1/convai/agents/summaries` | 401 | |
| `GET /v1/workspace/members` | 401 | |
| `GET /v1/music/finetunes` | 401 | |

## Kasus khusus

| Method & path | Status | Pesan / catatan |
|---|---|---|
| `GET /v1/shared-voices` (tanpa parameter) | 401 | `code: unauthorized`, pesan: *"You must be logged in to fetch more than 3 voices."* — anonim hanya boleh mengambil ≤3 voice; dengan `?page_size=3` membalas 200 (lihat tabel sample) |
| `GET /v1/models` | 404 | `code: workspace_not_found`, pesan: *"Workspace 1anonymous1 not found."* — permintaan anonim dipetakan ke workspace semu `1anonymous1` yang tidak ada |
| `GET /v1/dubbing` | 404 | `code: user_not_found`, pesan: *"User '1anonymous1' not found."* — pola anonim yang sama seperti `/v1/models` |
| `GET /docs` | 301 | Redirect (ke dokumentasi Mintlify, sesuai ringkasan operasi "Redirect To Mintlify") |

## Yang TIDAK dicoba

- Semua endpoint POST/PUT/PATCH/DELETE yang membuat/mengubah data (text-to-speech, pembuatan
  voice/agent/proyek, dsb.) — di luar batas audit tanpa kredensial.
- `POST /v1/convai/conversations/{conversation_id}/feedback` — salah satu dari 4 operasi tanpa
  parameter `xi-api-key` di spesifikasi, tetapi butuh `conversation_id` nyata; tidak dicoba.
- 583 operasi tidak di-probe satu per satu; probe dibatasi pada ±20 endpoint GET representatif
  + 1 POST kalkulator read-only yang skemanya bernama `LLMUsageCalculatorPublicRequestModel`.

## Uji sesi web (cookie) — 2026-12-04
Ekspor cookie elevenlabs.io milik user (13 cookie, terparse mekanis dari stdin, tidak disimpan) diuji ke API:
- Header Cookie penuh -> GET /v1/user, /v1/user/subscription, /v1/history semuanya 401 "Neither authorization header nor xi-api-key received" (API mengabaikan cookie sepenuhnya).
- fern_token (JWT docs, roles kosong) sebagai Bearer -> 401 "Provided authorization header was invalid".
Kesimpulan: kredensial web app adalah token Firebase (NEXT_PUBLIC_FIREBASE_API_KEY terlihat di cookie dynamic-env-variables); token ID Firebase tersimpan di localStorage/IndexedDB browser, BUKAN di cookie, jadi ekspor cookie tidak membawa kredensial yang bisa dipakai. Jalur cookie untuk TTS: tertutup.

# HOT51 PRO — Audit Endpoint Publik

Audit statis tahap pertama mengikuti skill `scraping_api_audit`, 2026-12-11. User memilih audit endpoint publik saja dulu, jadi belum ada scraper dan belum ada panen data.

## Identitas target terverifikasi dari berkas

- Berkas yang user berikan: `MOD HOT51 PRO NEW DESEMBER 2026_FIX UNLOCK ROOM BEBAS BLUR.apk`
- Ukuran: 71.136.447 byte (67,8 MiB)
- SHA-256: `94682bb2aef0a7044c82fc81a834e7540bdbda4fb7054167e826037440b67761`
- Label aplikasi: HOT51 PRO
- Nama paket: `com.sagadsg.user.mady501857`
- Versi: 1.1.599 (versionCode 599), minSdk 23, targetSdk 35, compileSdk 35
- Isi arsip: 4.153 entri, 5 berkas DEX, native library arm64-v8a dan armeabi-v7a
- Sertifikat penandatangan: self-signed dengan subjek `y50120201014`, berlaku 2020-10-14 sampai 2045-10-08, sidik jari SHA-256 `E1:09:57:C8:5B:2E:12:C5:74:8C:F9:39:EE:1F:62:03:7E:9B:3F:1B:4F:B4:37:59:06:C1:EF:90:B9:2D:F0:87`
- Identitas developer resmi dan listing Play Store tidak terverifikasi. Nama paket di berkas ini berbeda dari nama paket HOT51 lain yang beredar di hasil pencarian web, jadi berkas ini tidak diperlakukan sebagai rilis resmi terverifikasi.

APK tidak dipasang dan tidak dijalankan. Google Drive memperingatkan berkas executable ini terlalu besar untuk dipindai virus.

## Arsitektur yang terlihat

- Kode aplikasi Kotlin dengan paket internal `com.example.obs.player`, jaringan memakai Drake Net dan Cronet dengan interceptor variabel aplikasi.
- Streaming memakai native library Zego Express dan Tencent LiteAV. Push memakai Tencent TPNS dan Firebase Cloud Messaging.
- Pembayaran dan keuangan terlihat dari modul Alipay, recharge, withdraw, bank, dan digital wallet di manifest dan path API.
- Game dan lotre adalah permukaan besar di dalam aplikasi yang sama, terlihat dari modul `financemo`, `gamemo`, dan banyak layout game.
- Sebagian kode dilindungi Dex2C (`assets/protected_by_np/`), jadi inventaris string DEX bisa belum lengkap.
- Izin sensitif yang diminta antara lain kamera, rekam audio, baca status telepon, kelola penyimpanan eksternal, baca log, pasang paket, tampil di atas aplikasi lain, dan jadwal alarm persis. Total 33 entri izin di manifest, termasuk duplikat.

## Hasil audit

- 227.045 string unik diekstrak dari manifest, DEX, resources, dan aset teks.
- 394 URL unik ditemukan, sebagian besar milik SDK pihak ketiga.
- 199 kandidat path API aplikasi ditemukan di `classes2.dex`, 21 di antaranya berpenanda `/public/`. Rincian lengkap ada di `ENDPOINTS.md`.
- Host API kandidat: `https://api.apidsh.com`.
- Bukti probe yang ikut diarsipkan hanya sampel `data/samples/public_probe_unauthorized.json`: GET tanpa autentikasi ke 6 path publik atau katalog di `https://api.apidsh.com` menjawab HTTP 488 dengan `errorCode` 406 `Unauthorized`, body JSON 72 byte (2026-12-11). Daftar path per hasil probe tidak ikut diarsipkan, jadi status per path tidak diklaim di `ENDPOINTS.md`; klaim probe lain dari audit awal (mis. respons prefix `/501/api`) belum terverifikasi dari arsip ini.
- Endpoint katalog yang bisa dibaca publik tanpa autentikasi: 0 terverifikasi.
- Sampel katalog live: tidak ada, karena tidak ada respons katalog yang berhasil. Sampel yang disimpan hanya bentuk respons error gateway di `data/samples/public_probe_unauthorized.json`. Sampel tidak dikarang.

Artinya penanda `/public/` di path tidak berarti bisa diakses anonim dari luar aplikasi. Gateway tampaknya tetap menuntut lapisan autentikasi atau penandatanganan request aplikasi. Audit ini tidak mengekstrak kunci, tidak memalsukan tanda tangan, tidak membuka room berbayar atau blur, dan tidak mengambil data member.

## Batas yang berlaku

- Permukaan publik lebih dulu, APK hanya diperiksa statis.
- Login berikutnya, bila user memilihnya, hanya dengan akun milik user sendiri lewat Secure Vault atau alur login browser.
- Tanpa melewati autentikasi, VIP, paywall, atau blur, dan tanpa data member lain atau stream privat.
- Nilai kredensial, token, cookie, dan kunci konfigurasi tidak ditulis ke dokumen, sampel, atau repo. Nama kunci meta-data hanya dicatat keberadaannya. Nama field model yang berbau kredensial (password, txPin, pin, token, secret) juga disaring dari `SCHEMA.md` dan dari `scripts/extract_models.py`.
- Bukti mentah di `data/raw/` tidak diupload ke GitHub.
- Berhenti total bila kena HTTP 429 dan ikuti `Retry-After`. Probe memakai jeda 1,2 detik antar request. Batas laju resmi target belum diketahui.

## Skrip

- `scripts/audit_apk.py` mengekstrak identitas, string, URL, host, dan kandidat path dari APK ke `data/raw/`.
- `scripts/analyze_strings.py` membaca atribut manifest dan menggali path API yang lebih luas dari string DEX.
- `scripts/probe_public.py` menguji allowlist kecil endpoint publik dengan GET tanpa autentikasi, berhenti pada 429, dan menulis ringkasan hasil (base, path, status, ukuran, errorCode, tanpa body mentah) ke `data/raw/probes/probe_results.json`.
- `scripts/build_docs.py` membangun `ENDPOINTS.md` dari inventaris path dan bukti probe di berkas (`data/raw/probes/probe_results.json`, atau sampel probe terarsip); hasil probe tidak di-hardcode, dan bila bukti tidak ada dokumen menyatakan probe belum dijalankan.
- `scripts/extract_models.py` memetakan kelas aplikasi dan field model dari `class_defs` DEX. Hasil katalognya diringkas di `SCHEMA.md`: 8.101 kelas aplikasi terpetakan dan 55 model katalog didokumentasikan, nama field saja tanpa data live.

Menjalankan ulang audit statis:

```sh
python3 scripts/audit_apk.py
python3 scripts/analyze_strings.py
python3 scripts/build_docs.py
```

`scripts/probe_public.py` mengirim request live ke target, jadi jalankan hanya bila memang ingin menguji ulang gateway.

## Status dan keputusan berikutnya

Tahap audit publik selesai dan proyek ini ditutup sebagai dokumentasi audit saja: gateway menolak request anonim bahkan untuk path `/public/`, dan satu-satunya jalan lanjut (mengekstrak kunci penandatanganan aplikasi atau memakai token akun) melanggar batas tanpa melewati autentikasi. Tidak ada scraper, panen, atau login oleh agen. Diarsipkan ke monorepo `nyx-projects/scraping-projects` sebagai folder `hot51/` tanpa `data/raw/`.

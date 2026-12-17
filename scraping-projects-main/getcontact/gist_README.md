# Getcontact API Scraper (Zero-Dependency ESM)

Node.js ESM module murni tanpa dependensi eksternal (menggunakan `node:crypto` dan native `fetch`) untuk berinteraksi langsung dengan backend Getcontact API v2.8 dan sistem autentikasi VerifyKit v2.0.

---

## Fitur Utama

- **Zero External Dependencies**: 100% menggunakan native Node.js (`node:crypto`, `node:fs`, `fetch`).
- **Diffie-Hellman Key Exchange**: Mengimplementasikan pertukaran kunci kriptografi modular (`p=900719898367, g=7`) untuk enkripsi payload AES-256-ECB.
- **HMAC-SHA256 Request Signing**: Pembuatan tanda tangan header `x-req-signature` otomatis di setiap request.
- **VerifyKit WhatsApp Verification**: Registrasi perangkat baru dan integrasi link verifikasi WhatsApp secara terprogram.
- **Automatic Session Persistence**: Menyimpan kredensial sesi aktif (`token`, `finalKey`, `clientDeviceId`) ke file JSON lokal secara otomatis setelah verifikasi.
- **Profile & Tag Lookup**: Mengambil nama penampil (display name), detail akun, dan daftar tag kontak.
- **Quota Monitoring**: Memeriksa sisa kuota pencarian harian akun.

---

## Instalasi & Persyaratan

- **Node.js**: Versi 18.0.0 atau lebih tinggi (disarankan Node.js 20+).
- Tidak memerlukan `npm install` atau dependensi pihak ketiga.

---

## Panduan Penggunaan

### 1. Registrasi Akun Baru (WhatsApp Verification)

Getcontact membatasi pencarian hanya untuk akun yang telah diverifikasi melalui WhatsApp / SMS (VerifyKit). Jalankan fungsi `initAuth` untuk membuat link verifikasi:

```javascript
import { initAuth } from './getcontact.mjs';

const session = await initAuth('081234567890');
console.log('Buka tautan WhatsApp berikut dan kirim pesannya:');
console.log(session.deeplink);
```

1. Buka tautan `deeplink` di browser atau WhatsApp.
2. Kirim pesan kode verifikasi yang terisi otomatis ke bot WhatsApp resmi Getcontact.
3. Tunggu hingga pesan terkirim (centang dua).

---

### 2. Cek Status Verifikasi & Simpan Sesi

Setelah pesan WhatsApp terkirim, konfirmasi sesi:

```javascript
import { checkAuth } from './getcontact.mjs';

const res = await checkAuth();
console.log(res.verified); // true jika berhasil
console.log(res.message);
```

> **Catatan:** Jika berhasil, kredensial (`token`, `finalKey`, `clientDeviceId`) otomatis disimpan ke `getcontact_session.json`.

---

### 3. Pencarian Profil & Tag Nomor

Setelah sesi tersimpan, Anda tidak perlu lagi memasukkan kredensial manual:

```javascript
import { search, getTags, getQuota } from './getcontact.mjs';

const target = '081312651566';

// 1. Informasi profil dasar & jumlah tag
const info = await search(target);
console.log('Nama:', info.displayName);
console.log('Jumlah Tag:', info.tagCount);

// 2. Daftar tag lengkap
const tags = await getTags(target);
console.log('Daftar Tags:');
tags.forEach((t) => console.log(`- ${t.tag} (${t.count}x)`));

// 3. Cek sisa kuota pencarian akun
const quota = await getQuota();
console.log(`Sisa Kuota: ${quota.searchRemaining} / ${quota.searchLimit}`);
console.log('Tanggal Reset:', quota.renewDate);
```

---

### 4. Menggunakan Kredensial Kustom / Environment Variables

Jika Anda sudah memiliki kredensial aktif atau ingin menjalankannya di environment headless / CI:

**Melalui Environment Variables:**
```bash
export GTC_TOKEN="dkDY..."
export GTC_FINAL_KEY="f06b..."
export GTC_DEVICE_ID="9b50..."
```

**Atau Oper Objek Kredensial Manual:**
```javascript
import { search } from './getcontact.mjs';

const creds = {
  token: 'dkDY...',
  finalKey: 'f06b...',
  clientDeviceId: '9b50...'
};

const info = await search('08123456789', creds);
console.log(info.displayName);
```

---

## Struktur Output API

### `search(phoneNumber)`
```json
{
  "phone": "+6281312651566",
  "name": "",
  "surname": "",
  "displayName": "John Doe",
  "email": "",
  "tagCount": 7,
  "tags": []
}
```

### `getTags(phoneNumber)`
```json
[
  { "tag": "Teman Kampus", "count": 2 },
  { "tag": "John Kantor", "count": 1 }
]
```

### `getQuota()`
```json
{
  "renewDate": "2026-11-30 23:59:59",
  "searchRemaining": 199,
  "searchLimit": 200,
  "detailRemaining": 0,
  "detailLimit": 0
}
```

---

## Penanganan Error

- **`[Getcontact 403024] You are not authorized to do this action...`**: Token belum terverifikasi melalui WhatsApp / SMS. Selesaikan verifikasi dengan `initAuth()` & `checkAuth()`.
- **`[Getcontact 403025] Authentication failed.`**: Sesi token kedaluwarsa atau `finalKey` tidak cocok dengan pasangan Diffie-Hellman. Lakukan registrasi ulang.
- **`[Getcontact 403] Rate Limit / Captcha`**: Kuota pencarian habis atau IP terkena batasan sementara dari server.

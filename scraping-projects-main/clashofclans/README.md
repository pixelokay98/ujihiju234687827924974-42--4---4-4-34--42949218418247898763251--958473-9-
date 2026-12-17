# Clash of Clans — Peta Fitur & Dokumentasi API

Proyek dokumentasi mengikuti pola proyek Spotify/YouTube Music: semua fitur
terpetakan jelas + sample respons nyata per fitur. Untuk game ini permukaan
resminya tunggal: **API developer Supercell** (`api.clashofclans.com/v1`).

## Status (2026-12-03)

| Fase | Status |
|---|---|
| Peta endpoint dari dokumentasi | **Tuntas** — 35 route, lihat `ENDPOINTS.md` |
| Sample data nyata | **Menunggu token** — semua endpoint butuh JWT portal yang terikat whitelist IP |
| Uji live / verifikasi route | **Terhalang whitelist IP** — lihat catatan di bawah |

## Fakta akses (terverifikasi 2026-12-03)

- API membalas 403 tanpa token (sesuai desain).
- IP keluar lingkungan Muse saat persiapan: **104.29.200.237** — masukkan
  IP ini sebagai allowed IP saat membuat key di portal. IP proxy bersama;
  bila berganti, gejalanya 403 access denied dan akan dilaporkan apa adanya.
- Spesifikasi OpenAPI resmi tidak publik: portal menerbitkan `swaggerUrl`
  per sesi login (dari bundle portal developer.clashofclans.com), jadi peta
  ini bersumber dari dokumentasi resmi yang distrukturkan + disilangkan
  dengan apis.io dan dlthub.
- Token bersifat jangka panjang dan per akun developer; buat key khusus
  proyek ini dan hapus dari portal setelah pengambilan sample selesai.
  Token dipakai lewat header saja, tidak disimpan di file proyek.

## Uji live — hasil akhir (2026-12-03)

Key dibuat user dan tersimpan aman lewat konektor `custom.clash-of-clans-api`
(token tidak pernah ditulis ke file proyek). Kredensial terbukti valid dan
terbawa benar, tetapi pengambilan sample **terhalang whitelist IP secara
struktural**: lingkungan eksekusi Muse mencapai api.clashofclans.com lewat
kolam egress bergilir raksasa — 60 probe menunjukkan 58 IP sumber berbeda di
rentang 87.81.224.0–87.81.244.x, hanya 1 probe (1,7%) kebetulan keluar lewat
IP yang ter-whitelist dan membalas HTTP 200. Portal Supercell hanya menerima
IP persis (tanpa CIDR/wildcard), jadi tidak ada key yang bisa menutup kolam
ini. Sample per route ditunda sampai jalur egress berubah; peta endpoint
sendiri sudah lengkap dari dokumentasi resmi (35/35 route berparameter).
Key boleh dihapus dari portal developer.clashofclans.com.

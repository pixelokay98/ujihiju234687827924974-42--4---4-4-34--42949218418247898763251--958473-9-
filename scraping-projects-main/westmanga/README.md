# WestManga Scraper

Mengambil seluruh data WestManga (v1.westmanga.my / v1.westmanga.top — dua mirror
dari SPA yang sama) lewat API resmi yang dipakai SPA-nya.

## Akses

API menolak IP datacenter, jadi semua permintaan lewat proxy residensial
Oxylabs dengan `curl_cffi` (impersonasi TLS Chrome) dan session id yang
berotasi. Kredensial proxy hanya lewat environment variable
(`WM_PROXY_USER` dengan placeholder `SESSID`, `WM_PROXY_PASS`) — tidak pernah
ditulis ke file.

Setiap sesi butuh visit-token: `GET /api/visit-token` menghasilkan token yang
dikirim sebagai header `X-WM-Visit` (kurang-lebih 40 permintaan per token;
scraper memperbarui di pemakaian ke-35).

## Peta endpoint

| Endpoint | Isi |
|---|---|
| `GET /api/contents?type=Comic\|All&page=N` | Katalog series (6.995 judul; `All` menyertakan 1 novel) |
| `GET /api/contents/genres` | Daftar genre |
| `GET /api/comic/{slug}` | Detail series + daftar chapter |
| `GET /api/v/{chapter-slug}` | Daftar URL gambar satu chapter |
| `GET /api/comment?path=comic/{slug}` | Komentar series (10/halaman, bersarang) |
| `GET /api/comment?path=view/{chapter-slug}` | Komentar chapter |
| `GET /api/chatbox` | Chat publik situs (±200 pesan) |
| `GET /api/bookmarks` | Bookmark akun (butuh login) |
| `GET /api/notifications` | Notifikasi akun (butuh login) |

## Skrip

- `westmanga_scraper.py` — fase `list | detail | pages | all`. Jumlah worker
  lewat `WM_WORKERS`. Semua fase resumable via file `.done`; fetch yang gagal
  **tidak** ditandai selesai (bug ini sempat menghilangkan 1.715 detail dan
  sudah diperbaiki + ditambal sampai 6.995/6.995).
- `dump_comments.py` — komentar semua series + chapter.
- `fetch_member.py`, `fetch_notifications.py` — data akun dari cookie sesi.

## Data (`data/`)

- `series_list.jsonl`, `series_detail.jsonl` — katalog + detail (6.995 series,
  ±330 ribu chapter).
- `chapter_pages.jsonl` — daftar URL gambar per chapter.
- `comments_series.jsonl`, `comments_chapters.jsonl` — komentar.
- `chatbox.json` — riwayat chatbox publik.
- `member/` — profil akun "akwila", 23 bookmark, 53 notifikasi.

## Temuan

- Auth member = cookie JWT HttpOnly `__Host-wm_at` berumur 30 menit.
  `POST /api/auth/refresh` ada tetapi refresh token-nya tidak terekspos di
  browser (localStorage/cookie/IndexedDB kosong), jadi pengambilan data
  member selalu butuh cookie segar.
- Tidak ada endpoint riwayat baca di server — riwayat bersifat lokal di
  browser pengguna (IndexedDB `WMDB5`).
- Katalog `type=Comic` melewatkan 1 novel; selalu pakai `type=All`.

## Status akhir — ditutup apa adanya (4 Desember 2026)

Proyek ditutup atas keputusan pemilik karena kuota proxy residensial Oxylabs
habis (proxy mulai menolak autentikasi, HTTP 407, sejak 4 Des ±10:33 WIB).

Yang TUNTAS:
- Katalog 6.995 series dan detail series 6.995/6.995 (329.882 chapter terdaftar)
- Data member: profil, 23 bookmark, 53 notifikasi
- Chatbox publik (200 pesan) dan daftar genre
- Komentar series untuk seluruh katalog

Yang SEBAGIAN (apa adanya, di arsip rilis `westmanga-data`):
- Daftar gambar chapter: 78.527 dari 329.882 chapter (23,8%)
- Komentar chapter: dump berhenti di tengah jalan; 66.606 baris komentar
  tersimpan di comments.jsonl (seri + chapter)

Catatan integritas: hitungan chapter_pages.jsonl (78.527) dan
series_detail.jsonl (6.995) terverifikasi sama persis dengan file .done-nya.
Untuk komentar, angka yang pasti adalah baris tersimpan di comments.jsonl;
file comments.done memakai pola lama yang menandai target selesai sebelum
fetch-nya diverifikasi, jadi tidak dipakai sebagai patokan.

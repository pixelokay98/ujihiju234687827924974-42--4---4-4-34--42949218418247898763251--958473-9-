#!/usr/bin/env python3
"""Penandatanganan WBI Bilibili (tanpa akun/cookie).

Algoritma sesuai JS resmi Bilibili:
- Ambil img_url & sub_url dari GET /x/web-interface/nav -> data.wbi_img.
  Nama berkas (tanpa ekstensi) masing-masing adalah img_key & sub_key.
- mixin_key = 32 karakter pertama dari (img_key + sub_key) yang
  dipermutasi dengan tabel standar 64 elemen di bawah.
- Untuk menandatangani: tambahkan wts (detik epoch), urutkan parameter
  berdasarkan kunci, buang karakter !'()* dari nilai, url-encode,
  w_rid = md5(query_string + mixin_key).

Pemakaian:
    from wbi import WbiSigner
    signer = WbiSigner()            # mengambil nav sekali
    params = signer.sign({"keyword": "naruto", "page": 1})
"""
import hashlib
import time
import urllib.parse

import requests

MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5,
    49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24,
    55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63,
    57, 62, 11, 36, 20, 34, 44, 52,
]

FILTER_CHARS = "!'()*"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.bilibili.com/",
    "Origin": "https://www.bilibili.com",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

NAV_URL = "https://api.bilibili.com/x/web-interface/nav"


def _key_from_url(url: str) -> str:
    """Nama berkas tanpa ekstensi dari URL wbi_img."""
    return url.rsplit("/", 1)[-1].split(".")[0]


def get_mixin_key(img_key: str, sub_key: str) -> str:
    raw = img_key + sub_key
    return "".join(raw[i] for i in MIXIN_KEY_ENC_TAB)[:32]


class WbiSigner:
    def __init__(self, session: requests.Session | None = None):
        self.session = session or requests.Session()
        self.session.headers.update(HEADERS)
        resp = self.session.get(NAV_URL, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        self.nav_payload = payload
        wbi_img = (payload.get("data") or {}).get("wbi_img") or {}
        self.img_key = _key_from_url(wbi_img.get("img_url", ""))
        self.sub_key = _key_from_url(wbi_img.get("sub_url", ""))
        if not self.img_key or not self.sub_key:
            raise RuntimeError("wbi_img tidak ditemukan di respons nav")
        self.mixin_key = get_mixin_key(self.img_key, self.sub_key)

    def sign(self, params: dict) -> dict:
        signed = {str(k): str(v) for k, v in params.items()}
        signed["wts"] = str(int(time.time()))
        items = []
        for key in sorted(signed):
            value = "".join(c for c in signed[key] if c not in FILTER_CHARS)
            items.append((key, value))
        query = urllib.parse.urlencode(items)
        signed["w_rid"] = hashlib.md5(
            (query + self.mixin_key).encode("utf-8")
        ).hexdigest()
        # Nilai yang dikirim harus nilai yang sudah difilter juga.
        return dict(items) | {"w_rid": signed["w_rid"]}


if __name__ == "__main__":
    signer = WbiSigner()
    print("nav code:", signer.nav_payload.get("code"))
    print("img_key:", signer.img_key)
    print("sub_key:", signer.sub_key)
    print("mixin_key:", signer.mixin_key)
    demo = signer.sign({"keyword": "naruto", "page": 1})
    print("contoh params bertanda tangan:", demo)

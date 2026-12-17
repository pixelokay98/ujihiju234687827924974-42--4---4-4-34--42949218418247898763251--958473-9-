#!/usr/bin/env python3
"""Ambil data member Komiku Plus milik sendiri (account + bookmark).
Kredensial dibaca dari stdin sebagai JSON {"code": "...", "token": "..."} — tidak disimpan di file/log.
Hasil: data/member/account_details.json, bookmarks.json, bookmarks.csv
"""
import csv, json, sys
from pathlib import Path

import requests

cred = json.load(sys.stdin)
API = "https://plus.komiku.org/api/mobile/v1.0"
H = {"User-Agent": "Mozilla/5.0", "x-package-name": "id.komiku.plus", "x-fcm-token": "null",
     "x-version-code": "5", "x-member-code": cred["code"], "x-mobile-token": cred["token"]}
out = Path(__file__).parent / "data" / "member"
out.mkdir(parents=True, exist_ok=True)

def get(path, params=None):
    r = requests.get(f"{API}/{path}", params=params, headers=H, timeout=30)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, {"raw": r.text[:300]}

st, acc = get("account/details")
print("account/details:", st, acc.get("code") if isinstance(acc, dict) else "?")
(out / "account_details.json").write_text(json.dumps(acc, ensure_ascii=False, indent=1))
if isinstance(acc, dict) and isinstance(acc.get("data"), dict):
    print("account data keys:", list(acc["data"].keys()))

st, bm = get("bookmark/list")
print("bookmark/list:", st, bm.get("code") if isinstance(bm, dict) else "?")
# CATATAN: endpoint ini mengabaikan semua parameter paginasi (page/offset/limit sudah diuji)
# dan selalu mengembalikan 100 bookmark terbaru yang sama, dengan paging.next_page selalu 2 (bug server).
# Jadi 100 item ini memang semua yang bisa diberikan API — UI web resminya pun tidak memaginasi.
(out / "bookmarks.json").write_text(json.dumps(bm, ensure_ascii=False, indent=1))
items = bm.get("data") if isinstance(bm, dict) else None
print("bookmark items:", len(items) if isinstance(items, list) else items)
if isinstance(items, list) and items:
    print("item keys:", list(items[0].keys()))
    keys = list(items[0].keys())
    with (out / "bookmarks.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for it in items:
            w.writerow({k: it.get(k) for k in keys})

for name, params in [("preview/series", {"series_id": 635053}),
                     ("preview/chapter", {"series_id": 635053, "chapter_id": 636263})]:
    st, pv = get(name, params)
    print(name, ":", st, str(pv)[:220])
    (out / f"{name.replace('/', '_')}_sample.json").write_text(json.dumps(pv, ensure_ascii=False, indent=1))

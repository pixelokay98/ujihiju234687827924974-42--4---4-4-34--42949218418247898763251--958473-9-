#!/usr/bin/env python3
"""Ambil data member Shinigami milik sendiri: bookmark, history, profile.
Token dibaca dari stdin (satu baris, JWT saja) — tidak pernah disimpan ke file.
Kirim sebagai header Authorization: Bearer <token> ke api.shinigami.io.
"""
import json, sys, time
from pathlib import Path
import requests

token = sys.stdin.read().strip()
OUT = Path(__file__).resolve().parent / "data" / "member"
OUT.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "DNT": "1", "Sec-GPC": "1",
     "Authorization": f"Bearer {token}"}
API = "https://api.shinigami.io"

def get(path, params=None):
    r = requests.get(API + path, params=params, headers=H, timeout=30)
    try: return r.status_code, r.json()
    except Exception: return r.status_code, {"raw": r.text[:300]}

def paginate(path):
    # Paginasi endpoint member ini berbasis cursor (meta.next_cursor);
    # parameter offset DIABAIKAN server (selalu halaman yang sama, has_next selalu true).
    items, cursor, seen_cursors = [], None, set()
    while True:
        p = {"limit": 100}
        if cursor: p["cursor"] = cursor
        st, d = get(path, p)
        print(path, "cursor", (cursor or "-")[:18], "->", st, flush=True)
        if st != 200 or not isinstance(d, dict): return items, st, d
        items += d.get("data") or []
        meta = d.get("meta") or {}
        cursor = meta.get("next_cursor")
        if not meta.get("has_next") or not cursor or cursor in seen_cursors: return items, st, d
        seen_cursors.add(cursor); time.sleep(0.3)

for name, path in [("bookmarks", "/v1/bookmark/list"), ("history", "/v1/history/list")]:
    items, st, last = paginate(path)
    (OUT / f"{name}.json").write_text(json.dumps({"count": len(items), "data": items}, ensure_ascii=False, indent=1))
    print(name, "total:", len(items), flush=True)
    if items:
        import csv, io
        keys = sorted({k for it in items if isinstance(it, dict) for k in it})
        with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
            for it in items: w.writerow({k: it.get(k) for k in keys})

for cand in ["/v1/user/profile", "/v1/user/me/profile"]:
    st, d = get(cand)
    print(cand, "->", st, str(d)[:200], flush=True)
    if st == 200:
        (OUT / "profile.json").write_text(json.dumps(d, ensure_ascii=False, indent=1)); break
print("DONE", flush=True)

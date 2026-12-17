#!/usr/bin/env python3
"""Ambil data member WestManga milik user sendiri.
JWT sesi dibaca dari STDIN (cookie __Host-wm_at), tidak pernah disimpan ke file/log.
Hasil (profil + bookmark + probe endpoint member) disimpan ke data/member/."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import westmanga_scraper as W

jwt = sys.stdin.read().strip()
if not jwt:
    sys.exit("JWT kosong")
OUT = W.DATA / "member"; OUT.mkdir(exist_ok=True)
st = W.new_session()
W.refresh_token(st)
H = dict(st["headers"]); H["X-WM-Visit"] = st["token"]
H["Cookie"] = f"__Host-wm_at={jwt}"
S = st["s"]

def get(path, params=None):
    r = S.get(W.BASE + path, params=params, headers=H)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, {"raw": r.text[:200]}

# bookmark: ikuti paginator
code, first = get("/api/bookmarks", {"page": 1})
print("bookmarks page1:", code, str(first)[:160], flush=True)
items = []
if code == 200:
    items += first.get("data") or []
    last = (first.get("paginator") or {}).get("last_page", 1)
    for p in range(2, last + 1):
        c, d = get("/api/bookmarks", {"page": p})
        if c == 200: items += d.get("data") or []
        time.sleep(0.3)
    (OUT / "bookmarks.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
    print(f"bookmarks total: {len(items)}", flush=True)

# probe endpoint member lain
probes = {}
for p in ["/api/histories", "/api/reading-history", "/api/reading-histories",
          "/api/notifications", "/api/user-settings", "/api/me", "/api/auth/user",
          "/api/user", "/api/settings", "/api/votes", "/api/chat/rooms"]:
    c, d = get(p)
    probes[p] = {"status": c, "sample": str(d)[:240]}
    print("probe", p, "->", c, flush=True)
    time.sleep(0.3)
(OUT / "member_probes.json").write_text(json.dumps(probes, ensure_ascii=False, indent=1))
print("SELESAI", flush=True)

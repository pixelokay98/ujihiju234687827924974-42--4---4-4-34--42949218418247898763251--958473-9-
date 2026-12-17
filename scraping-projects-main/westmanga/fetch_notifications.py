#!/usr/bin/env python3
"""Ambil notifikasi member WestManga (JWT dari stdin) + probe endpoint riwayat."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import westmanga_scraper as W

jwt = sys.stdin.read().strip()
st = W.new_session(); W.refresh_token(st)
H = dict(st["headers"]); H["X-WM-Visit"] = st["token"]; H["Cookie"] = f"__Host-wm_at={jwt}"
S = st["s"]
def get(path, params=None):
    r = S.get(W.BASE + path, params=params, headers=H)
    try: return r.status_code, r.json()
    except Exception: return r.status_code, {}

c, first = get("/api/notifications", {"page": 1})
items = first.get("data") or []
last = (first.get("paginator") or {}).get("last_page", 1)
total = (first.get("paginator") or {}).get("total")
for p in range(2, last + 1):
    cc, d = get("/api/notifications", {"page": p})
    if cc == 200: items += d.get("data") or []
    time.sleep(0.3)
(W.DATA / "member" / "notifications.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
print(f"notifications: {len(items)} (total server: {total}, {last} halaman)", flush=True)
for p in ["/api/reading", "/api/last-read", "/api/recent", "/api/user/reading",
          "/api/bookmark/history", "/api/activities", "/api/user/activities"]:
    cc, d = get(p)
    print("probe", p, "->", cc, str(d)[:100], flush=True)
    time.sleep(0.3)
print("SELESAI", flush=True)

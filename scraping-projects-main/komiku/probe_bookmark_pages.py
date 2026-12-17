#!/usr/bin/env python3
"""Probe perilaku paginasi bookmark/list: bandingkan page 1/2/3 dan varian offset."""
import json, sys
import requests

cred = json.load(sys.stdin)
API = "https://plus.komiku.org/api/mobile/v1.0"
H = {"User-Agent": "Mozilla/5.0", "x-package-name": "id.komiku.plus", "x-fcm-token": "null",
     "x-version-code": "5", "x-member-code": cred["code"], "x-mobile-token": cred["token"]}

def get(params):
    r = requests.get(f"{API}/bookmark/list", params=params, headers=H, timeout=30)
    d = r.json()
    items = d.get("data") or []
    ids = [x["series_id"] for x in items]
    return {"params": params, "n": len(items), "first": ids[:2], "last": ids[-2:], "paging": d.get("paging")}

for p in [{}, {"page": 1}, {"page": 2}, {"page": 3}, {"offset": 100}, {"limit": 200}, {"per_page": 200}]:
    try:
        print(get(p))
    except Exception as e:
        print(p, "ERROR", e)

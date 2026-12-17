#!/usr/bin/env python3
"""Probe tahap 3: tabel tambahan, RPC tanda tangan benar, edge functions, CDN pdf, fallback."""
import json, time, urllib.request, urllib.error

API = "https://api.bacagratis.com"
CDN = "https://cdn.bacagratis.com"
KEY = "sb_publishable_ezK0-R8nHeF9n59-6Ap3uw_MI2qFBOv"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"}
AUTH = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}
OUT = {}

def req(url, headers=None, method="GET", body=None):
    h = dict(UA); h.update(headers or {})
    data = json.dumps(body).encode() if body is not None else None
    if data: h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, headers=h, method=method, data=data)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read()
    except Exception as e:
        return None, {}, str(e).encode()

# tabel tambahan
for t in ["announcements", "ebook_ratings", "ebook_requests", "premium_orders", "premium_devices",
          "deleted_ebooks", "daily_visits", "visitor_sessions", "subscription_logs"]:
    st, hd, body = req(f"{API}/rest/v1/{t}?select=*&limit=2", {**AUTH, "Prefer": "count=exact"})
    OUT[f"table_{t}"] = (st, hd.get("Content-Range"), body[:250].decode("utf-8", "replace"))
    time.sleep(1)

# RPC tanda tangan benar
tests = [
    ("rpc_search_ebooks_fuzzy", {"query": "harry potter"}),
    ("rpc_get_ebooks_filtered_by_rating", {"min_rating": 4, "category_slug": None}),
    ("rpc_community_get_me", {}),
    ("rpc_admin_list_subscriptions", {}),
    ("rpc_finance_summary", {}),
]
for name, body in tests:
    fn = name.replace("rpc_", "")
    st, _, raw = req(f"{API}/rest/v1/rpc/{fn}", AUTH, method="POST", body=body)
    OUT[name] = (st, raw[:300].decode("utf-8", "replace"))
    time.sleep(1)

# satu baris ebook utuh -> simpan contoh
st, _, raw = req(f"{API}/rest/v1/ebooks?select=*&limit=1", AUTH)
OUT["ebook_sample_status"] = st
open("/home/hatch/workspace/bacagratis-scraper/data/sample_ebook.json", "wb").write(raw)
eb = json.loads(raw)[0]
OUT["ebook_columns"] = sorted(eb.keys())
EID, SLUG, DRIVE = eb["id"], eb["slug"], eb.get("drive_file_id", "")
OUT["ebook_sample_ids"] = (EID, SLUG, DRIVE)
time.sleep(1)

# edge function proxy-pdf (anon, pakai publishable key sbg Bearer spt frontend)
st, hd, raw = req(f"{API}/functions/v1/proxy-pdf?id={EID}", AUTH)
OUT["proxy_pdf_anon"] = (st, hd.get("Content-Type"), hd.get("Content-Length"), len(raw))
time.sleep(1)
st, hd, raw = req(f"{API}/functions/v1/proxy-cover?id={EID}", AUTH)
OUT["proxy_cover_anon"] = (st, hd.get("Content-Type"), len(raw))
time.sleep(1)

# CDN langsung: tebak nama file pdf dari drive_file_id "storage:<uuid>.pdf"
uuid_part = DRIVE.replace("storage:", "")
for cand in [uuid_part, f"{SLUG}.pdf", f"{EID}.pdf"]:
    st, hd, raw = req(f"{CDN}/pdfs/{cand}", method="HEAD")
    OUT[f"cdn_pdf_{cand}"] = (st, hd.get("Content-Type"), hd.get("Content-Length"))
    time.sleep(1)

# fallback JSON di CDN
for name in ["ebooks.json", "categories.json", "blog-posts.json", "settings.json"]:
    st, hd, raw = req(f"{CDN}/fallback/{name}")
    OUT[f"fallback_{name}"] = (st, hd.get("Content-Type"), len(raw))
    if st == 200:
        open(f"/home/hatch/workspace/bacagratis-scraper/data/fallback_{name}", "wb").write(raw)
    time.sleep(1)

print(json.dumps(OUT, indent=1, ensure_ascii=False, default=str))

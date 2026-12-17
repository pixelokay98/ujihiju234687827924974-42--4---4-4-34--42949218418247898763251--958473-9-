#!/usr/bin/env python3
"""Probe tahap 2 bacagratis: OpenAPI, tabel auth-gated, RPC, edge functions, CDN, auth settings."""
import json, time, urllib.request, urllib.error

API = "https://api.bacagratis.com"
KEY = "sb_publishable_ezK0-R8nHeF9n59-6Ap3uw_MI2qFBOv"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"}
OUT = {}

def req(url, headers=None, method="GET", body=None, save=None):
    h = dict(UA); h.update(headers or {})
    data = json.dumps(body).encode() if body is not None else None
    if data: h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, headers=h, method=method, data=data)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            raw = resp.read()
            if save:
                open(save, "wb").write(raw)
            return resp.status, resp.headers.get("Content-Range"), raw[:600]
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Range") if e.headers else None, e.read()[:600]
    except Exception as e:
        return None, None, str(e).encode()

AUTH = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}

# 1. OpenAPI spec PostgREST
st, _, body = req(f"{API}/rest/v1/", AUTH, save="/home/hatch/workspace/bacagratis-scraper/data/openapi.json")
OUT["openapi_root"] = (st, body[:200].decode("utf-8", "replace"))

# 2. Tabel yang kemungkinan auth-gated / write-only
for t in ["premium_wishlists", "premium_wishlist_albums", "page_views", "page_view_logs"]:
    st, cr, body = req(f"{API}/rest/v1/{t}?select=*&limit=2", {**AUTH, "Prefer": "count=exact"})
    OUT[f"table_{t}"] = (st, cr, body[:300].decode("utf-8", "replace"))
    time.sleep(1)

# 3. RPC publik kandidat
st, _, body = req(f"{API}/rest/v1/rpc/search_ebooks_fuzzy", AUTH, method="POST", body={"search_query": "harry", "limit_count": 3})
OUT["rpc_search_ebooks_fuzzy"] = (st, body[:400].decode("utf-8", "replace"))
time.sleep(1)
st, _, body = req(f"{API}/rest/v1/rpc/reader_monthly_leaderboard", AUTH, method="POST", body={})
OUT["rpc_reader_monthly_leaderboard"] = (st, body[:400].decode("utf-8", "replace"))
time.sleep(1)
st, _, body = req(f"{API}/rest/v1/rpc/community_notifications", AUTH, method="POST", body={})
OUT["rpc_community_notifications_anon"] = (st, body[:400].decode("utf-8", "replace"))
time.sleep(1)
st, _, body = req(f"{API}/rest/v1/rpc/has_role", AUTH, method="POST", body={"role": "admin"})
OUT["rpc_has_role_anon"] = (st, body[:300].decode("utf-8", "replace"))
time.sleep(1)

# 4. Auth settings (provider yang aktif)
st, _, body = req(f"{API}/auth/v1/settings", {"apikey": KEY})
OUT["auth_settings"] = (st, body[:600].decode("utf-8", "replace"))
time.sleep(1)
st, _, body = req(f"{API}/auth/v1/user", AUTH)
OUT["auth_user_anon"] = (st, body[:300].decode("utf-8", "replace"))
time.sleep(1)

# 5. Storage: daftar bucket (biasanya butuh service role)
st, _, body = req(f"{API}/storage/v1/bucket", AUTH)
OUT["storage_buckets_anon"] = (st, body[:300].decode("utf-8", "replace"))

print(json.dumps(OUT, indent=1, ensure_ascii=False))

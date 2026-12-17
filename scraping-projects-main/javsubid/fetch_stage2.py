#!/usr/bin/env python3
"""Stage 2: raw headers for totals; enumerate themevideo/v1 & videoscraper/v1 routes; try calls."""
import json, time, urllib.request, urllib.error, os

BASE = "https://javsubid.asia"
OUT = "/home/hatch/workspace/javsubid-scraper/data/samples"
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "application/json"}

def fetch(path, save=None):
    url = BASE + path
    req = urllib.request.Request(url, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read(); headers = r.headers; status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); headers = e.headers; status = e.code
    except Exception as e:
        print(f"ERR {path}: {e}"); return None, {}, 0
    time.sleep(1.0)
    if save:
        open(os.path.join(OUT, save), "wb").write(body)
    try:
        return json.loads(body.decode("utf-8", "replace")), headers, status
    except Exception:
        return body, headers, status

# 1) raw headers for posts totals
_, h, st = fetch("/wp-json/wp/v2/posts?per_page=1")
print("posts status", st)
for k in h.keys():
    print("  HDR", k, "=", h.get(k))

# 2) routes of interest from index
idx = json.load(open(os.path.join(OUT, "wp_index.json")))
routes = idx.get("routes", {})
for prefix in ("themevideo", "videoscraper", "iawp", "post-views-counter"):
    print(f"\n== routes under {prefix} ==")
    for r, spec in routes.items():
        if prefix in r:
            methods = spec.get("methods")
            args = list(spec.get("args", {}).keys()) if isinstance(spec.get("args"), dict) else spec.get("args")
            print(f"  {r} methods={methods} args={args}")

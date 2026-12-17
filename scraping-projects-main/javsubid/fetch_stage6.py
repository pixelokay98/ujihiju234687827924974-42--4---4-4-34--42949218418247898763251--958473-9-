#!/usr/bin/env python3
"""Stage 6: duplication check (same code in multiple posts?), per_page behaviour on detail endpoints."""
import json, time, urllib.request, urllib.error, os
from collections import Counter

BASE = "https://javsubid.asia"
OUT = "/home/hatch/workspace/javsubid-scraper/data/samples"
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "application/json"}

def fetch(path, save=None):
    req = urllib.request.Request(BASE + path, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read(); status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); status = e.code
    except Exception as e:
        print(f"ERR {path}: {e}"); return None, 0
    time.sleep(1.0)
    if save:
        open(os.path.join(OUT, save), "wb").write(body)
    try:
        return json.loads(body.decode("utf-8", "replace")), status
    except Exception:
        return body, status

# per_page=100 on /videos
d, st = fetch("/wp-json/themevideo/v1/videos?per_page=100&page=1")
print("videos?per_page=100:", st, "per_page=", d.get("per_page"), "len=", len(d.get("data", [])), "total_pages=", d.get("total_pages"))
codes1 = [v.get("code") for v in d.get("data", [])]
d2, st = fetch("/wp-json/themevideo/v1/videos?per_page=100&page=2")
codes2 = [v.get("code") for v in d2.get("data", [])]
allc = codes1 + codes2
dup = [c for c, n in Counter(allc).items() if n > 1]
print(f"sample 200 items: unique codes={len(set(allc))} dup_in_sample={dup}")

# search a few specific codes -> how many posts per code?
for code in codes1[:3]:
    d3, st = fetch(f"/wp-json/themevideo/v1/search?q={code}")
    print(f"search q={code}: total_posts={d3.get('total_posts') if isinstance(d3, dict) else d3}")
    if isinstance(d3, dict):
        for v in d3.get("data", [])[:1]:
            pass
    time.sleep(0.5)

# search one code fully with per_page to list categories of its posts
if codes1:
    code = codes1[0]
    d4, st = fetch(f"/wp-json/themevideo/v1/search?q={code}&per_page=10")
    if isinstance(d4, dict):
        print(f"search q={code}&per_page=10: per_page={d4.get('per_page')} total={d4.get('total_posts')}")
        for v in d4.get("data", []):
            print(f"   post id={v['id']} code={v.get('code')} genres={[g['slug'] for g in v.get('genres', [])]} quality={v.get('quality')}")

# genre detail per_page param
d5, st = fetch("/wp-json/themevideo/v1/genre/sub-indo?per_page=5&page=1")
print("\ngenre/sub-indo?per_page=5:", st, "per_page=", d5.get("per_page") if isinstance(d5, dict) else None, "len=", len(d5.get("data", [])) if isinstance(d5, dict) else None)
# actress detail per_page
d6, st = fetch("/wp-json/themevideo/v1/actress/matsumoto-ichika?per_page=5&page=1")
print("actress/matsumoto-ichika?per_page=5:", st, "per_page=", d6.get("per_page") if isinstance(d6, dict) else None, "len=", len(d6.get("data", [])) if isinstance(d6, dict) else None)

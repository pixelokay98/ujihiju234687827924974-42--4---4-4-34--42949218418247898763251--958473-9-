import json, time, urllib.request, urllib.error, os, sys

BASE = "https://arctic-shift.photon-reddit.com"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "samples")
UA = {"User-Agent": "reddit-scraper-audit/0.2 (sample fetcher, full mapping)"}

def get(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, json.loads(r.read().decode("utf-8"))

# pick a post id that actually has comments, from the earlier comments sample
link_id = None
try:
    prev = json.load(open(os.path.join(OUT, "comments_search_indonesia.json")))
    if prev.get("data"):
        link_id = prev["data"][0].get("link_id", "").replace("t3_", "")
except Exception:
    pass
if not link_id:
    link_id = "7cff0b"  # fallback: classic example post from upstream docs

jobs = [
    ("comments_tree.json",
     f"/api/comments/tree?link_id={link_id}&limit=100"),
    ("posts_aggregate_indonesia_monthly.json",
     "/api/posts/search/aggregate?aggregate=created_utc&frequency=month"
     "&subreddit=indonesia&after=2025-01-01"),
    ("time_series_global_posts_year.json",
     "/api/time_series?key=global/posts/count&precision=year"),
]

for fname, path in jobs:
    try:
        status, data = get(path)
        with open(os.path.join(OUT, fname), "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        payload = data.get("data") if isinstance(data, dict) else None
        n = len(payload) if isinstance(payload, list) else type(payload).__name__
        print(fname, "->", status, "items:", n)
    except urllib.error.HTTPError as e:
        print(fname, "-> HTTP", e.code, e.read()[:200])
        if e.code == 429:
            print("STOP: rate limited")
            sys.exit(1)
    except Exception as e:
        print(fname, "-> ERR", type(e).__name__, str(e)[:200])
    time.sleep(3)
print("done")

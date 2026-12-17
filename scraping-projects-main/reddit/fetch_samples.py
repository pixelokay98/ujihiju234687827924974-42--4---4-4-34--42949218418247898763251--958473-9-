import json, time, urllib.request, os, sys

BASE = "https://arctic-shift.photon-reddit.com"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "samples")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "reddit-scraper-audit/0.1 (sample fetcher)"}

def get(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        headers = {k: v for k, v in r.headers.items() if k.lower().startswith("x-ratelimit")}
        return r.status, headers, json.loads(r.read().decode("utf-8"))

jobs = [
    ("posts_search_indonesia.json", "/api/posts/search?subreddit=indonesia&limit=5&sort=desc"),
    ("comments_search_indonesia.json", "/api/comments/search?subreddit=indonesia&limit=5&sort=desc"),
    ("subreddits_search_prefix_indonesia.json", "/api/subreddits/search?subreddit_prefix=indonesia&limit=5"),
    ("users_search_spez.json", "/api/users/search?author=spez"),
    ("posts_search_author_spez.json", "/api/posts/search?author=spez&limit=5&sort=desc"),
]

first_post_id = None
for fname, path in jobs:
    try:
        status, rl, data = get(path)
        with open(os.path.join(OUT, fname), "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        n = len(data.get("data", [])) if isinstance(data, dict) else "?"
        print(fname, "->", status, "items:", n, "ratelimit:", rl)
        if fname.startswith("posts_search_indonesia") and data.get("data"):
            first_post_id = data["data"][0].get("id")
    except urllib.error.HTTPError as e:
        print(fname, "-> HTTP", e.code, e.read()[:200])
        if e.code == 429:
            print("STOP: rate limited")
            sys.exit(1)
    except Exception as e:
        print(fname, "-> ERR", type(e).__name__, str(e)[:200])
    time.sleep(2)

if first_post_id:
    time.sleep(2)
    try:
        status, rl, data = get(f"/api/posts/ids?ids={first_post_id}")
        with open(os.path.join(OUT, "posts_ids_lookup.json"), "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print("posts_ids_lookup.json ->", status, "id:", first_post_id, "items:", len(data.get("data", [])))
    except Exception as e:
        print("posts_ids_lookup -> ERR", type(e).__name__, str(e)[:200])
print("done")

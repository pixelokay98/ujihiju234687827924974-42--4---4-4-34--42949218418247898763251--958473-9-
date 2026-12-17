#!/usr/bin/env python3
"""Stage 3: fixed totals (case-insensitive headers) + themevideo/v1 endpoint calls."""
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

def total(path):
    _, h, st = fetch(path)
    return st, h.get("x-wp-total") or h.get("X-WP-Total")

print("== totals (fixed) ==")
for label, p in [
    ("posts", "/wp-json/wp/v2/posts?per_page=1"),
    ("pages", "/wp-json/wp/v2/pages?per_page=1"),
    ("media", "/wp-json/wp/v2/media?per_page=1"),
    ("blocks", "/wp-json/wp/v2/blocks?per_page=1"),
    ("navigation", "/wp-json/wp/v2/navigation?per_page=1"),
    ("rm_content_editor", "/wp-json/wp/v2/rm_content_editor?per_page=1"),
    ("categories", "/wp-json/wp/v2/categories?per_page=1"),
    ("tags", "/wp-json/wp/v2/tags?per_page=1"),
    ("wp_pattern_category", "/wp-json/wp/v2/wp_pattern_category?per_page=1"),
    ("comments", "/wp-json/wp/v2/comments?per_page=1"),
    ("users", "/wp-json/wp/v2/users?per_page=1"),
]:
    st, t = total(p)
    print(f"  {label}: status={st} total={t}")

print("\n== themevideo/v1 calls ==")
calls = [
    ("/wp-json/themevideo/v1", "tv_root.json"),
    ("/wp-json/themevideo/v1/stats", "tv_stats.json"),
    ("/wp-json/themevideo/v1/videos", "tv_videos.json"),
    ("/wp-json/themevideo/v1/latest", "tv_latest.json"),
    ("/wp-json/themevideo/v1/popular", "tv_popular.json"),
    ("/wp-json/themevideo/v1/random", "tv_random.json"),
    ("/wp-json/themevideo/v1/genres", "tv_genres.json"),
    ("/wp-json/themevideo/v1/actresses", "tv_actresses.json"),
    ("/wp-json/themevideo/v1/studios", "tv_studios.json"),
    ("/wp-json/themevideo/v1/labels", "tv_labels.json"),
    ("/wp-json/themevideo/v1/tags", "tv_tags.json"),
    ("/wp-json/themevideo/v1/search?keyword=abf", "tv_search.json"),
]
results = {}
for path, save in calls:
    data, h, st = fetch(path, save=save)
    results[path] = data
    if isinstance(data, dict):
        keys = list(data.keys())
        summ = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in list(data.items())[:8]}
        print(f"  {path}: {st} keys={keys} {summ}")
    elif isinstance(data, list):
        print(f"  {path}: {st} list len={len(data)} first_keys={list(data[0].keys()) if data and isinstance(data[0], dict) else data[:1]}")
    else:
        print(f"  {path}: {st} type={type(data)} preview={str(data)[:150]}")

# drill into one video + taxonomy detail endpoints
vid = None
vids = results.get("/wp-json/themevideo/v1/videos")
if isinstance(vids, dict):
    for k in ("videos", "data", "results", "items"):
        if isinstance(vids.get(k), list) and vids[k]:
            vid = vids[k][0]
            break
elif isinstance(vids, list) and vids:
    vid = vids[0]
print("\nsample video item:", json.dumps(vid, ensure_ascii=False)[:600] if vid else None)
if isinstance(vid, dict):
    vid_id = vid.get("id") or vid.get("slug")
    if vid_id is not None:
        d, h, st = fetch(f"/wp-json/themevideo/v1/video/{vid_id}", save="tv_video_detail.json")
        print(f"  /video/{vid_id}: {st}", json.dumps(d, ensure_ascii=False)[:400] if d else d)

for coll, key in [("genres", "genre"), ("actresses", "actress"), ("studios", "studio"), ("labels", "label")]:
    data = results.get(f"/wp-json/themevideo/v1/{coll}")
    items = None
    if isinstance(data, dict):
        for k in ("data", coll, "results", "items"):
            if isinstance(data.get(k), list):
                items = data[k]; break
    elif isinstance(data, list):
        items = data
    if items:
        print(f"  {coll}: count={len(items)} first={json.dumps(items[0], ensure_ascii=False)[:250]}")
        slug = items[0].get("slug") or items[0].get("name")
        if slug:
            d, h, st = fetch(f"/wp-json/themevideo/v1/{key}/{slug}", save=f"tv_{key}_detail.json")
            print(f"    /{key}/{slug}: {st}", (json.dumps(d, ensure_ascii=False)[:300] if d else d))

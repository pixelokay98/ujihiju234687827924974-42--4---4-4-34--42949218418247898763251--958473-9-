#!/usr/bin/env python3
"""Stage 5: full streams/downloads extraction; video-by-code; WP standard endpoint tests; mirror check."""
import json, time, urllib.request, urllib.error, os

BASE = "https://javsubid.asia"
OUT = "/home/hatch/workspace/javsubid-scraper/data/samples"
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "application/json"}

def fetch(path, save=None, base=BASE):
    url = base + path
    req = urllib.request.Request(url, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read(); headers = r.headers; status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); headers = e.headers; status = e.code
    except Exception as e:
        print(f"ERR {url}: {e}"); return None, {}, 0
    time.sleep(1.0)
    if save:
        open(os.path.join(OUT, save), "wb").write(body)
    try:
        return json.loads(body.decode("utf-8", "replace")), headers, status
    except Exception:
        return body, headers, status

d = json.load(open(os.path.join(OUT, "tv_video_detail.json")))["data"]
print("== FULL streams ==")
for s in d.get("streams", []):
    print("  ", json.dumps(s, ensure_ascii=False))
print("== FULL downloads ==")
for s in d.get("downloads", []):
    print("  ", json.dumps(s, ensure_ascii=False))
print("== trailer ==", json.dumps(d.get("trailer"), ensure_ascii=False))
print("== screenshots count ==", len(d.get("screenshots", [])), "related count ==", len(d.get("related", [])))
print("== keywords(tags) count ==", len(d.get("keywords", [])), "| series_list ==", json.dumps(d.get("series_list"), ensure_ascii=False)[:300])

# WP newest post content raw
p = json.load(open(os.path.join(OUT, "wp_post_newest.json")))[0]
print("\n== WP newest content.rendered (FULL) ==")
print(repr(p["content"]["rendered"]))
print("excerpt:", repr(p["excerpt"]["rendered"][:300]))
print("author:", p["author"], "| comment_status:", p["comment_status"], "| meta.iawp_total_views:", p["meta"].get("iawp_total_views"))

# video by code / slug
d2, h, st = fetch("/wp-json/themevideo/v1/video/IPZZ-993")
print("\ntv /video/IPZZ-993 (by code):", st, "id=", (d2.get("data") or {}).get("id") if isinstance(d2, dict) else d2)

# WP standard endpoints
d3, h, st = fetch("/wp-json/wp/v2/search?search=MIMK&per_page=3", save="wp_search.json")
print("\nwp/v2/search?search=MIMK:", st, "results:", len(d3) if isinstance(d3, list) else d3)
_, h, st = fetch("/wp-json/wp/v2/settings")
print("wp/v2/settings:", st)
u, h, st = fetch("/wp-json/wp/v2/users", save="wp_users.json")
print("wp/v2/users:", st, json.dumps(u, ensure_ascii=False)[:300] if u else u)
c, h, st = fetch("/wp-json/wp/v2/comments?per_page=3", save="wp_comments.json")
print("wp/v2/comments:", st, "n=", len(c) if isinstance(c, list) else c, json.dumps(c, ensure_ascii=False)[:250] if c else "")
_, h, st = fetch("/wp-json/")
print("oembed check skip; menus:", end=" ")
_, h, st = fetch("/wp-json/wp/v2/menus?per_page=1")
print(st)

# one Raw-category post via tv genre detail? categories: Raw id=979 -> use wp posts filter
rp, h, st = fetch("/wp-json/wp/v2/posts?per_page=1&categories=979", save="wp_post_rawcat.json")
if isinstance(rp, list) and rp:
    print("\nRaw-cat post id:", rp[0]["id"], "title:", rp[0]["title"]["rendered"][:80], "| content len:", len(rp[0]["content"]["rendered"]))

# mirrors: name check only
for dom in ("https://javsubid.bar", "https://javsubidn.tv"):
    dd, h, st = fetch("/wp-json/", base=dom)
    if isinstance(dd, dict):
        print(f"\nmirror {dom}: status={st} name={dd.get('name')!r} url={dd.get('url')!r} home={dd.get('home')!r} namespaces has themevideo: {'themevideo/v1' in (dd.get('namespaces') or [])}")
    else:
        print(f"\nmirror {dom}: status={st} non-dict")

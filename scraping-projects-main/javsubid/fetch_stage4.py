#!/usr/bin/env python3
"""Stage 4: inspect tv detail fields; 3 WP posts dissection; more endpoint tests."""
import json, time, re, urllib.request, urllib.error, os
from collections import Counter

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

# 1) tv video detail structure
d = json.load(open(os.path.join(OUT, "tv_video_detail.json")))
data = d.get("data", {})
print("== tv /video/{id} fields ==")
for k, v in data.items():
    s = json.dumps(v, ensure_ascii=False)
    print(f"  {k}: {s[:220]}")

vids = json.load(open(os.path.join(OUT, "tv_videos.json")))
item = vids["data"][0]
print("\n== tv list item fields ==", list(item.keys()))

stats = json.load(open(os.path.join(OUT, "tv_stats.json")))
print("\n== tv stats == ", {k: v for k, v in stats.items() if k != 'endpoints'})
print("stats endpoints listed:", stats.get("endpoints"))

# 2) tv search with q + per_page behaviour
d, h, st = fetch("/wp-json/themevideo/v1/search?q=ipzz&page=1", save="tv_search.json")
print("\ntv search?q=ipzz:", st, {k: (len(v) if isinstance(v, list) else v) for k, v in (d.items() if isinstance(d, dict) else [])})
d, h, st = fetch("/wp-json/themevideo/v1/videos?per_page=5&page=2")
print("tv videos?per_page=5&page=2:", st, "per_page=", d.get("per_page") if isinstance(d, dict) else None, "page=", d.get("page") if isinstance(d, dict) else None, "len=", len(d.get("data", [])) if isinstance(d, dict) else None)

# 3) WP categories with counts
cats, h, st = fetch("/wp-json/wp/v2/categories?per_page=100", save="wp_categories.json")
print("\n== WP categories ==")
if isinstance(cats, list):
    for c in cats:
        print(f"  id={c['id']} name={c['name']!r} slug={c['slug']} count={c['count']}")

# 4) three WP posts: newest, oldest, one from a different category
posts_new, h, st = fetch("/wp-json/wp/v2/posts?per_page=1", save="wp_post_newest.json")
posts_old, h, st = fetch("/wp-json/wp/v2/posts?per_page=1&orderby=date&order=asc", save="wp_post_oldest.json")
cat_ids = [c["id"] for c in cats] if isinstance(cats, list) else []
other = None
if len(cat_ids) > 1:
    # pick a post from the smallest non-primary category
    small = min(cats, key=lambda c: c["count"])
    other, h, st = fetch(f"/wp-json/wp/v2/posts?per_page=1&categories={small['id']}", save="wp_post_othercat.json")
    print("other-cat sample category:", small["name"], small["id"])

def dissect(post, label):
    if not post:
        print(f"\n-- {label}: none"); return
    p = post[0] if isinstance(post, list) else post
    print(f"\n== WP post [{label}] id={p.get('id')} date={p.get('date')} ==")
    print("  top-level fields:", list(p.keys()))
    print("  title:", (p.get("title") or {}).get("rendered", "")[:120])
    print("  categories:", p.get("categories"), "tags count:", len(p.get("tags") or []), "featured_media:", p.get("featured_media"))
    print("  meta keys:", list((p.get("meta") or {}).keys()) if isinstance(p.get("meta"), dict) else p.get("meta"))
    content = (p.get("content") or {}).get("rendered", "")
    print("  content length:", len(content))
    # info block patterns
    for pat in [r"<strong>([^<]{2,40})</strong>\s*:?\s*([^<]{0,120})", r"<b>([^<]{2,40})</b>\s*:?\s*([^<]{0,120})"]:
        for m in re.finditer(pat, content):
            print(f"    INFO {m.group(1).strip()!r}: {m.group(2).strip()[:100]!r}")
    iframes = re.findall(r"<iframe[^>]+src=[\"']([^\"']+)", content)
    print("  iframes:", iframes)
    hosts = Counter(re.findall(r"https?://([^/\"' ]+)", content))
    print("  hosts in content:", dict(hosts))
    anchors = re.findall(r"<a[^>]+href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", content, re.S)
    for href, txt in anchors[:25]:
        t = re.sub(r"<[^>]+>", "", txt).strip()[:40]
        print(f"    A {href[:110]!r} text={t!r}")
    imgs = re.findall(r"<img[^>]+src=[\"']([^\"']+)", content)
    print("  imgs:", imgs[:5])

if isinstance(posts_new, list): dissect(posts_new, "newest")
if isinstance(posts_old, list): dissect(posts_old, "oldest")
if other: dissect(other, "other-category")

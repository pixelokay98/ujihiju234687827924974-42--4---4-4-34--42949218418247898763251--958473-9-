#!/usr/bin/env python3
"""Stage 2: taxonomy terms, sample posts, standard endpoint tests, custom-namespace probe."""
import json, time
import urllib.request, urllib.error

BASE = "https://nekopoi.care"
NS = "F2fLJczDN8brzwYZ10yLkHopWiajORxHM7teaUIuJK3rAYx3RNAu44AXcTM7b191lMNRuNSDMg9sswLfIHH1Mb"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
OUT = "/home/hatch/workspace/nekopoi-scraper/data/samples"

def get(path, save=None):
    url = BASE + path
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
            status, hdrs = r.status, dict(r.headers)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        status, hdrs = e.code, dict(e.headers or {})
    except Exception as e:
        return None, 0, {}, str(e)
    if save:
        with open(f"{OUT}/{save}", "w") as f:
            f.write(body)
    time.sleep(1.2)
    try:
        return json.loads(body), status, hdrs, None
    except Exception:
        return body, status, hdrs, None

report = {}

# --- Taxonomy terms: totals + first page of terms ---
for tax in ("categories", "tags", "menus", "wp_pattern_category"):
    data, st, hdrs, _ = get(f"/wp-json/wp/v2/{tax}?per_page=100", save=f"terms_{tax}.json")
    report[f"terms_{tax}"] = {"status": st, "total": hdrs.get("X-WP-Total"),
                              "pages_at_100": hdrs.get("X-WP-TotalPages"),
                              "n_returned": len(data) if isinstance(data, list) else None}
    print(tax, st, hdrs.get("X-WP-Total"))

# --- Sample posts: newest, middle, oldest ---
newest, st, _, _ = get("/wp-json/wp/v2/posts?per_page=3", save="posts_newest3.json")
print("newest3", st)
mid, st, hdrs, _ = get("/wp-json/wp/v2/posts?per_page=1&page=4779", save="post_mid.json")
print("mid page4779", st)
oldest, st, _, _ = get("/wp-json/wp/v2/posts?per_page=3&order=asc", save="posts_oldest3.json")
print("oldest3", st)

# --- Standard endpoint tests ---
tests = {
    "search": "/wp-json/wp/v2/search?search=naruto&per_page=5",
    "media_list": "/wp-json/wp/v2/media?per_page=2",
    "users": "/wp-json/wp/v2/users?per_page=5",
    "users_me": "/wp-json/wp/v2/users/me",
    "settings": "/wp-json/wp/v2/settings",
    "comments": "/wp-json/wp/v2/comments?per_page=3",
    "statuses": "/wp-json/wp/v2/statuses",
    "oembed": "/wp-json/oembed/1.0/embed?url=https://nekopoi.care/",
}
tres = {}
for name, path in tests.items():
    data, st, hdrs, err = get(path, save=f"test_{name}.json")
    if isinstance(data, list):
        desc = f"list[{len(data)}]"
    elif isinstance(data, dict):
        desc = "dict keys: " + ",".join(list(data.keys())[:10])
    elif isinstance(data, str):
        desc = "text: " + data[:120].replace("\n", " ")
    else:
        desc = str(data)[:120]
    tres[name] = {"status": st, "desc": desc, "err": err}
    print(name, st, desc[:100])
report["endpoint_tests"] = tres

# --- Custom namespace probes (GET only) ---
probes = {
    "custom_root": f"/wp-json/{NS}/api",
    "custom_all": f"/wp-json/{NS}/api/all",
    "custom_recent": f"/wp-json/{NS}/api/recent",
    "custom_series": f"/wp-json/{NS}/api/series",
    "custom_genres": f"/wp-json/{NS}/api/genres",
    "custom_comingsoon": f"/wp-json/{NS}/api/comingsoon",
    "custom_update": f"/wp-json/{NS}/api/update",
    "custom_alllist": f"/wp-json/{NS}/api/alllist",
}
pres = {}
for name, path in probes.items():
    data, st, hdrs, err = get(path, save=f"{name}.json")
    if isinstance(data, list):
        desc = f"list[{len(data)}]"
        if data and isinstance(data[0], dict):
            desc += " item keys: " + ",".join(list(data[0].keys())[:15])
    elif isinstance(data, dict):
        desc = "dict keys: " + ",".join(list(data.keys())[:15])
    elif isinstance(data, str):
        desc = "text: " + data[:150].replace("\n", " ")
    else:
        desc = str(data)[:150]
    pres[name] = {"status": st, "desc": desc, "err": err}
    print(name, st, desc[:130])
report["custom_probes"] = pres

with open(f"{OUT}/_stage2_report.json", "w") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print("DONE stage2")

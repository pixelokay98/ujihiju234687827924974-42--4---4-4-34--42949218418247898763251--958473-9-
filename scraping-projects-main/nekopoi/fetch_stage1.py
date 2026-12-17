#!/usr/bin/env python3
"""Fetch WP REST index, types, taxonomies, and per-type totals for nekopoi.care."""
import json, time, sys
import urllib.request, urllib.error

BASE = "https://nekopoi.care"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
OUT = "/home/hatch/workspace/nekopoi-scraper/data/samples"

def get(path, save=None, headers_out=None):
    url = BASE + path
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
            status = r.status
            hdrs = dict(r.headers)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        status = e.code
        hdrs = dict(e.headers or {})
    except Exception as e:
        return None, 0, {}, str(e)
    if headers_out is not None:
        headers_out.update(hdrs)
    if save:
        with open(f"{OUT}/{save}", "w") as f:
            f.write(body)
    time.sleep(1.2)
    try:
        return json.loads(body), status, hdrs, None
    except Exception:
        return body, status, hdrs, None

report = {}

# 1. Full index
index, st, _, _ = get("/wp-json/", save="wp_index.json")
print("index status", st)
if isinstance(index, dict):
    report["name"] = index.get("name")
    report["description"] = index.get("description")
    report["namespaces"] = index.get("namespaces")
    routes = index.get("routes", {})
    report["route_count"] = len(routes)
    report["routes"] = sorted(routes.keys())

# 2. Types
types, st, _, _ = get("/wp-json/wp/v2/types", save="wp_types.json")
print("types status", st)
type_list = []
if isinstance(types, dict):
    for slug, t in types.items():
        type_list.append({
            "slug": slug,
            "name": t.get("name"),
            "rest_base": t.get("rest_base"),
            "hierarchical": t.get("hierarchical"),
            "taxonomies": t.get("taxonomies"),
        })
report["types"] = type_list

# 3. Taxonomies
tax, st, _, _ = get("/wp-json/wp/v2/taxonomies", save="wp_taxonomies.json")
print("taxonomies status", st)
tax_list = []
if isinstance(tax, dict):
    for slug, t in tax.items():
        tax_list.append({
            "slug": slug,
            "name": t.get("name"),
            "rest_base": t.get("rest_base"),
            "types": t.get("types"),
            "hierarchical": t.get("hierarchical"),
        })
report["taxonomies"] = tax_list

# 4. Totals per public post type (X-WP-Total with per_page=1)
totals = {}
for t in type_list:
    rb = t["rest_base"]
    _, st, hdrs, err = get(f"/wp-json/wp/v2/{rb}?per_page=1")
    totals[rb] = {"status": st, "total": hdrs.get("X-WP-Total"), "total_pages_pp1": hdrs.get("X-WP-TotalPages"), "err": err}
    print("total", rb, st, hdrs.get("X-WP-Total"))
report["totals"] = totals

with open("/home/hatch/workspace/nekopoi-scraper/data/samples/_stage1_report.json", "w") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print("DONE stage1")

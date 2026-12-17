#!/usr/bin/env python3
"""JavSubID audit - stage 1: wp-json index, types, taxonomies, totals."""
import json, time, sys, urllib.request, urllib.error, os

BASE = "https://javsubid.asia"
OUT = "/home/hatch/workspace/javsubid-scraper/data/samples"
os.makedirs(OUT, exist_ok=True)

HDRS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
}

def fetch(path, save=None, raw=False):
    url = BASE + path
    req = urllib.request.Request(url, headers=HDRS)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            headers = dict(r.headers.items())
            status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); headers = dict(e.headers.items()) if e.headers else {}; status = e.code
    except Exception as e:
        print(f"ERR {path}: {e}")
        return None, {}, 0
    time.sleep(1.0)
    if save:
        with open(os.path.join(OUT, save), "wb") as f:
            f.write(body)
    if raw:
        return body, headers, status
    try:
        return json.loads(body.decode("utf-8", "replace")), headers, status
    except Exception:
        return body, headers, status

def main():
    idx, h, st = fetch("/wp-json/", save="wp_index.json")
    print("index status:", st)
    if isinstance(idx, dict):
        print("name:", idx.get("name"), "| desc:", idx.get("description"))
        print("namespaces:", idx.get("namespaces"))
        routes = idx.get("routes", {})
        print("total routes:", len(routes))
        # group routes by namespace prefix
        from collections import Counter
        c = Counter()
        for r in routes:
            parts = [p for p in r.split("/") if p]
            ns = "/".join(parts[:2]) if len(parts) >= 2 else parts[0] if parts else ""
            c[ns] += 1
        for ns, n in c.most_common():
            print(f"  ns {ns}: {n} routes")

    types, h, st = fetch("/wp-json/wp/v2/types", save="wp_types.json")
    print("\ntypes status:", st)
    type_slugs = []
    if isinstance(types, dict):
        for slug, t in types.items():
            type_slugs.append((slug, t.get("rest_base", slug)))
            print(f"  type {slug}: rest_base={t.get('rest_base')} hierarchical={t.get('hierarchical')}")

    # totals per type
    print("\n-- totals per type --")
    for slug, rb in type_slugs:
        _, hh, s = fetch(f"/wp-json/wp/v2/{rb}?per_page=1")
        print(f"  {rb}: status={s} X-WP-Total={hh.get('X-WP-Total')} X-WP-TotalPages={hh.get('X-WP-TotalPages')}")

    tax, h, st = fetch("/wp-json/wp/v2/taxonomies", save="wp_taxonomies.json")
    print("\ntaxonomies status:", st)
    tax_slugs = []
    if isinstance(tax, dict):
        for slug, t in tax.items():
            tax_slugs.append((slug, t.get("rest_base", slug), t.get("types")))
            print(f"  tax {slug}: rest_base={t.get('rest_base')} types={t.get('types')} hierarchical={t.get('hierarchical')}")

    print("\n-- term counts per taxonomy --")
    for slug, rb, _ in tax_slugs:
        _, hh, s = fetch(f"/wp-json/wp/v2/{rb}?per_page=1")
        print(f"  {rb}: status={s} X-WP-Total={hh.get('X-WP-Total')}")

if __name__ == "__main__":
    main()

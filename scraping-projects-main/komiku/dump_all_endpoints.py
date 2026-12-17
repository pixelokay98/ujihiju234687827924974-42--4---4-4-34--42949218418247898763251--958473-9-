#!/usr/bin/env python3
"""
Dump SEMUA endpoint GET tanpa parameter dari WP REST API komiku.org.

- Daftar route diambil dari index https://komiku.org/wp-json/
- Route koleksi (ada header X-WP-TotalPages) di-paginasi per_page=100 sampai habis
- Route objek tunggal disimpan apa adanya
- Yang butuh auth / parameter wajib akan tercatat statusnya di manifest (401/403/400)
- Hasil: data/endpoints/<route>.json + data/endpoints/manifest.csv

Dilewati (dicatat di manifest):
- /wp/v2/posts  -> sedang diambil komiku_scraper.py (439.696 chapter) ke chapters_api.jsonl
- /wp/v2/search -> total 447.984 (duplikat posts+pages+manga), hanya diambil halaman 1 sebagai sampel
"""
import csv, json, sys, time
from pathlib import Path

import requests

BASE = "https://komiku.org"
OUT = Path(__file__).parent / "data" / "endpoints"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
SKIP_FULL = {"/wp/v2/posts": "sedang diambil scraper utama -> chapters_api.jsonl",
             "/wp/v2/search": "total 447.984, duplikat posts/pages/manga — sampel 1 halaman saja"}
EXTRA_PARAMS = {"/oembed/1.0/embed": {"url": "https://komiku.org/"},
                "/oembed/1.0/proxy": {"url": "https://komiku.org/"}}

s = requests.Session(); s.headers.update(HEADERS)

def slug(route):
    return route.strip("/").replace("/", "_") or "root"

def dump(route):
    url = BASE + "/wp-json" + (route if route != "/" else "/")
    params = dict(EXTRA_PARAMS.get(route, {}))
    note, items, status, total, pages = "", None, 0, "", 0
    try:
        if route in SKIP_FULL:
            params.update({"per_page": 1, "page": 1})
            r = s.get(url, params=params, timeout=30)
            status = r.status_code; total = r.headers.get("X-WP-Total", "")
            note = SKIP_FULL[route]
            items = r.json() if status == 200 else {"error": r.text[:300]}
            pages = 1 if status == 200 else 0
        else:
            params.update({"per_page": 100, "page": 1})
            r = s.get(url, params=params, timeout=30)
            status = r.status_code
            total = r.headers.get("X-WP-Total", "")
            total_pages = int(r.headers.get("X-WP-TotalPages", 1) or 1)
            if status == 200 and total_pages > 1 and isinstance(r.json(), list):
                items = list(r.json()); pages = 1
                for p in range(2, total_pages + 1):
                    params["page"] = p
                    rp = s.get(url, params=params, timeout=30)
                    if rp.status_code != 200:
                        note = f"berhenti di halaman {p}: HTTP {rp.status_code}"; break
                    items += rp.json(); pages = p
                    time.sleep(0.2)
            else:
                items = r.json() if r.headers.get("Content-Type", "").startswith("application/json") else {"raw": r.text[:2000]}
                pages = 1 if status == 200 else 0
                if status >= 400:
                    note = str(items)[:200] if isinstance(items, dict) else ""
    except Exception as e:
        status, note, items = 0, f"error: {e}", None
    fname = ""
    if items is not None:
        f = OUT / f"{slug(route)}.json"
        f.write_text(json.dumps(items, ensure_ascii=False, indent=1))
        fname = f.name
    count = len(items) if isinstance(items, list) else (1 if items else 0)
    print(f"{status} {route} items={count} total={total} pages={pages} {note[:80]}")
    return {"route": route, "status": status, "total_header": total, "items_saved": count,
            "pages_fetched": pages, "file": fname, "note": note}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    idx = s.get(BASE + "/wp-json/", timeout=30).json()
    (OUT / "_index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1))
    routes = []
    for route, info in idx["routes"].items():
        if "(?P<" in route:
            continue
        methods = []
        for ep in info.get("endpoints", []):
            methods += ep.get("methods", [])
        if "GET" in methods:
            routes.append(route)
    print(f"{len(routes)} route GET tanpa parameter")
    rows = []
    for route in sorted(routes):
        rows.append(dump(route))
        time.sleep(0.2)
    # route berparameter: catat jumlahnya di manifest sebagai info
    templated = [r for r in idx["routes"] if "(?P<" in r]
    with (OUT / "manifest.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["route", "status", "total_header", "items_saved", "pages_fetched", "file", "note"])
        w.writeheader(); w.writerows(rows)
    (OUT / "templated_routes.txt").write_text("\n".join(sorted(templated)))
    ok = sum(1 for r in rows if r["status"] == 200)
    print(f"\nSelesai: {ok}/{len(rows)} route berhasil (200). Route berparameter ({{id}} dll): {len(templated)} — daftar di templated_routes.txt")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Dump ekstra: (1) sitemap tree WordPress, (2) analytics.komiku.org

1) Sitemap: index https://komiku.org/sitemap.xml (249 sub-sitemap) disimpan.
   Sub-sitemap mengarah ke secure.komikid.org yang memblokir IP datacenter (403 Cloudflare)
   -> status tiap file dicatat di sitemaps/manifest.csv. Isi sub-sitemap pada dasarnya
   daftar URL+lastmod yang sama dengan data dari API/sitemap custom yang sudah diambil.

2) Analytics (https://analytics.komiku.org):
   - /api/active                       -> analytics/active.json (snapshot user online dll)
   - /api/w/popunder-1                 -> analytics/popunder.js (script iklan, disimpan mentah)
   - /api/popular?period=daily|weekly|monthly|total&scope=series|chapter (paginasi limit=100)
                                       -> analytics/popular_<period>_<scope>.json
   - /api/views?idSeries=<id>         -> analytics/views_series.jsonl (resumable, views_series.done)
     untuk semua idSeries unik yang muncul di popular (series & chapter).
     Views per idChapter (439 ribu) TIDAK diambil di sini — skala sama dengan scrape gambar chapter.
"""
import csv, json, sys, time
from pathlib import Path

import requests

ROOT = Path(__file__).parent
DATA = ROOT / "data"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
AN = "https://analytics.komiku.org"
s = requests.Session(); s.headers.update(HEADERS)

# ---------- SITEMAP ----------
def dump_sitemaps():
    out = DATA / "sitemaps"; out.mkdir(parents=True, exist_ok=True)
    r = s.get("https://komiku.org/sitemap.xml", timeout=30)
    (out / "sitemap_index.xml").write_bytes(r.content)
    import re
    subs = re.findall(r"<loc>([^<]+)</loc>", r.text)
    print(f"Sitemap index: {len(subs)} sub-sitemap")
    rows = []
    for u in subs:
        name = u.split("/")[-1]
        status, count = 0, 0
        try:
            rr = s.get(u, timeout=20)
            status = rr.status_code
            if status == 200:
                (out / name).write_bytes(rr.content)
                count = rr.text.count("<loc>")
        except Exception as e:
            status = f"error: {e}"
        rows.append({"file": name, "url": u, "status": status, "url_count": count})
        print(f"  {status} {name} ({count} url)")
        time.sleep(0.1)
    with (out / "manifest.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "url", "status", "url_count"]); w.writeheader(); w.writerows(rows)
    ok = sum(1 for x in rows if x["status"] == 200)
    print(f"Sitemap selesai: {ok}/{len(rows)} berhasil diunduh")

# ---------- ANALYTICS ----------
def get_json(url, params=None, retries=3):
    for i in range(retries):
        try:
            r = s.get(url, params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
            time.sleep(2 * (i + 1))
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def dump_analytics():
    out = DATA / "analytics"; out.mkdir(parents=True, exist_ok=True)
    act = get_json(f"{AN}/api/active")
    if act:
        (out / "active.json").write_text(json.dumps(act, ensure_ascii=False, indent=1)); print("active:", act)
    try:
        r = s.get(f"{AN}/api/w/popunder-1", timeout=30)
        (out / "popunder.js").write_bytes(r.content); print(f"popunder: {r.status_code} {len(r.content)} bytes")
    except Exception as e:
        print("popunder gagal:", e)
    series_ids = set()
    for period in ["daily", "weekly", "monthly", "total"]:
        for scope in ["series", "chapter"]:
            items, offset = [], 0
            while True:
                d = get_json(f"{AN}/api/popular", {"period": period, "scope": scope, "limit": 100, "offset": offset})
                if not d or not d.get("items"):
                    break
                items += d["items"]
                for it in d["items"]:
                    if it.get("idSeries"):
                        series_ids.add(it["idSeries"])
                if len(d["items"]) < 100:
                    break
                offset += 100
                time.sleep(0.2)
            (out / f"popular_{period}_{scope}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
            print(f"popular {period}/{scope}: {len(items)} item")
    print(f"idSeries unik dari popular: {len(series_ids)}")
    done_path = out / "views_series.done"
    done = set(done_path.read_text().splitlines()) if done_path.exists() else set()
    todo = [i for i in sorted(series_ids) if str(i) not in done]
    print(f"views per series: sudah {len(done)}, akan diproses {len(todo)}")
    with (out / "views_series.jsonl").open("a") as jf:
        for n, sid in enumerate(todo, 1):
            d = get_json(f"{AN}/api/views", {"idSeries": sid})
            if d:
                jf.write(json.dumps(d, ensure_ascii=False) + "\n"); jf.flush()
            with done_path.open("a") as df:
                df.write(f"{sid}\n")
            if n % 200 == 0:
                print(f"  views {n}/{len(todo)}")
            time.sleep(0.3)
    print("Analytics selesai.")

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "sitemaps"):
        dump_sitemaps()
    if which in ("all", "analytics"):
        dump_analytics()

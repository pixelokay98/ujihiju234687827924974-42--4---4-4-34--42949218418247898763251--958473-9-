#!/usr/bin/env python3
"""Scraper metadata katalog publik Otakudesu (otakudesu.digital).

Hanya metadata katalog: slug, judul, tipe, tahun, genre pertama pada kartu,
jumlah episode tertera. TIDAK mengambil tautan stream/download.
Resumable per halaman /all, dedupe per slug, jeda sopan, berhenti pada 429.
"""
import argparse, html, json, os, re, sys, time, urllib.error, urllib.request

BASE = "https://otakudesu.digital"
UA = "nyx-projects-scraping-projects/1.0 (audit metadata katalog publik)"

CARD = re.compile(r'class="anime-card" data-anime="([a-z0-9-]+)"(.*?)</article>', re.S)

def parse_cards(page_html):
    items = []
    for slug, seg in CARD.findall(page_html):
        title = re.search(r'class="anime-name" title="([^"]*)"', seg)
        typ = re.search(r'class="anime-type">([^<]*)<', seg)
        year = re.search(r'href="/tahun/(\d{4})"', seg)
        genres = re.findall(r'href="/genre/([a-z-]+)"[^>]*>([^<]*)<', seg)
        eps = re.search(r'class="total-count">(\d+)<', seg)
        items.append({
            "slug": slug,
            "title": html.unescape(title.group(1)) if title else None,
            "type": typ.group(1) if typ else None,
            "year": int(year.group(1)) if year else None,
            "genres": [g[1] for g in genres],
            "episodes_listed": int(eps.group(1)) if eps else None,
            "url": f"{BASE}/anime/{slug}",
        })
    return items

def last_page(page_html):
    pages = [int(p) for p in re.findall(r'href="/all\?page=(\d+)"', page_html)]
    return max(pages) if pages else 1

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def harvest(base=BASE, data_dir="data", delay=1.2, max_pages=None, fetch_fn=None):
    fetch_fn = fetch_fn or fetch
    os.makedirs(data_dir, exist_ok=True)
    out_path = os.path.join(data_dir, "catalog.jsonl")
    state_path = os.path.join(data_dir, "state.json")
    seen = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            try: seen.add(json.loads(line)["slug"])
            except Exception: pass
    state = {"next_page": 1, "total_pages": None}
    if os.path.exists(state_path):
        state.update(json.load(open(state_path)))
    page = state["next_page"]
    written = 0
    while True:
        if max_pages and page > max_pages: break
        if state["total_pages"] and page > state["total_pages"]: break
        url = f"{base}/all" + (f"?page={page}" if page > 1 else "")
        try:
            body = fetch_fn(url)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print(f"HTTP 429 di halaman {page}, berhenti bersih.", file=sys.stderr); break
            raise
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            print(f"Galat jaringan halaman {page}: {e}, berhenti bersih.", file=sys.stderr); break
        if state["total_pages"] is None:
            state["total_pages"] = last_page(body)
        with open(out_path, "a") as f:
            for item in parse_cards(body):
                if item["slug"] in seen: continue
                seen.add(item["slug"]); f.write(json.dumps(item, ensure_ascii=False) + "\n"); written += 1
        page += 1
        state["next_page"] = page
        json.dump(state, open(state_path, "w"))
        if state["total_pages"] and page > state["total_pages"]:
            open(os.path.join(data_dir, "catalog.done"), "w").write("done\n"); break
        if delay: time.sleep(delay)
    return written, len(seen), state

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.path.join(os.path.dirname(__file__), "data"))
    ap.add_argument("--delay", type=float, default=1.2)
    ap.add_argument("--max-pages", type=int)
    ap.add_argument("--base-url", default=BASE)
    a = ap.parse_args()
    w, total, state = harvest(a.base_url, a.data_dir, a.delay, a.max_pages)
    print(f"ditulis baru={w} total_slug={total} state={state}")

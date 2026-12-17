#!/usr/bin/env python3
"""Lengkapi celah dari perbandingan dgn scraper Pastebin:
   - /v1/manga/{id}/similar   -> data/similar.jsonl
   - /v1/manga/{id}/reviews   -> data/reviews.jsonl (cursor, hanya yg ber-review)
   - /v1/manga/recommendation/lists/{slug} -> data/recommendation_lists.json
Untuk katalog utama (1.000) + series tersembunyi (629). Resumable via data/extras.done.
"""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
V1 = "https://api.shinigami.io/v1"
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
LOCK = threading.Lock()

def get(path, params=None, tries=4):
    for i in range(tries):
        try:
            r = S.get(V1 + path, params=params, timeout=30)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 * (i + 1)); continue
            print(f"  ! {path} HTTP {r.status_code}", flush=True); return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def all_series_ids():
    ids = []
    for line in open(DATA / "series.jsonl", encoding="utf-8"):
        ids.append(json.loads(line)["manga_id"])
    hp = DATA / "hidden" / "hidden_ids.json"
    if hp.exists(): ids += json.loads(hp.read_text())
    return ids

def fetch_rec_lists():
    idx = json.loads((DATA / "manga_recommendations.json").read_text(encoding="utf-8"))
    slugs = [row["slug"] for row in idx.get("data") or []]
    out = {}
    for slug in slugs:
        d = get(f"/manga/recommendation/lists/{slug}")
        if d: out[slug] = d.get("data")
        time.sleep(0.15)
    (DATA / "recommendation_lists.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"recommendation lists: {len(out)} slug, total manga: {sum(len((v or {}).get('mangas') or []) for v in out.values())}", flush=True)

def main(workers=8):
    fetch_rec_lists()
    dp = DATA / "extras.done"
    done = set(dp.read_text().split()) if dp.exists() else set()
    ids = [i for i in all_series_ids() if i not in done]
    print(f"similar+reviews: {len(ids)} series tersisa", flush=True)
    fsim = open(DATA / "similar.jsonl", "a", encoding="utf-8")
    frev = open(DATA / "reviews.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    n = {"i": 0, "rev_series": 0, "rev_total": 0}
    def work(mid):
        d = get(f"/manga/{mid}/similar")
        mangas = ((d or {}).get("data") or {}).get("mangas") or []
        reviews, cursor = [], None
        while True:
            p = {"limit": 50}
            if cursor: p["cursor"] = cursor
            rd = get(f"/manga/{mid}/reviews", p)
            if not rd: break
            reviews += rd.get("data") or []
            meta = rd.get("meta") or {}
            cursor = meta.get("next_cursor")
            if not meta.get("has_next") or not cursor: break
            time.sleep(0.05)
        with LOCK:
            if mangas:
                fsim.write(json.dumps({"manga_id": mid, "count": len(mangas), "mangas": mangas}, ensure_ascii=False) + "\n"); fsim.flush()
            if reviews:
                frev.write(json.dumps({"manga_id": mid, "count": len(reviews), "reviews": reviews}, ensure_ascii=False) + "\n"); frev.flush()
                n["rev_series"] += 1; n["rev_total"] += len(reviews)
            fdone.write(mid + "\n"); fdone.flush(); n["i"] += 1
            if n["i"] % 400 == 0: print(f"  extras {n['i']}/{len(ids)}", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, ids))
    print(f"SELESAI: {n['rev_series']} series ber-review, total {n['rev_total']} review", flush=True)

if __name__ == "__main__":
    main()

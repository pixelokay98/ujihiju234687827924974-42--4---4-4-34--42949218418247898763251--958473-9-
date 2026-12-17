#!/usr/bin/env python3
"""Dump komentar level-SERIES Shinigami (page_key manga:{manga_id}) untuk katalog utama.
Run komentar awal hanya mengambil komentar chapter; yang ini melengkapinya.
Output: data/comments/series_comments.jsonl — resumable via series_comments.done.
"""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "comments"
API = "https://api.shinigami.io/comment/api/v2/comments"
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
LOCK = threading.Lock()

def get(params, tries=4):
    for i in range(tries):
        try:
            r = S.get(API, params=params, timeout=30)
            if r.status_code == 200: return r.json()
            time.sleep(2 * (i + 1))
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def main(workers=8):
    dp = OUT / "series_comments.done"
    done = set(dp.read_text().split()) if dp.exists() else set()
    ids = []
    for line in open(HERE / "data" / "series.jsonl", encoding="utf-8"):
        mid = json.loads(line)["manga_id"]
        if mid not in done: ids.append(mid)
    print(f"{len(ids)} series tersisa", flush=True)
    fout = open(OUT / "series_comments.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    n = {"i": 0, "com": 0, "total": 0}
    def work(mid):
        comments, offset, total = [], 0, None
        while True:
            d = get({"page_key": f"manga:{mid}", "offset": offset, "limit": 100})
            if d is None: break
            if total is None: total = d.get("count", 0)
            batch = d.get("comments") or []
            comments += batch
            if len(batch) < 100: break
            offset += 100; time.sleep(0.05)
        with LOCK:
            if total and comments:
                fout.write(json.dumps({"manga_id": mid, "count": total, "comments": comments},
                                      ensure_ascii=False) + "\n"); fout.flush()
                n["com"] += 1; n["total"] += total
            fdone.write(mid + "\n"); fdone.flush(); n["i"] += 1
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, ids))
    print(f"SELESAI: {n['com']} series berkomentar, total {n['total']} komentar", flush=True)

if __name__ == "__main__":
    main()

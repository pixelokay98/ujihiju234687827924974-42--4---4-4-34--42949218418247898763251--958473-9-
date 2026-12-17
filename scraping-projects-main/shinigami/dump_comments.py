#!/usr/bin/env python3
"""Dump komentar per chapter Shinigami dari API komentar (Cusdis-like):
   GET https://api.shinigami.io/comment/api/v2/comments?page_key=manga:{manga_id}:chapter:{chapter_id}&offset&limit
Format page_key ditemukan dari bundle JS SPA. Hanya chapter dengan komentar yang disimpan.
Resumable via data/comments/comments.done.
"""
import json, time
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = DATA / "comments"
OUT.mkdir(exist_ok=True)
API = "https://api.shinigami.io/comment/api/v2/comments"
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
DELAY = 0.15
S = requests.Session(); S.headers.update(H)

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
    import threading
    from concurrent.futures import ThreadPoolExecutor
    done = set()
    dp = OUT / "comments.done"
    if dp.exists(): done = set(dp.read_text().split())
    chapters = []
    for line in open(DATA / "chapters.jsonl", encoding="utf-8"):
        c = json.loads(line)
        if c["chapter_id"] not in done:
            chapters.append((c["manga_id"], c["chapter_id"]))
    print(f"{len(chapters)} chapter tersisa, {workers} worker", flush=True)
    fout = open(OUT / "comments.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    lock = threading.Lock()
    counter = {"n": 0, "com": 0}
    def work(mc):
        mid, cid = mc
        pk = f"manga:{mid}:chapter:{cid}"
        comments, offset, total = [], 0, None
        while True:
            d = get({"page_key": pk, "offset": offset, "limit": 100})
            if d is None: break
            if total is None: total = d.get("count", 0)
            batch = d.get("comments") or []
            comments += batch
            if len(batch) < 100: break
            offset += 100; time.sleep(0.05)
        with lock:
            if total and comments:
                fout.write(json.dumps({"manga_id": mid, "chapter_id": cid, "count": total,
                                       "comments": comments}, ensure_ascii=False) + "\n")
                fout.flush(); counter["com"] += 1
            fdone.write(cid + "\n"); fdone.flush()
            counter["n"] += 1
            if counter["n"] % 2000 == 0:
                print(f"  {counter['n']}/{len(chapters)}, {counter['com']} berkomentar", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, chapters))
    print(f"SELESAI: {counter['com']} chapter berkomentar", flush=True)

if __name__ == "__main__":
    main()

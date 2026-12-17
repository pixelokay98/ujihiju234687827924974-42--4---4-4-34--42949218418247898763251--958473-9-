#!/usr/bin/env python3
"""Ambil interaksi layanan komentar Shinigami yang ditemukan audit 2026-12-03:
   - /comment/api/v2/stats/top_posters?scope=manga:{id}&limit=100 -> data/top_posters.jsonl
   - /comment/api/v2/pages/reactions?page_key=... -> data/reactions.jsonl
     (page_key: manga:{id} series, manga:{id}:chapter:{cid} chapter, post:{id} post forum)
Resumable via data/interactions.done (kunci tp:{id} / rx:{page_key}).
"""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CV2 = "https://api.shinigami.io/comment/api/v2"
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
LOCK = threading.Lock()

def get(path, params, tries=4):
    for i in range(tries):
        try:
            r = S.get(CV2 + path, params=params, timeout=30)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 * (i + 1)); continue
            return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def series_ids():
    ids = []
    for line in open(DATA / "series.jsonl", encoding="utf-8"):
        ids.append(json.loads(line)["manga_id"])
    hp = DATA / "hidden" / "hidden_ids.json"
    if hp.exists(): ids += json.loads(hp.read_text())
    return ids

def chapter_keys():
    keys = []
    for f in [DATA / "chapters.jsonl", DATA / "hidden" / "chapters.jsonl"]:
        if f.exists():
            for line in open(f, encoding="utf-8"):
                c = json.loads(line)
                keys.append(f"manga:{c['manga_id']}:chapter:{c['chapter_id']}")
    return keys

def post_keys():
    keys = []
    p = DATA / "community" / "posts.jsonl"
    if p.exists():
        for line in open(p, encoding="utf-8"):
            keys.append(f"post:{json.loads(line)['post_id']}")
    return keys

def main(workers=10):
    dp = DATA / "interactions.done"
    done = set(dp.read_text().split()) if dp.exists() else set()
    sids = series_ids()
    tasks = []
    for mid in sids:
        if f"tp:{mid}" not in done: tasks.append(("tp", mid))
        if f"rx:manga:{mid}" not in done: tasks.append(("rx", f"manga:{mid}"))
    for pk in chapter_keys():
        if f"rx:{pk}" not in done: tasks.append(("rx", pk))
    for pk in post_keys():
        if f"rx:{pk}" not in done: tasks.append(("rx", pk))
    print(f"{len(tasks)} task interaksi tersisa", flush=True)
    ftp = open(DATA / "top_posters.jsonl", "a", encoding="utf-8")
    frx = open(DATA / "reactions.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    n = {"i": 0, "tp": 0, "rx": 0}
    def work(t):
        kind, key = t
        if kind == "tp":
            d = get("/stats/top_posters", {"scope": f"manga:{key}", "limit": 100})
            with LOCK:
                if d:
                    ftp.write(json.dumps({"manga_id": key, "data": d}, ensure_ascii=False) + "\n"); ftp.flush()
                    n["tp"] += 1
                fdone.write(f"tp:{key}\n"); fdone.flush()
        else:
            d = get("/pages/reactions", {"page_key": key})
            with LOCK:
                if d:
                    frx.write(json.dumps({"page_key": key, "data": d}, ensure_ascii=False) + "\n"); frx.flush()
                    n["rx"] += 1
                fdone.write(f"rx:{key}\n"); fdone.flush()
        with LOCK:
            n["i"] += 1
            if n["i"] % 5000 == 0: print(f"  interaksi {n['i']}/{len(tasks)}", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, tasks))
    print(f"SELESAI: top_posters {n['tp']}, reactions {n['rx']}", flush=True)

if __name__ == "__main__":
    main()

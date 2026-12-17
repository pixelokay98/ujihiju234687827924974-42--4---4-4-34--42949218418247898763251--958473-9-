#!/usr/bin/env python3
"""Ambil statistik views per chapter dari analytics.komiku.org:
   GET /api/views?idChapter={id1,id2,...} (maks 100 ID per request)
   -> data/analytics/views_chapters.jsonl (satu baris per chapter yang terdaftar)
chapter id dibaca dari data/chapters_api.jsonl (field "id").
Resumable via views_chapters.done (per batch, kunci = id pertama batch).
Batch yang gagal TIDAK ditandai selesai agar bisa dicoba lagi.
"""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = DATA / "analytics"; OUT.mkdir(exist_ok=True)
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
LOCK = threading.Lock()
BATCH = 100

def get(ids, tries=4):
    for i in range(tries):
        try:
            r = S.get("https://analytics.komiku.org/api/views",
                      params={"idChapter": ",".join(map(str, ids))}, timeout=60)
            if r.status_code == 200:
                d = r.json()
                if d.get("status"): return d.get("items", [])
                return []
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 * (i + 1)); continue
            return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def main(workers=6):
    dp = OUT / "views_chapters.done"
    done = set(dp.read_text().split()) if dp.exists() else set()
    ids = []
    for line in open(DATA / "chapters_api.jsonl", encoding="utf-8"):
        cid = json.loads(line).get("id")
        if cid: ids.append(int(cid))
    batches = [ids[i:i + BATCH] for i in range(0, len(ids), BATCH)]
    todo = [b for b in batches if str(b[0]) not in done]
    print(f"{len(ids)} chapter, {len(batches)} batch, {len(todo)} batch tersisa", flush=True)
    fout = open(OUT / "views_chapters.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    n = {"i": 0, "items": 0, "fail": 0}
    def work(b):
        items = get(b)
        with LOCK:
            if items is None:
                n["fail"] += 1
            else:
                for it in items:
                    fout.write(json.dumps(it, ensure_ascii=False) + "\n")
                fout.flush()
                n["items"] += len(items)
                fdone.write(str(b[0]) + "\n"); fdone.flush()
            n["i"] += 1
            if n["i"] % 100 == 0:
                print(f"  batch {n['i']}/{len(todo)} (items: {n['items']}, gagal: {n['fail']})", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    print(f"SELESAI: {n['items']} chapter terdaftar, {n['fail']} batch gagal", flush=True)

if __name__ == "__main__":
    main()

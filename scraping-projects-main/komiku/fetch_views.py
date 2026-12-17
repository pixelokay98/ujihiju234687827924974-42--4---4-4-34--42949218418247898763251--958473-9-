#!/usr/bin/env python3
"""Ambil statistik views per series dari analytics.komiku.org:
   GET /api/views?idSeries={series_id} -> data/analytics/views_series.jsonl
series_id dibaca dari data/series.jsonl (bertambah seiring fase series berjalan;
jalankan ulang untuk melengkapi sisanya). Resumable via views_series.done.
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

def get(sid, tries=4):
    for i in range(tries):
        try:
            r = S.get("https://analytics.komiku.org/api/views", params={"idSeries": sid}, timeout=30)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 * (i + 1)); continue
            return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def main(workers=6):
    dp = OUT / "views_series.done"
    done = set(dp.read_text().split()) if dp.exists() else set()
    ids = []
    for line in open(DATA / "series.jsonl", encoding="utf-8"):
        sid = json.loads(line).get("series_id")
        if sid and str(sid) not in done: ids.append(str(sid))
    print(f"{len(ids)} series tersisa", flush=True)
    fout = open(OUT / "views_series.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    n = {"i": 0, "ok": 0}
    def work(sid):
        d = get(sid)
        with LOCK:
            if d:
                fout.write(json.dumps({"series_id": sid, "data": d}, ensure_ascii=False) + "\n"); fout.flush()
                n["ok"] += 1
            fdone.write(sid + "\n"); fdone.flush(); n["i"] += 1
            if n["i"] % 1000 == 0: print(f"  views {n['i']}/{len(ids)}", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, ids))
    print(f"SELESAI: {n['ok']} series", flush=True)

if __name__ == "__main__":
    main()

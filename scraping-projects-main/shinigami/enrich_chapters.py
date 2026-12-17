#!/usr/bin/env python3
"""Perkaya data chapter Shinigami: ambil ULANG /v1/chapter/detail/{id} untuk semua
chapter (katalog utama + tersembunyi) dan simpan payload MENTAH lengkapnya —
termasuk field yang dulu dibuang di chapter_pages.jsonl: chapter.dims (dimensi
tiap gambar), base_url_low (URL resolusi rendah), view_count, thumbnail_image_url,
release_date, prev/next chapter.
Output: data/chapter_details_full.jsonl + data/hidden/chapter_details_full.jsonl
Resumable via *.full.done di folder masing-masing.
"""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BASE = "https://api.shinigami.io"
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json", "DNT": "1", "Sec-GPC": "1"})
LOCK = threading.Lock()

def get(path, tries=4):
    for i in range(tries):
        try:
            r = S.get(BASE + path, timeout=30)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 * (i + 1)); continue
            print(f"  ! {path} HTTP {r.status_code}", flush=True); return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def run(chapters_file, out_dir, label, workers=8):
    dp = out_dir / "chapter_details_full.done"
    done = set(dp.read_text().split()) if dp.exists() else set()
    ids = []
    for line in open(chapters_file, encoding="utf-8"):
        cid = json.loads(line)["chapter_id"]
        if cid not in done: ids.append(cid)
    print(f"[{label}] {len(ids)} chapter tersisa", flush=True)
    fout = open(out_dir / "chapter_details_full.jsonl", "a", encoding="utf-8")
    fdone = open(dp, "a")
    n = {"i": 0, "ok": 0}
    def work(cid):
        d = get(f"/v1/chapter/detail/{cid}")
        with LOCK:
            if d and d.get("data"):
                fout.write(json.dumps(d["data"], ensure_ascii=False) + "\n"); fout.flush()
                n["ok"] += 1
            fdone.write(cid + "\n"); fdone.flush()
            n["i"] += 1
            if n["i"] % 5000 == 0: print(f"  [{label}] {n['i']}/{len(ids)}", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, ids))
    print(f"[{label}] selesai: {n['ok']} payload lengkap", flush=True)

if __name__ == "__main__":
    import os
    W = int(os.environ.get("ENRICH_WORKERS", "8"))
    run(DATA / "chapters.jsonl", DATA, "utama", workers=W)
    run(DATA / "hidden" / "chapters.jsonl", DATA / "hidden", "tersembunyi", workers=W)
    print("DONE", flush=True)

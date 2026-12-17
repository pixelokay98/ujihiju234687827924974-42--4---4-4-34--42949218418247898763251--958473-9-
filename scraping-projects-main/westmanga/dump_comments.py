#!/usr/bin/env python3
"""
Dump komentar WestManga (ditemukan 2026-12-03):
  series : GET /api/comment?path=comic/{series-slug}&page=N
  chapter: GET /api/comment?path=view/{chapter-slug}&page=N
Respons berpaginator (10/halaman). Komentar bertingkat (children) ikut tersimpan.
Resumable via data/comments/comments.done (kunci s:{slug} / c:{chapter-slug}).
Fase chapter menunggu fase detail selesai (perlu daftar chapter dari series_detail.jsonl).
"""
import json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from westmanga_scraper import api_get, DATA, load_done, read_jsonl

OUT = DATA / "comments"; OUT.mkdir(exist_ok=True)
WORKERS = 8

class Sink:
    def __init__(self):
        self.fout = open(OUT / "comments.jsonl", "a", encoding="utf-8")
        self.fdone = open(OUT / "comments.done", "a")
        self.lock = threading.Lock(); self.n = 0; self.with_comments = 0
    def add(self, key, rec):
        with self.lock:
            if rec is not None:
                self.fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); self.fout.flush()
                self.with_comments += 1
            self.fdone.write(key + "\n"); self.fdone.flush(); self.n += 1

def fetch_all(path):
    comments, page, total = [], 1, None
    while True:
        d = api_get("/api/comment", {"path": path, "page": page})
        if not d: break
        comments += d.get("data") or []
        pag = d.get("paginator") or {}
        total = pag.get("total", len(comments))
        if page >= (pag.get("last_page") or 1): break
        page += 1; time.sleep(0.2)
    return total, comments

def main():
    done = load_done("comments/comments.done")
    sink = Sink()
    series = []
    seen = set()
    for it in read_jsonl("series.jsonl"):
        s = it.get("slug")
        if s and s not in seen and f"s:{s}" not in done:
            seen.add(s); series.append(s)
    print(f"komentar series: {len(series)} tersisa", flush=True)
    def work_series(slug):
        total, comments = fetch_all(f"comic/{slug}")
        rec = {"type": "series", "slug": slug, "count": total, "comments": comments} if comments else None
        sink.add(f"s:{slug}", rec)
        if sink.n % 500 == 0: print(f"  series {sink.n}/{len(series)}, {sink.with_comments} berkomentar", flush=True)
        time.sleep(0.3)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(work_series, series))
    print(f"komentar series selesai: {sink.with_comments} series berkomentar", flush=True)

    # tunggu fase detail selesai agar daftar chapter lengkap
    while True:
        det = load_done("detail.done")
        if len(det) >= 6994: break
        print(f"  menunggu detail: {len(det)}/6994", flush=True)
        time.sleep(60)
    chapters, seen = [], set()
    for d in read_jsonl("series_detail.jsonl"):
        for c in d.get("chapters") or []:
            s = c.get("slug")
            if s and s not in seen and f"c:{s}" not in done:
                seen.add(s); chapters.append((d.get("slug"), s))
    print(f"komentar chapter: {len(chapters)} tersisa", flush=True)
    base_n, base_wc = sink.n, sink.with_comments
    def work_chapter(t):
        mslug, cslug = t
        total, comments = fetch_all(f"view/{cslug}")
        rec = {"type": "chapter", "manga_slug": mslug, "chapter_slug": cslug,
               "count": total, "comments": comments} if comments else None
        sink.add(f"c:{cslug}", rec)
        if (sink.n - base_n) % 2000 == 0:
            print(f"  chapter {sink.n - base_n}/{len(chapters)}, {sink.with_comments - base_wc} berkomentar", flush=True)
        time.sleep(0.3)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(work_chapter, chapters))
    print(f"SELESAI: total {sink.with_comments} entri berkomentar", flush=True)

if __name__ == "__main__":
    main()

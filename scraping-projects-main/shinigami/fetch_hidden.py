#!/usr/bin/env python3
"""Ambil series 'tersembunyi' Shinigami: ID yang muncul di /v1/manga/top (1.629)
tapi TIDAK ada di katalog /v1/manga/list (1.000). Detail endpoint-nya masih hidup.

Fase: detail -> chapters -> pages -> comments (chapter + series).
Output terpisah di data/hidden/ supaya dataset utama tidak tercampur.
Resumable via data/hidden/*.done. API terbuka, tanpa proxy.
"""
import json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

BASE = "https://api.shinigami.io"
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = DATA / "hidden"
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "DNT": "1", "Sec-GPC": "1"}
CAPI = BASE + "/comment/api/v2/comments"
S = requests.Session(); S.headers.update(HEADERS)
LOCK = threading.Lock()

def get(path, params=None, tries=4, raw_base=None):
    url = (raw_base or BASE) + path
    for i in range(tries):
        try:
            r = S.get(url, params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 * (i + 1)); continue
            print(f"  ! {path} HTTP {r.status_code}: {r.text[:120]}", flush=True)
            return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def load_done(name):
    p = OUT / name
    return set(p.read_text().split()) if p.exists() else set()

def hidden_ids():
    cat = set()
    for line in open(DATA / "series.jsonl", encoding="utf-8"):
        cat.add(json.loads(line)["manga_id"])
    top = json.loads((DATA / "manga_top.json").read_text(encoding="utf-8"))
    items = top if isinstance(top, list) else top.get("data", [])
    ids, seen = [], set()
    for it in items:
        mid = it.get("manga_id") or it.get("id")
        if mid and mid not in cat and mid not in seen:
            ids.append(mid); seen.add(mid)
    return ids

def phase_detail(ids, workers=8):
    done = load_done("detail.done")
    todo = [m for m in ids if m not in done]
    print(f"detail: {len(todo)} tersisa", flush=True)
    fout = open(OUT / "series_detail.jsonl", "a", encoding="utf-8")
    fdone = open(OUT / "detail.done", "a")
    n = {"ok": 0}
    def work(mid):
        d = get(f"/v1/manga/detail/{mid}")
        with LOCK:
            if d and d.get("data"):
                fout.write(json.dumps(d["data"], ensure_ascii=False) + "\n"); fout.flush()
                n["ok"] += 1
            fdone.write(mid + "\n"); fdone.flush()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    print(f"detail selesai: {n['ok']} berhasil", flush=True)

def phase_chapters(ids, workers=6):
    done = load_done("chapters.done")
    todo = [m for m in ids if m not in done]
    print(f"chapters: {len(todo)} series tersisa", flush=True)
    fout = open(OUT / "chapters.jsonl", "a", encoding="utf-8")
    fdone = open(OUT / "chapters.done", "a")
    n = {"ch": 0}
    def work(mid):
        cursor, rows, ok = None, [], True
        while True:
            p = {"limit": 100}
            if cursor: p["cursor"] = cursor
            d = get(f"/v1/chapter/{mid}/list", p)
            if not d: ok = False; break
            rows += d.get("data") or []
            meta = d.get("meta") or {}
            cursor = meta.get("next_cursor")
            if not meta.get("has_next") or not cursor: break
            time.sleep(0.1)
        with LOCK:
            for c in rows:
                fout.write(json.dumps(c, ensure_ascii=False) + "\n")
            fout.flush()
            if ok: fdone.write(mid + "\n"); fdone.flush()
            n["ch"] += len(rows)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    print(f"chapters selesai: {n['ch']} chapter", flush=True)

def hidden_chapters():
    out = []
    p = OUT / "chapters.jsonl"
    if p.exists():
        for line in open(p, encoding="utf-8"):
            c = json.loads(line)
            out.append((c["manga_id"], c["chapter_id"]))
    return out

def phase_pages(workers=8):
    pairs = hidden_chapters()
    done = load_done("pages.done")
    todo = [cid for _, cid in pairs if cid not in done]
    print(f"pages: {len(todo)} chapter tersisa", flush=True)
    fout = open(OUT / "chapter_pages.jsonl", "a", encoding="utf-8")
    fdone = open(OUT / "pages.done", "a")
    n = {"i": 0}
    def work(cid):
        d = get(f"/v1/chapter/detail/{cid}")
        rec = None
        if d and d.get("data"):
            dd = d["data"]; ch = dd.get("chapter") or {}
            base = dd.get("base_url", "")
            pages = [base + ch.get("path", "") + fn for fn in ch.get("data") or []]
            rec = {"chapter_id": dd.get("chapter_id"), "manga_id": dd.get("manga_id"),
                   "chapter_number": dd.get("chapter_number"), "chapter_title": dd.get("chapter_title"),
                   "page_count": len(pages), "pages": pages}
        with LOCK:
            if rec: fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
            fdone.write(cid + "\n"); fdone.flush()
            n["i"] += 1
            if n["i"] % 1000 == 0: print(f"  pages {n['i']}/{len(todo)}", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    print("pages selesai", flush=True)

def fetch_comments(pk):
    comments, offset, total = [], 0, None
    while True:
        d = get("", {"page_key": pk, "offset": offset, "limit": 100}, raw_base=CAPI)
        if d is None: break
        if total is None: total = d.get("count", 0)
        batch = d.get("comments") or []
        comments += batch
        if len(batch) < 100: break
        offset += 100; time.sleep(0.05)
    return total, comments

def phase_comments(ids, workers=8):
    done = load_done("comments.done")
    tasks = []
    for mid in ids:
        if f"s:{mid}" not in done: tasks.append(("series", mid, None))
    for mid, cid in hidden_chapters():
        if f"c:{cid}" not in done: tasks.append(("chapter", mid, cid))
    print(f"comments: {len(tasks)} page_key tersisa", flush=True)
    fout = open(OUT / "comments.jsonl", "a", encoding="utf-8")
    fdone = open(OUT / "comments.done", "a")
    n = {"i": 0, "com": 0}
    def work(t):
        kind, mid, cid = t
        pk = f"manga:{mid}" if kind == "series" else f"manga:{mid}:chapter:{cid}"
        total, comments = fetch_comments(pk)
        key = f"s:{mid}" if kind == "series" else f"c:{cid}"
        with LOCK:
            if total and comments:
                rec = {"page_key": pk, "kind": kind, "manga_id": mid, "count": total, "comments": comments}
                if cid: rec["chapter_id"] = cid
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
                n["com"] += 1
            fdone.write(key + "\n"); fdone.flush()
            n["i"] += 1
            if n["i"] % 2000 == 0: print(f"  comments {n['i']}/{len(tasks)}, {n['com']} berkomentar", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, tasks))
    print(f"comments selesai: {n['com']} page berkomentar", flush=True)

if __name__ == "__main__":
    ids = hidden_ids()
    print(f"series tersembunyi: {len(ids)}", flush=True)
    (OUT / "hidden_ids.json").write_text(json.dumps(ids, indent=1))
    phase_detail(ids)
    phase_chapters(ids)
    phase_pages()
    phase_comments(ids)
    print("DONE", flush=True)

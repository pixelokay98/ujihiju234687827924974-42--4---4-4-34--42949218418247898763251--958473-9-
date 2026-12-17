#!/usr/bin/env python3
"""Scraper s1.shinigami.mx via API resminya: https://api.shinigami.io

Endpoint (ditemukan dari ekstensi Mihon/Keiyoushi open-source):
  GET /v1/manga/list?offset&limit&sort=popularity|latest&q
  GET /v1/manga/detail/{manga_id}
  GET /v1/chapter/{manga_id}/list?cursor&limit=100   (paginasi cursor)
  GET /v1/chapter/detail/{chapter_id}                (base_url + path + daftar file gambar)
  GET /v1/taxonomy/list?type=genre|theme|author|artist|format|types|category|subformat

Mode: taxonomy | list | detail | chapters | pages | all
Semua mode resumable lewat file .done di data/.
"""
import csv, json, sys, time
from pathlib import Path
import requests

BASE = "https://api.shinigami.io"
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "DNT": "1", "Sec-GPC": "1"}
DELAY = 0.35
TAX_TYPES = ["genre", "theme", "author", "artist", "format", "types", "category", "subformat"]

S = requests.Session()
S.headers.update(HEADERS)

def get(path, params=None, tries=4):
    for i in range(tries):
        try:
            r = S.get(BASE + path, params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 * (i + 1)); continue
            print(f"  ! {path} HTTP {r.status_code}: {r.text[:150]}")
            return None
        except requests.RequestException as e:
            print(f"  ! {path} percobaan {i+1} gagal: {type(e).__name__}")
            time.sleep(2 * (i + 1))
    return None

def load_done(name):
    p = DATA / name
    return set(p.read_text().split()) if p.exists() else set()

def mark_done(name, key):
    with open(DATA / name, "a") as f:
        f.write(key + "\n")

def append_jsonl(name, obj):
    with open(DATA / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

# ---------- taxonomy ----------
def mode_taxonomy():
    for t in TAX_TYPES:
        out, offset = [], 0
        while True:
            d = get("/v1/taxonomy/list", {"type": t, "limit": 100, "offset": offset})
            if not d: break
            out += d.get("data") or []
            if not (d.get("meta") or {}).get("has_next"): break
            offset += 100; time.sleep(DELAY)
        (DATA / f"tax_{t}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
        print(f"taxonomy {t}: {len(out)} item", flush=True)

# ---------- daftar series ----------
def mode_list():
    done = load_done("list_pages.done")
    offset = 0
    total = 0
    seen = set()
    if (DATA / "series.jsonl").exists():
        for line in open(DATA / "series.jsonl", encoding="utf-8"):
            try: seen.add(json.loads(line)["manga_id"])
            except Exception: pass
    while True:
        if str(offset) not in done:
            d = get("/v1/manga/list", {"offset": offset, "limit": 100, "sort": "latest"})
            if not d:
                print(f"  berhenti di offset {offset}", flush=True); return
            for m in d.get("data") or []:
                if m["manga_id"] not in seen:
                    append_jsonl("series.jsonl", m); seen.add(m["manga_id"])
            mark_done("list_pages.done", str(offset))
            if not (d.get("meta") or {}).get("has_next"):
                print(f"list selesai: {len(seen)} series", flush=True); return
        offset += 100; total = offset
        if offset % 1000 == 0: print(f"  list offset {offset}: {len(seen)} series", flush=True)
        time.sleep(DELAY)

def series_ids():
    ids = []
    for line in open(DATA / "series.jsonl", encoding="utf-8"):
        ids.append(json.loads(line)["manga_id"])
    return ids

# ---------- detail series ----------
def mode_detail():
    done = load_done("detail.done")
    ids = series_ids()
    for i, mid in enumerate(ids, 1):
        if mid in done: continue
        d = get(f"/v1/manga/detail/{mid}")
        if d and d.get("data"):
            append_jsonl("series_detail.jsonl", d["data"])
            mark_done("detail.done", mid)
        if i % 200 == 0: print(f"  detail {i}/{len(ids)}", flush=True)
        time.sleep(DELAY)
    print("detail selesai", flush=True)

# ---------- daftar chapter per series ----------
def mode_chapters():
    done = load_done("chapters.done")
    ids = series_ids()
    total = 0
    for i, mid in enumerate(ids, 1):
        if mid in done: continue
        cursor = None; ok = True
        while True:
            p = {"limit": 100}
            if cursor: p["cursor"] = cursor
            d = get(f"/v1/chapter/{mid}/list", p)
            if not d: ok = False; break
            for c in d.get("data") or []:
                append_jsonl("chapters.jsonl", c); total += 1
            meta = d.get("meta") or {}
            cursor = meta.get("next_cursor")
            if not meta.get("has_next") or not cursor: break
            time.sleep(DELAY)
        if ok: mark_done("chapters.done", mid)
        if i % 200 == 0: print(f"  chapters series {i}/{len(ids)} (+{total} chapter)", flush=True)
        time.sleep(DELAY)
    print("chapters selesai", flush=True)

# ---------- detail chapter (URL gambar) ----------
def chapter_ids():
    ids = []
    for line in open(DATA / "chapters.jsonl", encoding="utf-8"):
        ids.append(json.loads(line)["chapter_id"])
    return ids

def mode_pages(workers=8):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    done = load_done("pages.done")
    ids = [c for c in chapter_ids() if c not in done]
    print(f"pages: {len(ids)} chapter tersisa, {workers} worker", flush=True)
    lock = threading.Lock()
    counter = {"n": 0}
    fout = open(DATA / "chapter_pages.jsonl", "a", encoding="utf-8")
    fdone = open(DATA / "pages.done", "a")
    def work(cid):
        d = get(f"/v1/chapter/detail/{cid}")
        rec = None
        if d and d.get("data"):
            dd = d["data"]
            ch = dd.get("chapter") or {}
            base = dd.get("base_url", "")
            pages = [base + ch.get("path", "") + fn for fn in ch.get("data") or []]
            rec = {"chapter_id": dd.get("chapter_id"), "manga_id": dd.get("manga_id"),
                   "chapter_number": dd.get("chapter_number"), "chapter_title": dd.get("chapter_title"),
                   "page_count": len(pages), "pages": pages}
        with lock:
            if rec: fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
            fdone.write(cid + "\n"); fdone.flush()
            counter["n"] += 1
            if counter["n"] % 1000 == 0: print(f"  pages {counter['n']}/{len(ids)}", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, ids))
    print("pages selesai", flush=True)

MODES = {"taxonomy": mode_taxonomy, "list": mode_list, "detail": mode_detail,
         "chapters": mode_chapters, "pages": mode_pages}

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "all":
        for m in ["taxonomy", "list", "detail", "chapters", "pages"]:
            print(f"=== {m} ===", flush=True); MODES[m]()
    else:
        MODES[mode]()
    print("DONE", flush=True)

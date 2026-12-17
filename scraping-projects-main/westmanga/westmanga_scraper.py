#!/usr/bin/env python3
"""
Scraper westmanga (v1.westmanga.my / v1.westmanga.top, mirror yang sama).

API resmi SPA mereka (ditemukan via ekstensi Mihon/Keiyoushi + verifikasi live):
  GET /api/visit-token              -> token anti-bot, header X-WM-Visit, ~40 request/token
  GET /api/contents?page&per_page&type=Comic   -> daftar series (paginator.total 6.994)
  GET /api/contents/genres          -> genre
  GET /api/comic/{slug}             -> detail series + daftar chapter lengkap
  GET /api/v/{chapter-slug}         -> daftar URL gambar chapter

Akses langsung dari IP datacenter DITOLAK anti-bot mereka; wajib lewat proxy
residensial + impersonasi TLS Chrome (curl_cffi). Kredensial proxy dari env:
  WM_PROXY_USER (pakai placeholder SESSID, diganti acak per sesi), WM_PROXY_PASS.

Mode: list | detail | pages | all   (semua resumable via file .done)
"""
import json, os, random, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from curl_cffi import requests as creq

BASE = "https://v1.westmanga.my"
ROOT = Path(__file__).parent
DATA = ROOT / "data"; DATA.mkdir(exist_ok=True)
WORKERS = int(os.environ.get("WM_WORKERS", "4"))

_thread = threading.local()

def new_session():
    sessid = str(random.randint(1000000000, 9999999999))
    user = os.environ["WM_PROXY_USER"].replace("SESSID", sessid)
    proxy = f"http://{user}:{os.environ['WM_PROXY_PASS']}@pr.oxylabs.io:7777"
    s = creq.Session(impersonate="chrome", proxies={"http": proxy, "https": proxy}, timeout=40)
    st = {"s": s, "token": None, "uses": 0, "headers": {
        "Accept": "application/json, text/plain, */*", "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
        "X-Requested-With": "XMLHttpRequest", "Sec-Fetch-Dest": "empty", "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin", "Referer": BASE + "/"}}
    return st

def get_state():
    if not hasattr(_thread, "st"):
        _thread.st = new_session()
    return _thread.st

def refresh_token(st):
    r = st["s"].get(BASE + "/api/visit-token", headers=st["headers"])
    st["token"] = r.json()["token"]
    st["uses"] = 0

def api_get(path, params=None):
    """GET API dengan rotasi token; rotasi sesi (IP baru) bila kena Cloudflare."""
    for attempt in range(6):
        st = get_state()
        try:
            if st["token"] is None or st["uses"] >= 35:
                refresh_token(st)
            h = dict(st["headers"]); h["X-WM-Visit"] = st["token"]
            r = st["s"].get(BASE + path, params=params, headers=h)
            st["uses"] += 1
            ct = r.headers.get("content-type", "")
            if r.status_code == 200 and "json" in ct:
                return r.json()
            if r.status_code in (403, 429) and "json" in ct:
                st["token"] = None  # token ditolak/kedaluwarsa -> ambil baru
                continue
            if "html" in ct:  # Cloudflare challenge -> ganti IP
                _thread.st = new_session()
                time.sleep(2 + attempt * 2)
                continue
            time.sleep(1 + attempt)
        except Exception:
            _thread.st = new_session()
            time.sleep(2 + attempt * 2)
    return None

def load_done(name):
    p = DATA / name
    return set(p.read_text().split()) if p.exists() else set()

def read_jsonl(name):
    p = DATA / name
    if not p.exists(): return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

class Sink:
    def __init__(self, jsonl_name, done_name):
        self.fout = open(DATA / jsonl_name, "a", encoding="utf-8")
        self.fdone = open(DATA / done_name, "a")
        self.lock = threading.Lock(); self.n = 0
    def add(self, key, rec):
        with self.lock:
            if rec is not None:
                self.fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); self.fout.flush()
            self.fdone.write(key + "\n"); self.fdone.flush(); self.n += 1

def mode_list():
    g = api_get("/api/contents/genres")
    if g: (DATA / "genres.json").write_text(json.dumps(g, ensure_ascii=False, indent=1))
    done = load_done("list.done")
    first = api_get("/api/contents", {"page": 1, "per_page": 10, "type": "Comic"})
    if not first: print("list: gagal halaman 1"); return
    last = (first.get("paginator") or {}).get("last_page", 1)
    total = (first.get("paginator") or {}).get("total")
    print(f"list: {total} series, {last} halaman", flush=True)
    sink = Sink("series.jsonl", "list.done")
    pages = [p for p in range(1, last + 1) if str(p) not in done]
    def work(p):
        d = first if p == 1 else api_get("/api/contents", {"page": p, "per_page": 10, "type": "Comic"})
        n = 0
        if d:
            with sink.lock:
                for it in d.get("data") or []:
                    sink.fout.write(json.dumps(it, ensure_ascii=False) + "\n"); n += 1
                sink.fout.flush()
        sink.add(str(p), None)
        if sink.n % 100 == 0: print(f"  list {sink.n}/{len(pages)} halaman", flush=True)
        time.sleep(0.3)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(work, pages))
    print("list selesai", flush=True)

def mode_detail():
    done = load_done("detail.done")
    slugs = []
    seen = set()
    for it in read_jsonl("series.jsonl"):
        s = it.get("slug")
        if s and s not in seen and s not in done:
            seen.add(s); slugs.append(s)
    print(f"detail: {len(slugs)} series tersisa", flush=True)
    sink = Sink("series_detail.jsonl", "detail.done")
    def work(slug):
        d = api_get(f"/api/comic/{slug}")
        rec = (d or {}).get("data")
        if rec is None:
            print(f"  ! detail gagal, akan dicoba lagi nanti: {slug}", flush=True); return
        sink.add(slug, rec)
        if sink.n % 500 == 0: print(f"  detail {sink.n}/{len(slugs)}", flush=True)
        time.sleep(0.3)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(work, slugs))
    print("detail selesai", flush=True)

def chapter_slugs():
    out, seen = [], set()
    for d in read_jsonl("series_detail.jsonl"):
        for c in d.get("chapters") or []:
            s = c.get("slug")
            if s and s not in seen:
                seen.add(s); out.append((d.get("slug"), s, c.get("id")))
    return out

def mode_pages():
    done = load_done("pages.done")
    chs = [(m, s, i) for (m, s, i) in chapter_slugs() if s not in done]
    print(f"pages: {len(chs)} chapter tersisa", flush=True)
    sink = Sink("chapter_pages.jsonl", "pages.done")
    def work(t):
        mslug, cslug, cid = t
        d = api_get(f"/api/v/{cslug}")
        rec = None
        if d and d.get("data"):
            dd = d["data"]
            imgs = dd.get("images") or []
            rec = {"manga_slug": mslug, "chapter_slug": cslug, "chapter_id": dd.get("id") or cid,
                   "page_count": len(imgs),
                   "pages": [BASE + im if im.startswith("/") else im for im in imgs]}
        if rec is None:
            print(f"  ! pages gagal, akan dicoba lagi nanti: {cslug}", flush=True); return
        sink.add(cslug, rec)
        if sink.n % 2000 == 0: print(f"  pages {sink.n}/{len(chs)}", flush=True)
        time.sleep(0.3)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex: list(ex.map(work, chs))
    print("pages selesai", flush=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("list", "all"): mode_list()
    if mode in ("detail", "all"): mode_detail()
    if mode in ("pages", "all"): mode_pages()
    print("SELESAI", flush=True)

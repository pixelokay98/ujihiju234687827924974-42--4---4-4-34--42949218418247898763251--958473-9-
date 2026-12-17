#!/usr/bin/env python3
"""Scraper Doujindesu (doujin.desu.xxx).

API mengembalikan respons terenkripsi: {"_enc_resp_": "<hex>"} — XOR stream
cipher dengan kunci 32 char yang diturunkan dari salt tetap + bucket jam
(Date.now()/3600000), dicoba untuk bucket sekarang/-1/+1 (pola yang sama
dengan interceptor axios di bundle JS situsnya). Direplikasi persis di sini.

Fase: taxonomy | list | detail | pages | comments | reactions
Semua fase resumable via file .done; item gagal TIDAK ditandai selesai.
"""
import json, os, sys, threading, time, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
try:
    from curl_cffi import requests as _creq  # TLS impersonation Chrome:
    # sejak 2026-12-03 sore edge situs memutus koneksi TLS Python murni
    # (IncompleteRead/RemoteDisconnected) sementara curl lolos.
except Exception:
    _creq = None

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"; DATA.mkdir(exist_ok=True)
BASE = "https://doujin.desu.xxx"
WORKERS = int(os.environ.get("DD_WORKERS", "6"))
SALT = "doujindesu-scrapers-cannot-read-this-super-secret-salt-2026-v2"
LOCK = threading.Lock()
_local = threading.local()

def _key(bucket):
    s = SALT + "_" + str(bucket); r = 0
    for ch in s:
        r = ((r << 5) - r + ord(ch)) & 0xFFFFFFFF
        if r >= 0x80000000: r -= 0x100000000
    o = abs(r) or 123456789; out = []
    for _ in range(32):
        o = (o * 1664525 + 1013904223) % 4294967296
        out.append(chr(33 + o % 93))
    return "".join(out)

def _decrypt(hexstr, key):
    bs = bytes.fromhex(hexstr); res = []; i = 42
    for x, g in enumerate(bs):
        res.append((g ^ ord(key[x % len(key)]) ^ (x * 13) ^ i) & 255)
        i = (i + g) % 256
    return json.loads(urllib.parse.unquote(bytes(res).decode("latin1")))

def _opener():
    if not hasattr(_local, "op"):
        _local.op = urllib.request.build_opener()
    return _local.op

def get(path, tries=4, headers_out=None):
    last = None
    for a in range(tries):
        try:
            if _creq is not None:
                r = _creq.get(BASE + path, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
                              impersonate="chrome", timeout=40)
                if r.status_code in (429, 500, 502, 503, 504):
                    last = RuntimeError(f"HTTP {r.status_code}"); time.sleep(2 * (a + 1)); continue
                if r.status_code >= 400:
                    raise urllib.error.HTTPError(BASE + path, r.status_code, "", None, None)
                if headers_out is not None: headers_out.update(dict(r.headers))
                d = r.json()
            else:
                req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
                with _opener().open(req, timeout=40) as r:
                    if headers_out is not None: headers_out.update(dict(r.headers))
                    d = json.loads(r.read())
            if isinstance(d, dict) and "_enc_resp_" in d:
                b = int(time.time() * 1000) // 3600000
                for bb in (b, b - 1, b + 1):
                    try: return _decrypt(d["_enc_resp_"], _key(bb))
                    except Exception: continue
                raise RuntimeError("dekripsi gagal")
            return d
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                last = e; time.sleep(2 * (a + 1)); continue
            raise
        except Exception as e:
            last = e; time.sleep(1.5 * (a + 1))
    raise last

class Sink:
    def __init__(self, name):
        self.out = open(DATA / f"{name}.jsonl", "a", encoding="utf-8")
        self.done_path = DATA / f"{name}.done"
        self.done = set(self.done_path.read_text().split()) if self.done_path.exists() else set()
        self.fdone = open(self.done_path, "a")
        self.n = 0
    def has(self, key): return key in self.done
    def add(self, key, obj):
        with LOCK:
            self.out.write(json.dumps(obj, ensure_ascii=False) + "\n"); self.out.flush()
            self.fdone.write(key + "\n"); self.fdone.flush()
            self.done.add(key); self.n += 1

def run_pool(items, fn, label):
    todo = len(items); done_n = {"i": 0, "fail": 0}
    def wrap(x):
        try: fn(x)
        except Exception: 
            with LOCK: done_n["fail"] += 1
        with LOCK:
            done_n["i"] += 1
            if done_n["i"] % 200 == 0:
                print(f"  {label} {done_n['i']}/{todo} (gagal: {done_n['fail']})", flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        list(ex.map(wrap, items))
    print(f"{label} SELESAI: {todo - done_n['fail']} ok, {done_n['fail']} gagal", flush=True)

# ---------- fase-fase ----------
def phase_taxonomy():
    for tax in ("genre", "author", "character", "group", "series"):
        # /api/terms mengabaikan page & limit: satu panggilan = seluruh istilah
        items = get(f"/api/terms?taxonomy={tax}&page=1&limit=100")
        (DATA / f"taxonomy_{tax}.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
        print(f"taxonomy {tax}: {len(items)}", flush=True)
    g = get("/api/genres")
    (DATA / "genres.json").write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    print(f"genres: {len(g)}", flush=True)
    for period in ("daily", "weekly", "monthly", "all_time"):
        try:
            lb = get(f"/api/leaderboard?period={period}")
            (DATA / f"leaderboard_{period}.json").write_text(json.dumps(lb, ensure_ascii=False), encoding="utf-8")
            print(f"leaderboard {period}: {len(lb)}", flush=True)
        except Exception as e:
            print(f"leaderboard {period}: ERR {e}", flush=True)

def phase_list():
    sink = Sink("manga_list")
    hdrs = {}
    first = get("/api/manga?limit=100&offset=0", headers_out=hdrs)
    total = int(hdrs.get("x-total-count") or hdrs.get("X-Total-Count") or len(first))
    print(f"total katalog: {total}", flush=True)
    offsets = list(range(0, total, 100))
    def fetch(off):
        if sink.has(str(off)): return
        r = get(f"/api/manga?limit=100&offset={off}") if off else first
        for it in r: sink.add(str(off) + ":" + it["id"], it) if False else None
        with LOCK:
            for it in r:
                sink.out.write(json.dumps(it, ensure_ascii=False) + "\n")
            sink.out.flush(); sink.fdone.write(str(off) + "\n"); sink.fdone.flush(); sink.done.add(str(off))
    run_pool(offsets, fetch, "list")

def _load_list():
    items, seen = [], set()
    p = DATA / "manga_list.jsonl"
    if p.exists():
        for line in open(p, encoding="utf-8"):
            d = json.loads(line)
            if d["id"] not in seen: seen.add(d["id"]); items.append(d)
    return items

def phase_detail():
    sink = Sink("manga_detail")
    ch_sink = Sink("chapters")
    items = [m for m in _load_list() if not sink.has(m["slug"])]
    print(f"detail tersisa: {len(items)}", flush=True)
    def fetch(m):
        d = get(f"/api/manga/{m['slug']}")
        sink.add(m["slug"], d)
        for c in d.get("chapters") or []:
            if not ch_sink.has(c["id"]):
                cc = dict(c); cc["manga_id"] = d["id"]; cc["manga_slug"] = d["slug"]
                ch_sink.add(c["id"], cc)
    run_pool(items, fetch, "detail")

def _load_chapters():
    items, seen = [], set()
    p = DATA / "chapters.jsonl"
    if p.exists():
        for line in open(p, encoding="utf-8"):
            d = json.loads(line)
            if d["id"] not in seen: seen.add(d["id"]); items.append(d)
    return items

def phase_pages():
    sink = Sink("chapter_pages")
    items = [c for c in _load_chapters() if not sink.has(c["id"])]
    print(f"pages tersisa: {len(items)}", flush=True)
    def fetch(c):
        d = get(f"/api/chapters/{c['id']}")
        sink.add(c["id"], {"chapter_id": c["id"], "manga_id": c.get("manga_id"),
                           "chapter_number": d.get("chapter_number"), "views": d.get("views"),
                           "download_link": d.get("download_link"), "batch_link": d.get("batch_link"),
                           "content_urls": d.get("content_urls") or []})
    run_pool(items, fetch, "pages")

def _all_comments(url):
    out, page = [], 1
    while True:
        r = get(f"{url}?page={page}")
        cs = r.get("comments", []) if isinstance(r, dict) else []
        out.extend(cs)
        if not (isinstance(r, dict) and r.get("hasMore")) or not cs: break
        page += 1
        if page > 500: break
    return out

def phase_comments():
    msink = Sink("comments_manga")
    manga = [m for m in _load_list() if not msink.has(m["id"])]
    print(f"komentar series tersisa: {len(manga)}", flush=True)
    def fm(m):
        cs = _all_comments(f"/api/manga/{m['id']}/comments")
        msink.add(m["id"], {"manga_id": m["id"], "comments": cs})
    run_pool(manga, fm, "comments_manga")
    csink = Sink("comments_chapters")
    chs = [c for c in _load_chapters() if not csink.has(c["id"])]
    print(f"komentar chapter tersisa: {len(chs)}", flush=True)
    def fc(c):
        cs = _all_comments(f"/api/chapters/{c['id']}/comments")
        csink.add(c["id"], {"chapter_id": c["id"], "manga_id": c.get("manga_id"), "comments": cs})
    run_pool(chs, fc, "comments_chapters")

def phase_reactions():
    sink = Sink("reactions")
    jobs = [("manga", m["id"]) for m in _load_list()] + [("chapter", c["id"]) for c in _load_chapters()]
    jobs = [j for j in jobs if not sink.has(f"{j[0]}:{j[1]}")]
    print(f"reaksi tersisa: {len(jobs)}", flush=True)
    def fetch(j):
        kind, oid = j
        r = get(f"/api/{'manga' if kind == 'manga' else 'chapters'}/{oid}/reactions")
        sink.add(f"{kind}:{oid}", {"kind": kind, "id": oid, "counts": r.get("counts") if isinstance(r, dict) else r})
    run_pool(jobs, fetch, "reactions")

if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "list"
    {"taxonomy": phase_taxonomy, "list": phase_list, "detail": phase_detail,
     "pages": phase_pages, "comments": phase_comments, "reactions": phase_reactions}[phase]()

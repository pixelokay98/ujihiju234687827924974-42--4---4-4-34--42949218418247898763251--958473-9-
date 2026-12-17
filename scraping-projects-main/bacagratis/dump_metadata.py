#!/usr/bin/env python3
"""
Dump metadata publik bacagratis.com (Supabase REST di api.bacagratis.com).

Sumber: tabel PostgREST yang bisa dibaca anon dengan publishable key dari
bundle JS frontend (sb_publishable_...). Resume-safe: baris yang sudah ada
di file JSONL (berdasarkan id) dilewati; tabel kecil ditulis ulang penuh.
Berhenti total bila kena HTTP 429.

Output di data/:
  categories.json, settings.json, plans.json, announcements.json
  ebooks.jsonl, blog_posts.jsonl, ebook_ratings.jsonl, leaderboard.json
"""
import json, os, sys, time, urllib.request, urllib.error

BASE = "https://api.bacagratis.com/rest/v1"
KEY = "sb_publishable_ezK0-R8nHeF9n59-6Ap3uw_MI2qFBOv"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
HEADERS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36",
}
DELAY = 1.0

def get(path, extra=None):
    h = dict(HEADERS); h.update(extra or {})
    req = urllib.request.Request(BASE + path, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("RATE LIMITED (429) — BERHENTI.", flush=True); sys.exit(2)
        return e.code, dict(e.headers or {}), e.read()

def dump_small(table, order="created_at.asc"):
    st, hd, raw = get(f"/{table}?select=*&order={order}", {"Prefer": "count=exact"})
    rows = json.loads(raw)
    out = os.path.join(DATA, f"{table}.json")
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"{table}: HTTP {st}, total header={hd.get('Content-Range')}, tersimpan {len(rows)} -> {out}", flush=True)
    time.sleep(DELAY)
    return rows

def existing_ids(path, key="id"):
    ids = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line:
                try: ids.add(json.loads(line)[key])
                except Exception: pass
    return ids

def dump_paged(table, page=500, order="created_at.asc"):
    out = os.path.join(DATA, f"{table}.jsonl")
    seen = existing_ids(out)
    print(f"{table}: resume dengan {len(seen)} baris lama", flush=True)
    offset = 0; new = 0
    with open(out, "a", encoding="utf-8") as fh:
        while True:
            st, hd, raw = get(f"/{table}?select=*&order={order}&limit={page}&offset={offset}",
                              {"Prefer": "count=exact"})
            if st not in (200, 206):
                print(f"{table}: HTTP {st} di offset {offset}: {raw[:200]!r}", flush=True); break
            rows = json.loads(raw)
            if not rows: break
            for row in rows:
                if row["id"] not in seen:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n"); seen.add(row["id"]); new += 1
            fh.flush()
            total = (hd.get("Content-Range") or "").split("/")[-1]
            print(f"{table}: offset {offset} +{len(rows)} (total {total}), baru {new}", flush=True)
            if len(rows) < page: break
            offset += page
            time.sleep(DELAY)
    print(f"{table}: SELESAI, total tersimpan {len(seen)}", flush=True)

def dump_leaderboard():
    req = urllib.request.Request(BASE + "/rpc/reader_monthly_leaderboard",
                                 headers={**HEADERS, "Content-Type": "application/json"},
                                 data=b"{}", method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            rows = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("RATE LIMITED (429) — BERHENTI.", flush=True); sys.exit(2)
        print(f"leaderboard: HTTP {e.code}"); return
    out = os.path.join(DATA, "leaderboard.json")
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"leaderboard: {len(rows)} baris -> {out}", flush=True)

if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    for t in ["categories", "plans", "announcements"]:
        dump_small(t)
    dump_small("settings", order="key.asc")  # settings tidak punya created_at
    dump_paged("ebooks", page=500)
    dump_paged("blog_posts", page=100)
    dump_paged("ebook_ratings", page=1000)
    dump_leaderboard()
    print("SEMUA SELESAI", flush=True)

#!/usr/bin/env python3
"""
Dump komentar publik per ebook lewat RPC community_ebook_comments.

Tabel ebook_comments tidak bisa dibaca anon (42501), tapi RPC
community_ebook_comments(p_ebook_id) publik — itu yang dipakai halaman
detail. Resume-safe: id ebook yang sudah dicek dicatat di
data/comments_checked.json; komentar disimpan di data/comments.jsonl
(satu baris per ebook yang punya komentar). Berhenti bila 429.
"""
import json, os, sys, time, urllib.request, urllib.error

BASE = "https://api.bacagratis.com/rest/v1/rpc/community_ebook_comments"
KEY = "sb_publishable_ezK0-R8nHeF9n59-6Ap3uw_MI2qFBOv"
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
HEADERS = {
    "apikey": KEY, "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36",
}
DELAY = 0.7

def main():
    ebooks = [json.loads(l) for l in open(os.path.join(DATA, "ebooks.jsonl"), encoding="utf-8") if l.strip()]
    checked_path = os.path.join(DATA, "comments_checked.json")
    checked = set(json.load(open(checked_path))) if os.path.exists(checked_path) else set()
    out = open(os.path.join(DATA, "comments.jsonl"), "a", encoding="utf-8")
    n_comments = 0
    for i, eb in enumerate(ebooks, 1):
        if eb["id"] in checked: continue
        req = urllib.request.Request(BASE, headers=HEADERS,
                                     data=json.dumps({"p_ebook_id": eb["id"]}).encode(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                rows = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print("RATE LIMITED (429) — BERHENTI.", flush=True); sys.exit(2)
            print(f"[{i}] {eb['slug']}: HTTP {e.code}", flush=True)
            time.sleep(DELAY); continue
        if rows:
            out.write(json.dumps({"ebook_id": eb["id"], "slug": eb["slug"], "comments": rows},
                                 ensure_ascii=False) + "\n"); out.flush()
            n_comments += len(rows)
            print(f"[{i}/{len(ebooks)}] {eb['slug']}: {len(rows)} komentar", flush=True)
        checked.add(eb["id"])
        if i % 50 == 0:
            json.dump(sorted(checked), open(checked_path, "w"))
        time.sleep(DELAY)
    json.dump(sorted(checked), open(checked_path, "w"))
    out.close()
    print(f"SELESAI: {len(checked)} ebook dicek, {n_comments} komentar baru tersimpan", flush=True)

if __name__ == "__main__":
    main()

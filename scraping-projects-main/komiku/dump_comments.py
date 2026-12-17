#!/usr/bin/env python3
"""
Ambil komentar per chapter dari API Komiku Plus (akses tamu, tanpa token):
  GET https://plus.komiku.org/api/mobile/v1.0/comment/list?series_id=&chapter_id=&sort_type=latest&page=
  GET .../reply/list?comment_hash_id=&use_parent=true&sort_type=latest&page=   (balasan komentar)

Pemetaan chapter -> series tanpa scrape HTML tambahan:
  chapters_api.jsonl (id chapter = chapter_id, tag_ids)
    -> tax_tags.json (tag_id -> slug series)
    -> series.jsonl (slug dari URL /manga/<slug>/ -> series_id)
Karena itu mode penuh idealnya jalan SETELAH full run utama (API + series) selesai.

Output: data/comments/comments.jsonl — hanya chapter yang punya komentar / reaksi,
        lengkap dengan balasan. Semua chapter yang sudah dicek dicatat di comments.done (resumable).
Chapter yang series-nya belum terpetakan TIDAK ditandai selesai (dilewati, diproses di run berikutnya).
"""
import argparse, json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = DATA / "comments"
API = "https://plus.komiku.org/api/mobile/v1.0"
HDR = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
       "x-package-name": "id.komiku.plus", "x-fcm-token": "null", "x-version-code": "5",
       "x-member-code": "", "x-mobile-token": ""}
_local = threading.local()

def _session():
    if not hasattr(_local, "s"):
        _local.s = requests.Session(); _local.s.headers.update(HDR)
    return _local.s

def get(path, params, retries=3):
    for i in range(retries):
        try:
            r = _session().get(f"{API}/{path}", params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
            time.sleep(2 * (i + 1))
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def all_pages(path, base_params):
    items, page = [], 1
    meta = {}
    while True:
        d = get(path, {**base_params, "page": page})
        if not d or d.get("code") != "OK":
            return None, meta
        if page == 1:
            meta = {k: d.get(k) for k in ("chapter_data",) if k in d}
        items += d.get("data") or []
        nxt = (d.get("paging") or {}).get("next_page")
        if not nxt:
            break
        page = nxt
        time.sleep(0.15)
    return items, meta

def build_map():
    tag_slug = {}
    tf = DATA / "tax_tags.json"
    if tf.exists():
        tag_slug = {t["id"]: t["slug"] for t in json.loads(tf.read_text())}
    slug_sid = {}
    sf = DATA / "series.jsonl"
    if sf.exists():
        for line in sf.read_text().splitlines():
            if not line.strip():
                continue
            d = json.loads(line)
            slug = d["url"].rstrip("/").split("/manga/")[-1]
            if d.get("series_id"):
                slug_sid[slug] = d["series_id"]
    return tag_slug, slug_sid

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="batasi jumlah chapter yang berhasil diproses (0=semua)")
    ap.add_argument("--delay", type=float, default=0.25)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tag_slug, slug_sid = build_map()
    print(f"Peta: {len(tag_slug)} tag, {len(slug_sid)} series terpetakan")
    done_path = OUT / "comments.done"
    done = set(done_path.read_text().splitlines()) if done_path.exists() else set()
    chapters = [json.loads(l) for l in (DATA / "chapters_api.jsonl").read_text().splitlines() if l.strip()]
    print(f"Total chapter di chapters_api.jsonl: {len(chapters)} | sudah dicek: {len(done)}")
    todo, skipped = [], 0
    for ch in chapters:
        cid = str(ch["id"])
        if cid in done:
            continue
        slug = next((tag_slug[t] for t in ch.get("tag_ids", []) if t in tag_slug and tag_slug[t] in slug_sid), None)
        if not slug:
            skipped += 1
            continue
        todo.append((ch, cid, slug, slug_sid[slug]))
    if a.limit:
        todo = todo[:a.limit]
    workers = int(os.environ.get("KOMIKU_COMMENT_WORKERS", "6"))
    print(f"Akan diproses: {len(todo)} dengan {workers} thread | dilewati (series belum terpetakan): {skipped}", flush=True)
    lock = threading.Lock()
    cnt = {"processed": 0, "with_comments": 0, "failed": 0}
    jf = (OUT / "comments.jsonl").open("a"); df = done_path.open("a")
    def work(t):
        ch, cid, slug, sid = t
        comments, meta = all_pages("comment/list", {"series_id": sid, "chapter_id": cid, "sort_type": "latest"})
        if comments is None:
            with lock: cnt["failed"] += 1
            return
        for c in comments:
            if c.get("reply_total"):
                replies, _ = all_pages("reply/list", {"comment_hash_id": c["hash_id"], "use_parent": "true", "sort_type": "latest"})
                c["replies"] = replies or []
        cd = meta.get("chapter_data") or {}
        with lock:
            if comments or cd.get("comment_total") or cd.get("reaction_total"):
                jf.write(json.dumps({"chapter_id": ch["id"], "chapter_slug": ch["slug"], "chapter_judul": ch["judul"],
                                     "series_id": sid, "series_slug": slug,
                                     "comment_total": cd.get("comment_total"), "reaction_total": cd.get("reaction_total"),
                                     "reaction_emotes": cd.get("reaction_emotes"), "comments": comments},
                                    ensure_ascii=False) + "\n")
                jf.flush()
                cnt["with_comments"] += 1
            df.write(cid + "\n"); df.flush()
            cnt["processed"] += 1
            if cnt["processed"] % 500 == 0:
                print(f"  diproses {cnt['processed']} (ada komentar/reaksi: {cnt['with_comments']}, gagal: {cnt['failed']})", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    jf.close(); df.close()
    print(f"Selesai sesi ini: diproses {cnt['processed']}, ada komentar/reaksi {cnt['with_comments']}, gagal {cnt['failed']}, dilewati (series belum terpetakan) {skipped}")

if __name__ == "__main__":
    main()

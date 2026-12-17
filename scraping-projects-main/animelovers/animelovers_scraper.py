#!/usr/bin/env python3
"""Scraper katalog publik AnimeLovers V3 (apps.animekita.org).

Hanya endpoint katalog publik tanpa login:
  fase catalog : GET anime-list.php          -> data/catalog.jsonl (dedupe per slug)
  fase details : GET series.php?url=<slug>   -> data/series_details.jsonl
  opsi chapters: GET chapter.php?url=<ep>    -> data/chapters.jsonl (dedupe per episode_id)

Resumable: slug/episode yang sudah ada di berkas .jsonl dilewati.
Jeda bawaan 1,1 detik antar request. Berhenti total bila kena HTTP 429.

Contoh:
  python3 animelovers_scraper.py                 # katalog + semua detail (lama!)
  python3 animelovers_scraper.py --limit 50      # katalog + 50 detail pertama
  python3 animelovers_scraper.py --phase catalog # hanya daftar katalog
"""
import argparse
import gzip
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://apps.animekita.org/api/v1.1.9"
HEADERS = {"User-Agent": "Dart/3.1 (dart:io)", "Accept-Encoding": "gzip"}
ROOT = Path(__file__).parent
DATA = ROOT / "data"


class RateLimited(Exception):
    pass


def fetch_json(path):
    req = urllib.request.Request(f"{BASE}/{path}", headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise RateLimited(path)
        raise
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return json.loads(body)


def read_jsonl(path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def append_jsonl(path, obj):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def phase_catalog(delay):
    groups = fetch_json("anime-list.php")
    seen = {row["url"] for row in read_jsonl(DATA / "catalog.jsonl")}
    added = 0
    for letter, items in groups.items():
        if not isinstance(items, list):
            continue
        for it in items:
            slug = it.get("url")
            if not slug or slug in seen:
                continue
            seen.add(slug)
            append_jsonl(DATA / "catalog.jsonl", {
                "slug": slug, "id": it.get("id"), "judul": it.get("judul"),
                "cover": it.get("cover"), "grup": letter,
            })
            added += 1
    print(f"catalog: +{added} baru, total tersimpan {len(seen)}")
    return seen


def phase_details(delay, limit=None, with_chapters=False):
    catalog = read_jsonl(DATA / "catalog.jsonl")
    done = {row["slug"] for row in read_jsonl(DATA / "series_details.jsonl")}
    done_eps = {row["episode_id"] for row in read_jsonl(DATA / "chapters.jsonl")}
    todo = [c for c in catalog if c["slug"] not in done]
    if limit:
        todo = todo[:limit]
    print(f"details: {len(done)} sudah ada, {len(todo)} dikerjakan run ini")
    for i, item in enumerate(todo, 1):
        slug = item["slug"]
        try:
            detail = fetch_json("series.php?url=" + urllib.parse.quote(slug))
        except RateLimited:
            print("HTTP 429 -> BERHENTI TOTAL")
            sys.exit(2)
        except Exception as e:
            print(f"[{i}/{len(todo)}] {slug}: GAGAL {type(e).__name__}: {e} (dilewati)")
            time.sleep(delay)
            continue
        d0 = (detail.get("data") or [{}])[0] if isinstance(detail, dict) else {}
        chapters = d0.get("chapter") or []
        append_jsonl(DATA / "series_details.jsonl", {
            "slug": slug, "fetched_at": int(time.time()), "data": d0,
        })
        print(f"[{i}/{len(todo)}] {slug}: {len(chapters)} episode")
        time.sleep(delay)
        if with_chapters:
            for ch in chapters:
                ep_url = ch.get("url")
                if not ep_url:
                    continue
                try:
                    chd = fetch_json("chapter.php?url=" + urllib.parse.quote(str(ep_url)) + "&reso=720p")
                except RateLimited:
                    print("HTTP 429 -> BERHENTI TOTAL")
                    sys.exit(2)
                except Exception as e:
                    print(f"    chapter {ep_url}: GAGAL {type(e).__name__} (dilewati)")
                    time.sleep(delay)
                    continue
                rows = chd.get("data") or [] if isinstance(chd, dict) else []
                for row in rows:
                    eid = row.get("episode_id")
                    if eid is not None and eid not in done_eps:
                        done_eps.add(eid)
                        append_jsonl(DATA / "chapters.jsonl", {
                            "episode_id": eid, "series_slug": slug, "data": row,
                        })
                time.sleep(delay)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--phase", choices=["catalog", "details", "all"], default="all")
    ap.add_argument("--limit", type=int, default=None, help="maks judul detail pada run ini")
    ap.add_argument("--delay", type=float, default=1.1, help="jeda antar request (detik)")
    ap.add_argument("--with-chapters", action="store_true",
                    help="ikut ambil chapter.php per episode (jauh lebih lama)")
    args = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    try:
        if args.phase in ("catalog", "all"):
            phase_catalog(args.delay)
            if args.phase == "all":
                time.sleep(args.delay)
        if args.phase in ("details", "all"):
            phase_details(args.delay, args.limit, args.with_chapters)
    except RateLimited:
        print("HTTP 429 -> BERHENTI TOTAL")
        sys.exit(2)
    print("selesai")


if __name__ == "__main__":
    main()

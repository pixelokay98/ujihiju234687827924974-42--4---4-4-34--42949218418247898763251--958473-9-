#!/usr/bin/env python3
"""Scraper metadata MusicBrainz via Web Service v2 (WS/2) resmi.

Pola mengikuti konvensi repo scraping-projects:
- satu folder per situs/proyek, kode + dokumentasi di repo;
- resumable: progres disimpan di data/state.json, entri yang sudah
  tertulis tidak ditulis ulang (dedupe berdasarkan MBID);
- penanda selesai: data/<entity>.done dibuat saat offset terakhir tercapai;
- kredensial tidak pernah ditulis ke repo (baca publik WS/2 tanpa key);
- data besar (data/*.jsonl) diarsipkan sebagai release, bukan di-commit.

Enumerasi memakai search WS/2 (query Lucene, bawaan "*") dengan
limit/offset, khusus genre memakai /genre/all. MusicBrainz membatasi
1 request/detik per IP, jadi jeda bawaan 1,1 detik. Untuk salinan penuh
yang otoritatif, MetaBrainz menyediakan dump JSON/PostgreSQL dua kali
seminggu; panen API ini untuk penjelajahan dan subset terarah (--query).

Contoh:
    python3 musicbrainz_scraper.py                     # semua entitas bawaan
    python3 musicbrainz_scraper.py --entity artist     # artist saja
    python3 musicbrainz_scraper.py --entity artist --query 'country:ID'
    python3 musicbrainz_scraper.py --max-pages 2       # uji coba
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_URL = os.environ.get("MUSICBRAINZ_API_URL",
                         "https://musicbrainz.org/ws/2")
# MusicBrainz mewajibkan User-Agent bermakna dengan kontak; tanpa itu
# request masuk pool anonim yang di-throttle/diblokir.
USER_AGENT = ("nyx-projects-scraping-projects/1.0 "
              "(https://github.com/nyx-projects/scraping-projects)")

# Batas resmi: maks 1 request/detik per IP; 503 bila terlampaui.
DEFAULT_DELAY = 1.1
MAX_LIMIT = 100

# Entitas inti WS/2 yang dipanen. "url" dan non-inti (rating/tag/
# collection) tidak dipanen: url tidak bermakna berdiri sendiri,
# sisanya data user yang butuh auth.
ENTITIES = [
    "artist", "release-group", "release", "recording", "label", "work",
    "area", "place", "event", "instrument", "series", "genre",
]

# Kunci array hasil search per entitas.
RESULT_KEYS = {
    "area": "areas",
    "artist": "artists",
    "event": "events",
    "genre": "genres",
    "instrument": "instruments",
    "label": "labels",
    "place": "places",
    "recording": "recordings",
    "release": "releases",
    "release-group": "release-groups",
    "series": "series",
    "url": "urls",
    "work": "works",
}


def fetch_json(url: str, max_retries: int = 5) -> dict:
    """Ambil satu respons JSON WS/2; tangani 503 rate limit & galat sementara."""
    for attempt in range(max_retries + 1):
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code in (429, 503) and attempt < max_retries:
                wait = _retry_after_seconds(error)
                print(f"  rate limit (HTTP {error.code}), menunggu "
                      f"{wait:.0f} detik...", file=sys.stderr)
                time.sleep(wait)
                continue
            if error.code >= 500 and attempt < max_retries:
                wait = min(60, 2 ** attempt * 5)
                print(f"  HTTP {error.code}, coba lagi dalam {wait} detik...",
                      file=sys.stderr)
                time.sleep(wait)
                continue
            raise RuntimeError(
                f"MusicBrainz menolak request (HTTP {error.code}): "
                f"{_error_body_message(error)}") from error
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt < max_retries:
                wait = min(60, 2 ** attempt * 5)
                print(f"  jaringan bermasalah ({error}), coba lagi dalam "
                      f"{wait} detik...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise

    raise RuntimeError("Melebihi batas percobaan ulang.")


def fetch_page(api_url: str, entity: str, query: str, limit: int,
               offset: int) -> tuple[list[dict], int]:
    """Satu halaman hasil search (atau /genre/all); kembalikan (entri, total)."""
    if entity == "genre":
        params = {"limit": limit, "offset": offset, "fmt": "json"}
        url = f"{api_url}/genre/all?{urllib.parse.urlencode(params)}"
        body = fetch_json(url)
        return body.get("genres") or [], int(body.get("genre-count") or 0)
    params = {"query": query, "limit": limit, "offset": offset,
              "fmt": "json"}
    url = f"{api_url}/{entity}?{urllib.parse.urlencode(params)}"
    body = fetch_json(url)
    return body.get(RESULT_KEYS[entity]) or [], int(body.get("count") or 0)


def _error_body_message(error: urllib.error.HTTPError) -> str:
    try:
        raw = error.read().decode("utf-8", errors="replace")
    except Exception:
        return error.reason or "tanpa keterangan"
    try:
        body = json.loads(raw)
        if body.get("error"):
            return str(body["error"])
    except json.JSONDecodeError:
        pass
    return raw.strip()[:300] or (error.reason or "tanpa keterangan")


def _retry_after_seconds(error: urllib.error.HTTPError) -> float:
    retry_after = error.headers.get("Retry-After")
    if retry_after:
        try:
            return max(1.0, float(retry_after))
        except ValueError:
            pass
    return 5.0


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def save_state(state_path: Path, state: dict) -> None:
    tmp = state_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    tmp.replace(state_path)


def load_seen_ids(jsonl_path: Path) -> set[str]:
    seen: set[str] = set()
    if not jsonl_path.exists():
        return seen
    with jsonl_path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                seen.add(json.loads(line)["id"])
            except (json.JSONDecodeError, KeyError, TypeError):
                continue
    return seen


def scrape_entity(entity: str, data_dir: Path, api_url: str, query: str,
                  limit: int, delay: float, max_pages: int | None,
                  start_offset: int | None) -> dict:
    """Scrape satu entitas MusicBrainz secara resumable."""
    jsonl_path = data_dir / f"{entity}.jsonl"
    done_path = data_dir / f"{entity}.done"
    state_path = data_dir / "state.json"

    state = load_state(state_path)
    entity_state = state.setdefault(entity, {})

    if done_path.exists() and start_offset is None:
        print(f"{entity}: sudah selesai ({done_path.name} ada), dilewati. "
              f"Hapus file itu untuk scrape ulang.")
        return {"entity": entity, "written": 0, "pages": 0, "done": True}

    # Query berubah = enumerasi berbeda; mulai dari offset 0 lagi,
    # dedupe MBID menjaga entri lama tidak dobel.
    if entity_state.get("query") not in (None, query):
        entity_state["next_offset"] = 0
    entity_state["query"] = query

    offset = start_offset if start_offset is not None else int(
        entity_state.get("next_offset", 0))
    seen_ids = load_seen_ids(jsonl_path)
    written = 0
    pages_done = 0

    with jsonl_path.open("a", encoding="utf-8") as out:
        while True:
            if max_pages is not None and pages_done >= max_pages:
                break
            print(f"{entity}: offset {offset}...")
            entries, total = fetch_page(api_url, entity, query, limit, offset)

            for entry in entries:
                if entry["id"] in seen_ids:
                    continue
                out.write(json.dumps(entry, ensure_ascii=False) + "\n")
                seen_ids.add(entry["id"])
                written += 1
            out.flush()
            os.fsync(out.fileno())
            pages_done += 1
            offset += len(entries)
            entity_state["next_offset"] = offset
            entity_state["total"] = total
            entity_state["total_written"] = len(seen_ids)
            save_state(state_path, state)
            print(f"  {len(entries)} entri, total tersimpan "
                  f"{len(seen_ids)} dari {total}")

            if not entries or offset >= total:
                done_path.write_text(
                    f"selesai: {len(seen_ids)} entri\n", encoding="utf-8")
                print(f"{entity}: selesai, {len(seen_ids)} entri.")
                return {"entity": entity, "written": written,
                        "pages": pages_done, "done": True}
            if delay > 0:
                time.sleep(delay)

    return {"entity": entity, "written": written, "pages": pages_done,
            "done": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scrape metadata musik dari MusicBrainz WS/2.")
    parser.add_argument("--entity", choices=ENTITIES + ["all"],
                        default="all", help="entitas (bawaan: all)")
    parser.add_argument("--query", default="*",
                        help="query Lucene untuk search (bawaan: '*', "
                             "semua entri; genre mengabaikannya)")
    parser.add_argument("--limit", type=int, default=MAX_LIMIT,
                        help=f"entri per halaman, maks {MAX_LIMIT}")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY,
                        help="jeda antar-request dalam detik "
                             f"(bawaan: {DEFAULT_DELAY}, batas resmi "
                             "1 request/detik)")
    parser.add_argument("--max-pages", type=int, default=None,
                        help="batasi jumlah halaman per entitas (uji coba)")
    parser.add_argument("--start-offset", type=int, default=None,
                        help="mulai dari offset ini, abaikan progres")
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).parent / "data",
                        help="folder output (bawaan: ./data)")
    parser.add_argument("--api-url", default=API_URL,
                        help="base URL WS/2 (bawaan: MusicBrainz resmi)")
    args = parser.parse_args(argv)

    if not 1 <= args.limit <= MAX_LIMIT:
        parser.error(f"--limit harus 1-{MAX_LIMIT}")

    args.data_dir.mkdir(parents=True, exist_ok=True)
    entities = ENTITIES if args.entity == "all" else [args.entity]

    for entity in entities:
        summary = scrape_entity(
            entity, args.data_dir, args.api_url, args.query, args.limit,
            args.delay, args.max_pages, args.start_offset)
        print(f"{summary['entity']}: +{summary['written']} entri baru, "
              f"{summary['pages']} halaman, "
              f"{'selesai' if summary['done'] else 'belum selesai'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

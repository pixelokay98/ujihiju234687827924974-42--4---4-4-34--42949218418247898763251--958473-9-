#!/usr/bin/env python3
"""Probe live endpoint katalog publik AnimeLovers (apps.animekita.org).

Hanya endpoint katalog publik tanpa login. Jeda >=1 dtk antar request.
Berhenti total bila kena 429. Hasil mentah disimpan ke data/raw/.
"""
import gzip
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://apps.animekita.org/api/v1.1.9"
HEADERS = {
    "User-Agent": "Dart/3.1 (dart:io)",
    "Accept-Encoding": "gzip",
}
RAW = Path(__file__).parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)


def fetch(name, path):
    url = f"{BASE}/{path}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
            status = resp.status
            ctype = resp.headers.get("Content-Type")
            enc = resp.headers.get("Content-Encoding")
    except urllib.error.HTTPError as e:
        body = e.read()
        status = e.code
        ctype = e.headers.get("Content-Type") if e.headers else None
        enc = None
        print(f"[{name}] HTTP {status} ({len(body)} byte)")
        (RAW / f"api_{name}.txt").write_bytes(body[:2000])
        if status == 429:
            print("429 -> BERHENTI TOTAL")
            sys.exit(2)
        return None
    except Exception as e:  # koneksi diputus dll
        print(f"[{name}] ERROR {type(e).__name__}: {e}")
        return None
    if enc == "gzip" or body[:2] == b"\x1f\x8b":
        try:
            body = gzip.decompress(body)
        except OSError:
            pass
    print(f"[{name}] HTTP {status} ctype={ctype} {len(body)} byte")
    (RAW / f"api_{name}.json").write_bytes(body)
    try:
        return json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        print(f"[{name}] respons bukan JSON valid; 200 byte pertama: {body[:200]!r}")
        return None


def main():
    delay = 1.2

    baru = fetch("baruupload_p1", "baruupload.php?page=1")
    if isinstance(baru, list):
        print(f"  baruupload p1: {len(baru)} item; contoh: {baru[0] if baru else None}")
    time.sleep(delay)

    jadwal = fetch("jadwal", "jadwal.php")
    if isinstance(jadwal, dict):
        days = jadwal.get("data", [])
        total = sum(len(d.get("animeList", [])) for d in days)
        print(f"  jadwal: {len(days)} hari, total {total} anime terjadwal")
    time.sleep(delay)

    genres = fetch("genrelist", "genrelist.php")
    if isinstance(genres, dict):
        g = genres.get("data", [{}])[0]
        print(f"  genrelist: jumlah={g.get('jumlah')}, {len(g.get('genre', []))} genre")
    time.sleep(delay)

    movies = fetch("movie", "movie.php")
    if isinstance(movies, list):
        print(f"  movie: {len(movies)} film")
    time.sleep(delay)

    search = fetch("search_naruto", "search.php?keyword=" + urllib.parse.quote("naruto"))
    first_slug = None
    if isinstance(search, dict):
        res = search.get("data", [{}])[0]
        print(f"  search naruto: jumlah={res.get('jumlah')}, {len(res.get('result', []))} hasil")
        if res.get("result"):
            first_slug = res["result"][0].get("url")
    time.sleep(delay)

    genre_page = fetch("genreseries_action_p1", "genreseries.php?url=action/&page=1")
    if isinstance(genre_page, list):
        print(f"  genreseries action p1: {len(genre_page)} item")
    time.sleep(delay)

    catalog = fetch("anime_list", "anime-list.php")
    total_catalog = None
    sample_slug = first_slug
    if isinstance(catalog, dict):
        total_catalog = sum(len(v) for v in catalog.values() if isinstance(v, list))
        print(f"  anime-list: {len(catalog)} grup huruf, TOTAL {total_catalog} judul")
        for v in catalog.values():
            if isinstance(v, list) and v:
                sample_slug = sample_slug or v[0].get("url")
                break
    time.sleep(delay)

    ep_slug = None
    if sample_slug:
        detail = fetch("series_detail", "series.php?url=" + urllib.parse.quote(sample_slug))
        if isinstance(detail, dict):
            d0 = detail.get("data", [{}])[0]
            ch = d0.get("chapter") or []
            print(f"  series '{sample_slug}': judul={d0.get('judul')!r} status={d0.get('status')} "
                  f"rating={d0.get('rating')} episode={len(ch)}")
            if ch:
                ep0 = ch[0]
                print(f"  contoh chapter[0]: {ep0}")
                if isinstance(ep0, dict):
                    ep_slug = ep0.get("url") or ep0.get("link") or ep0.get("id")
        time.sleep(delay)

    if ep_slug:
        ch = fetch("chapter_episode", "chapter.php?url=" + urllib.parse.quote(str(ep_slug)) + "&reso=720p")
        print(f"  chapter respons (ringkas): {json.dumps(ch)[:600] if ch is not None else None}")

    print(f"\nTOTAL KATALOG (anime-list.php): {total_catalog}")


if __name__ == "__main__":
    main()

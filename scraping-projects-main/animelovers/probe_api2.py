#!/usr/bin/env python3
"""Probe lanjutan: versi API lain, host animeverse.id, sampel episode per series."""
import gzip
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
HEADERS = {"User-Agent": "Dart/3.1 (dart:io)", "Accept-Encoding": "gzip"}


def fetch(url, headers=None, follow=True):
    req = urllib.request.Request(url, headers=headers or HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
                try:
                    body = gzip.decompress(body)
                except OSError:
                    pass
            return resp.status, resp.geturl(), body
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("429 -> BERHENTI")
            sys.exit(2)
        return e.code, url, e.read()
    except Exception as e:
        return None, url, f"{type(e).__name__}: {e}".encode()


def jget(url):
    st, final, body = fetch(url)
    try:
        return st, json.loads(body)
    except Exception:
        return st, None


def main():
    # 1) versi API lain: v1.1.8 baruupload
    st, d = jget("https://apps.animekita.org/api/v1.1.8/baruupload.php?page=1")
    print(f"v1.1.8 baruupload: HTTP {st}, item={len(d) if isinstance(d, list) else d}")
    time.sleep(1.2)

    # 2) api.animeverse.id rank frames manifest (aset publik dari APK)
    st, final, body = fetch("https://api.animeverse.id/assets/rank_frames/manifest.json",
                             headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "gzip"})
    print(f"api.animeverse.id rank_frames/manifest.json: HTTP {st}, {len(body)} byte")
    (RAW / "rank_frames_manifest.json").write_bytes(body[:100000])
    time.sleep(1.2)

    # 3) go.animeverse.id deep link series
    st, final, body = fetch("https://go.animeverse.id/series.php?url=1piece-sub-indo",
                            headers={"User-Agent": "Mozilla/5.0 (Linux; Android 13)"})
    print(f"go.animeverse.id/series.php: HTTP {st}, final={final}, {len(body)} byte")
    (RAW / "go_series_link.html").write_bytes(body[:50000])
    time.sleep(1.2)

    # 4) sampel detail series dari katalog mentah (4 judul dari grup berbeda)
    catalog = json.loads((RAW / "api_anime_list.json").read_bytes())
    picks = []
    for key in ["A", "G", "N", "S"]:
        for v in catalog.get(key, []):
            picks.append(v["url"])
            break
    total_eps = 0
    for slug in picks:
        st, d = jget("https://apps.animekita.org/api/v1.1.9/series.php?url=" + urllib.parse.quote(slug))
        if isinstance(d, dict) and d.get("data"):
            d0 = d["data"][0]
            n = len(d0.get("chapter") or [])
            total_eps += n
            print(f"  series {slug!r}: HTTP {st} judul={d0.get('judul')!r} episode={n} status={d0.get('status')}")
        else:
            print(f"  series {slug!r}: HTTP {st} respons tak terduga")
        time.sleep(1.2)
    if picks:
        print(f"rata-rata episode/series pada sampel: {total_eps/len(picks):.1f}")

    # 5) paginasi baruupload: halaman 2 dan halaman 10
    for p in (2, 10):
        st, d = jget(f"https://apps.animekita.org/api/v1.1.9/baruupload.php?page={p}")
        print(f"baruupload page {p}: HTTP {st}, item={len(d) if isinstance(d, list) else d}")
        time.sleep(1.2)


if __name__ == "__main__":
    main()

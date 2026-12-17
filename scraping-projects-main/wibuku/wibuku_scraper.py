#!/usr/bin/env python3
"""Scraper metadata publik aplikasi Wibuku dari listing Google Play.

Pola mengikuti konvensi repo scraping-projects:
- satu folder per situs/proyek, kode + dokumentasi di repo;
- output snapshot JSONL di data/, penanda data/app.done per jalan;
- kredensial tidak pernah ditulis ke repo;
- data besar diarsipkan sebagai release, bukan di-commit.

Ruang lingkup: hanya permukaan publik (listing Google Play paket
wibuku.app.wibuku). Wibuku tidak punya situs katalog/API publik yang
ditemukan; backend-nya privat di dalam aplikasi Android dan tidak
dipetakan di proyek ini, jadi katalog episode/stream tidak dipanen.

Contoh:
    python3 wibuku_scraper.py            # ambil snapshot listing terbaru
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PACKAGE_ID = "wibuku.app.wibuku"
LISTING_URL = f"https://play.google.com/store/apps/details?id={PACKAGE_ID}"
USER_AGENT = ("nyx-projects/scraping-projects wibuku metadata scraper "
              "(personal archive)")


def fetch_listing(url: str = LISTING_URL, max_retries: int = 3) -> str:
    """Ambil HTML listing Google Play; tangani galat sementara."""
    for attempt in range(max_retries + 1):
        request = urllib.request.Request(
            url,
            headers={"Accept": "text/html", "User-Agent": USER_AGENT},
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as error:
            if error.code >= 500 and attempt < max_retries:
                wait = min(60, 2 ** attempt * 5)
                print(f"  HTTP {error.code}, coba lagi dalam {wait} detik...",
                      file=sys.stderr)
                time.sleep(wait)
                continue
            raise RuntimeError(
                f"Google Play menolak request (HTTP {error.code})") from error
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt < max_retries:
                wait = min(60, 2 ** attempt * 5)
                print(f"  jaringan bermasalah ({error}), coba lagi dalam "
                      f"{wait} detik...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("Melebihi batas percobaan ulang.")


def _search(patterns: list[str], text: str) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return html.unescape(match.group(1)).strip()
    return None


def parse_listing(page_html: str) -> dict:
    """Ekstrak field listing yang stabil; field tak ditemukan = None."""
    title = _search([
        r"<title>([^<]+?)(?:\s*[-–]\s*Apps on Google Play)?</title>",
        r'property="og:title"\s+content="([^"]+)"',
    ], page_html)
    description = _search([
        r'property="og:description"\s+content="([^"]+)"',
        r'name="description"\s+content="([^"]+)"',
    ], page_html)
    rating = _search([
        r'"ratingValue"\s*:\s*"?([0-9]+(?:\.[0-9]+)?)',
        r"Rating:\s*</[^>]+>\s*([0-9]+(?:\.[0-9]+)?)",
        r"\b([0-5]\.[0-9])\s*star\b",
    ], page_html)
    ratings_count = _search([
        r'"ratingCount"\s*:\s*"?([0-9,]+)',
        r"\(([0-9,]+)\s+ratings?\)",
    ], page_html)
    updated = _search([
        r"Updated on(?:\s|<[^>]+>)*([A-Z][a-z]{2,8}\s+\d{1,2},\s+\d{4})",
    ], page_html)
    if title:
        title = re.sub(r"\s*[-–]\s*Apps on Google Play$", "", title)
    return {
        "package_id": PACKAGE_ID,
        "listing_url": LISTING_URL,
        "title": title,
        "description": description,
        "rating": float(rating) if rating else None,
        "ratings_count": (int(ratings_count.replace(",", ""))
                          if ratings_count else None),
        "updated_on": updated,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }


def scrape(data_dir: Path, url: str = LISTING_URL) -> dict:
    """Ambil satu snapshot listing dan tambahkan ke data/app.jsonl."""
    data_dir.mkdir(parents=True, exist_ok=True)
    snapshot = parse_listing(fetch_listing(url))
    jsonl_path = data_dir / "app.jsonl"
    with jsonl_path.open("a", encoding="utf-8") as out:
        out.write(json.dumps(snapshot, ensure_ascii=False) + "\n")
    (data_dir / "app.done").write_text(
        f"snapshot: {snapshot['fetched_at']}\n", encoding="utf-8")
    return snapshot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ambil metadata publik aplikasi Wibuku dari Google Play.")
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).parent / "data",
                        help="folder output (bawaan: ./data)")
    parser.add_argument("--url", default=LISTING_URL,
                        help="URL listing (bawaan: Google Play Wibuku)")
    args = parser.parse_args(argv)

    snapshot = scrape(args.data_dir, args.url)
    print(json.dumps(snapshot, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

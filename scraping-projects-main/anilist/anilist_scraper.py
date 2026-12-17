#!/usr/bin/env python3
"""Scraper metadata AniList (anime & manga) via GraphQL API resmi.

Pola mengikuti konvensi repo scraping-projects:
- satu folder per situs/proyek, kode + dokumentasi di repo;
- resumable: progres disimpan di data/state.json, entri yang sudah
  tertulis tidak ditulis ulang (dedupe berdasarkan id);
- penanda selesai: data/<type>.done dibuat saat batch id terakhir tercapai;
- Page AniList dibatasi kedalaman 5.000 entri (page x perPage), jadi panen
  berjalan per batch rentang id (id_in) sampai id maksimum tipe tersebut;
- kredensial tidak pernah ditulis ke repo (API publik AniList tidak
  membutuhkan token untuk data media);
- data besar (data/*.jsonl) diarsipkan sebagai release, bukan di-commit.

Contoh:
    python3 anilist_scraper.py                  # anime + manga, lanjut dari progres
    python3 anilist_scraper.py --type anime     # anime saja
    python3 anilist_scraper.py --max-pages 2    # uji coba 2 halaman per tipe
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API_URL = os.environ.get("ANILIST_API_URL", "https://graphql.anilist.co")
USER_AGENT = "nyx-projects/scraping-projects anilist scraper (personal archive)"

# AniList: batas normal 90 req/menit, saat degraded 30 req/menit.
# Jeda bawaan 2,1 detik menjaga laju di bawah 30 req/menit.
DEFAULT_DELAY = 2.1
MAX_PER_PAGE = 50
MAX_PAGE_DEPTH = 5000  # batas page * perPage pada query Page AniList

MEDIA_QUERY = """
query ($page: Int, $perPage: Int, $type: MediaType, $idIn: [Int]) {
  Page(page: $page, perPage: $perPage) {
    pageInfo {
      currentPage
      hasNextPage
    }
    media(type: $type, id_in: $idIn, sort: ID) {
      id
      idMal
      title { romaji english native }
      type
      format
      status
      description(asHtml: false)
      startDate { year month day }
      endDate { year month day }
      season
      seasonYear
      episodes
      duration
      chapters
      volumes
      countryOfOrigin
      source
      genres
      tags { id name rank isMediaSpoiler }
      averageScore
      meanScore
      popularity
      favourites
      isAdult
      siteUrl
      coverImage { extraLarge large medium color }
      bannerImage
      studios {
        edges {
          isMain
          node { id name isAnimationStudio }
        }
      }
      relations {
        edges {
          relationType
          node {
            id
            type
            format
            title { romaji english native }
          }
        }
      }
      updatedAt
    }
  }
}
"""


MAX_ID_QUERY = """
query ($type: MediaType) {
  Page(page: 1, perPage: 1) {
    media(type: $type, sort: ID_DESC) { id }
  }
}
"""


def graphql_request(api_url: str, query: str, variables: dict,
                    max_retries: int = 5) -> dict:
    """Kirim satu request GraphQL; tangani 429 dan galat sementara."""
    payload = json.dumps({"query": query, "variables": variables}).encode()

    for attempt in range(max_retries + 1):
        request = urllib.request.Request(
            api_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
                # AniList menolak (403) request tanpa Referer; header ini
                # menamai proyek ini sendiri, bukan menyamar jadi situsnya.
                "Referer": "https://github.com/nyx-projects/scraping-projects",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code == 429 and attempt < max_retries:
                wait = _retry_after_seconds(error)
                print(f"  rate limit (429), menunggu {wait:.0f} detik...",
                      file=sys.stderr)
                time.sleep(wait)
                continue
            if error.code >= 500 and attempt < max_retries:
                wait = min(60, 2 ** attempt * 5)
                print(f"  HTTP {error.code}, coba lagi dalam {wait} detik...",
                      file=sys.stderr)
                time.sleep(wait)
                continue
            raise RuntimeError(
                f"AniList menolak request (HTTP {error.code}): "
                f"{_error_body_message(error)}") from error
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt < max_retries:
                wait = min(60, 2 ** attempt * 5)
                print(f"  jaringan bermasalah ({error}), coba lagi dalam "
                      f"{wait} detik...", file=sys.stderr)
                time.sleep(wait)
                continue
            raise

        if body.get("errors"):
            messages = "; ".join(
                str(e.get("message", e)) for e in body["errors"])
            raise RuntimeError(f"AniList GraphQL error: {messages}")
        return body["data"]

    raise RuntimeError("Melebihi batas percobaan ulang.")


def fetch_page(api_url: str, media_type: str, page: int, per_page: int,
               id_in: list[int]) -> dict:
    """Ambil satu halaman media dalam satu batch rentang id."""
    data = graphql_request(api_url, MEDIA_QUERY, {
        "page": page, "perPage": per_page, "type": media_type,
        "idIn": id_in,
    })
    return data["Page"]


def fetch_max_id(api_url: str, media_type: str) -> int:
    """Id media terbesar untuk tipe ini (batas atas batch panen)."""
    data = graphql_request(api_url, MAX_ID_QUERY, {"type": media_type})
    media = data["Page"].get("media") or []
    return int(media[0]["id"]) if media else 0


def _error_body_message(error: urllib.error.HTTPError) -> str:
    try:
        raw = error.read().decode("utf-8", errors="replace")
    except Exception:
        return error.reason or "tanpa keterangan"
    try:
        body = json.loads(raw)
        messages = [str(e.get("message", e)) for e in body.get("errors", [])]
        if messages:
            return "; ".join(messages)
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
    reset = error.headers.get("X-RateLimit-Reset")
    if reset:
        try:
            return max(1.0, float(reset) - time.time() + 1)
        except ValueError:
            pass
    return 60.0


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def save_state(state_path: Path, state: dict) -> None:
    tmp = state_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    tmp.replace(state_path)


def load_seen_ids(jsonl_path: Path) -> set[int]:
    seen: set[int] = set()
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


def scrape_type(media_type: str, data_dir: Path, api_url: str,
                per_page: int, delay: float, max_pages: int | None,
                start_id: int | None) -> dict:
    """Scrape satu tipe media (ANIME/MANGA) per batch id, resumable.

    Page AniList dibatasi kedalaman 5.000 entri, jadi katalog tidak bisa
    di-page lurus sampai habis. Panen berjalan per batch rentang id
    (id_in) sebesar batas kedalaman itu, dari id 1 sampai id maksimum.
    """
    slug = media_type.lower()
    jsonl_path = data_dir / f"{slug}.jsonl"
    done_path = data_dir / f"{slug}.done"
    state_path = data_dir / "state.json"
    batch_size = max(per_page, (MAX_PAGE_DEPTH // per_page) * per_page)

    state = load_state(state_path)
    type_state = state.setdefault(slug, {})

    if done_path.exists() and start_id is None:
        print(f"{slug}: sudah selesai ({done_path.name} ada), dilewati. "
              f"Hapus file itu untuk scrape ulang.")
        return {"type": slug, "written": 0, "pages": 0, "done": True}

    max_id = int(type_state.get("max_id") or 0)
    if not max_id:
        max_id = fetch_max_id(api_url, media_type)
        type_state["max_id"] = max_id
        save_state(state_path, state)
        if delay > 0:
            time.sleep(delay)
    print(f"{slug}: id maksimum {max_id}, batch {batch_size} id")

    batch_start = start_id if start_id is not None else int(
        type_state.get("next_batch_start", 1))
    page = 1 if start_id is not None else int(type_state.get("next_page", 1))
    seen_ids = load_seen_ids(jsonl_path)
    written = 0
    pages_done = 0

    with jsonl_path.open("a", encoding="utf-8") as out:
        while batch_start <= max_id:
            if max_pages is not None and pages_done >= max_pages:
                break
            batch_end = min(batch_start + batch_size - 1, max_id)
            id_in = list(range(batch_start, batch_end + 1))
            print(f"{slug}: batch id {batch_start}-{batch_end}, "
                  f"halaman {page}...")
            result = fetch_page(api_url, media_type, page, per_page, id_in)
            media = result.get("media") or []
            has_next = bool((result.get("pageInfo") or {}).get("hasNextPage"))

            for entry in media:
                if entry["id"] in seen_ids:
                    continue
                out.write(json.dumps(entry, ensure_ascii=False) + "\n")
                seen_ids.add(entry["id"])
                written += 1
            out.flush()
            os.fsync(out.fileno())
            pages_done += 1
            print(f"  {len(media)} entri, total tersimpan {len(seen_ids)}")

            if has_next and media:
                page += 1
            else:
                batch_start = batch_end + 1
                page = 1
            type_state["next_batch_start"] = batch_start
            type_state["next_page"] = page
            type_state["total_written"] = len(seen_ids)
            save_state(state_path, state)

            if batch_start > max_id:
                done_path.write_text(
                    f"selesai: {len(seen_ids)} entri\n", encoding="utf-8")
                print(f"{slug}: selesai, {len(seen_ids)} entri.")
                return {"type": slug, "written": written,
                        "pages": pages_done, "done": True}
            if delay > 0:
                time.sleep(delay)

    return {"type": slug, "written": written, "pages": pages_done,
            "done": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scrape metadata anime & manga dari AniList GraphQL API.")
    parser.add_argument("--type", choices=["anime", "manga", "both"],
                        default="both", help="tipe media (bawaan: both)")
    parser.add_argument("--per-page", type=int, default=MAX_PER_PAGE,
                        help=f"entri per halaman, maks {MAX_PER_PAGE}")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY,
                        help="jeda antar-request dalam detik "
                             f"(bawaan: {DEFAULT_DELAY})")
    parser.add_argument("--max-pages", type=int, default=None,
                        help="batasi jumlah halaman per tipe (untuk uji coba)")
    parser.add_argument("--start-id", type=int, default=None,
                        help="mulai dari batch id ini, abaikan progres")
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).parent / "data",
                        help="folder output (bawaan: ./data)")
    parser.add_argument("--api-url", default=API_URL,
                        help="endpoint GraphQL (bawaan: AniList resmi)")
    args = parser.parse_args(argv)

    if not 1 <= args.per_page <= MAX_PER_PAGE:
        parser.error(f"--per-page harus 1-{MAX_PER_PAGE}")

    args.data_dir.mkdir(parents=True, exist_ok=True)
    types = ["ANIME", "MANGA"] if args.type == "both" else [args.type.upper()]

    for media_type in types:
        summary = scrape_type(
            media_type, args.data_dir, args.api_url, args.per_page,
            args.delay, args.max_pages, args.start_id)
        print(f"{summary['type']}: +{summary['written']} entri baru, "
              f"{summary['pages']} halaman, "
              f"{'selesai' if summary['done'] else 'belum selesai'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

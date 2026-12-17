#!/usr/bin/env python3
"""Scraper metadata katalog anime OmnifyAnime (anime.omnifylabs.sbs).

Membutuhkan API key milik sendiri di environment variable
OMNIFYANIME_API_KEY, dikirim sebagai header X-API-Key. Tanpa key
scraper berhenti dengan pesan jelas. Hanya metadata katalog
/anime/list yang dipanen; endpoint stream tidak disentuh.
"""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

BASE_URL = "https://anime.omnifylabs.sbs"
USER_AGENT = "nyx-projects-scraping-projects/1.0 (+https://github.com/nyx-projects/scraping-projects)"


class AuthError(RuntimeError):
    pass


class RateLimitError(RuntimeError):
    pass


def fetch_page(base_url, api_key, page, per_page, timeout=30):
    qs = urllib.parse.urlencode({"page": page, "per_page": per_page})
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/anime/list?{qs}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json", "X-API-Key": api_key},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        if e.code in (401, 403):
            raise AuthError(f"HTTP {e.code}: API key ditolak/hilang. {body}") from e
        if e.code == 429:
            raise RateLimitError(f"HTTP 429: batas laju tercapai, berhenti. Retry-After={e.headers.get('Retry-After')}") from e
        raise RuntimeError(f"HTTP {e.code}: {body}") from e
    except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
        raise RuntimeError(f"galat jaringan: {e}") from e


def extract_items(payload):
    data = payload.get("data") if isinstance(payload, dict) else payload
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("items", "results", "anime", "list", "data"):
            if isinstance(data.get(key), list):
                return data[key]
    return []


def item_key(item):
    if isinstance(item, dict):
        for key in ("id", "slug", "url"):
            if item.get(key) is not None:
                return str(item[key])
    return None


def harvest(base_url, api_key, data_dir, per_page=50, delay=1.3, max_pages=None, start_page=None):
    data_dir = Path(data_dir); data_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_dir / "anime.jsonl"
    state_path = data_dir / "state.json"
    done_path = data_dir / "anime.done"
    seen = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                k = item_key(json.loads(line))
                if k: seen.add(k)
    page = start_page or 1
    if start_page is None and state_path.exists():
        page = int(json.loads(state_path.read_text(encoding="utf-8")).get("next_page", 1))
    written = 0; pages = 0
    while True:
        if max_pages is not None and pages >= max_pages:
            break
        payload = fetch_page(base_url, api_key, page, per_page)
        items = extract_items(payload)
        pages += 1
        if not items:
            done_path.write_text(f"selesai halaman {page}\n", encoding="utf-8")
            break
        with out_path.open("a", encoding="utf-8") as fh:
            for item in items:
                k = item_key(item)
                if k and k in seen:
                    continue
                if k: seen.add(k)
                fh.write(json.dumps(item, ensure_ascii=False) + "\n"); written += 1
        page += 1
        state_path.write_text(json.dumps({"next_page": page, "total_seen": len(seen)}), encoding="utf-8")
        if len(items) < per_page:
            done_path.write_text(f"selesai halaman {page - 1}\n", encoding="utf-8")
            break
        time.sleep(delay)
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-url", default=BASE_URL)
    ap.add_argument("--data-dir", default=str(Path(__file__).parent / "data"))
    ap.add_argument("--per-page", type=int, default=50)
    ap.add_argument("--delay", type=float, default=1.3)
    ap.add_argument("--max-pages", type=int, default=None)
    ap.add_argument("--start-page", type=int, default=None)
    args = ap.parse_args(argv)
    api_key = os.environ.get("OMNIFYANIME_API_KEY", "").strip()
    if not api_key:
        print("OMNIFYANIME_API_KEY belum diset. Endpoint data OmnifyAnime butuh API key "
              "milik sendiri (registrasi lewat bot Telegram @omnifylabs1_bot). "
              "Set environment variable itu lalu jalankan ulang.", file=sys.stderr)
        return 2
    try:
        written = harvest(args.base_url, api_key, args.data_dir, args.per_page,
                          max(args.delay, 1.2), args.max_pages, args.start_page)
    except (AuthError, RateLimitError, RuntimeError) as e:
        print(str(e), file=sys.stderr); return 1
    print(f"tertulis {written} entri baru ke {args.data_dir}/anime.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

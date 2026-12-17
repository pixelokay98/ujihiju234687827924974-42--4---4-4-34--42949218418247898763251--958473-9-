#!/usr/bin/env python3
"""Scraper metadata katalog kreator Coomer (coomer.st).

Hanya metadata katalog: service, id, name, favorited, updated, indexed.
Tidak mengambil post, media, atau tautan file apa pun.
"""
import argparse
import gzip
import http.client
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://coomer.st/api/v1"
USER_AGENT = "nyx-projects-scraping-projects/1.0 (https://github.com/nyx-projects/scraping-projects)"
FIELDS = ("id", "name", "service", "favorited", "updated", "indexed")


def fetch_creators(api_url, timeout=120):
    req = urllib.request.Request(
        api_url.rstrip("/") + "/creators",
        headers={"User-Agent": USER_AGENT, "Accept": "text/css"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                body = gzip.decompress(body)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} dari /creators") from exc
    except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError) as exc:
        raise RuntimeError(f"galat jaringan: {exc}") from exc
    data = json.loads(body.decode("utf-8"))
    if not isinstance(data, list):
        raise RuntimeError("respons /creators bukan array")
    return data


def load_seen(path):
    seen = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            seen.add((row.get("service"), row.get("id")))
    return seen


def harvest(data_dir, api_url=API_URL, service=None, limit=None, delay=1.3):
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_dir / "creators.jsonl"
    state_path = data_dir / "state.json"
    done_path = data_dir / "creators.done"
    seen = load_seen(out_path)
    creators = fetch_creators(api_url)
    total_source = len(creators)
    written = 0
    with out_path.open("a", encoding="utf-8") as fh:
        for creator in creators:
            if service and creator.get("service") != service:
                continue
            key = (creator.get("service"), creator.get("id"))
            if key in seen:
                continue
            row = {field: creator.get(field) for field in FIELDS}
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            seen.add(key)
            written += 1
            if limit is not None and written >= limit:
                break
    complete = limit is None
    state = {
        "source_total": total_source,
        "stored_total": len(seen),
        "written_this_run": written,
        "service_filter": service,
        "complete": complete,
    }
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    if complete:
        done_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return state


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=str(Path(__file__).parent / "data"))
    parser.add_argument("--api-url", default=API_URL)
    parser.add_argument("--service", choices=["onlyfans", "fansly", "candfans"], default=None)
    parser.add_argument("--limit", type=int, default=None, help="batasi jumlah baris baru (panen sebagian)")
    parser.add_argument("--delay", type=float, default=1.3, help="jeda minimum antar-request (detik)")
    args = parser.parse_args(argv)
    if args.delay < 1.2:
        parser.error("--delay minimum 1.2 detik")
    try:
        state = harvest(args.data_dir, args.api_url, args.service, args.limit, args.delay)
    except RuntimeError as exc:
        print(f"berhenti: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(state, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

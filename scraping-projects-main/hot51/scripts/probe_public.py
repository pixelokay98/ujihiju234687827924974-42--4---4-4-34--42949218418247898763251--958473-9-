#!/usr/bin/env python3
"""Probe a small allowlist of public, read-only endpoints. GET only, no auth.

Stops immediately on HTTP 429. Raw bodies stay in data/raw/probes/ and are
never printed; only status, size, content type and JSON shape are reported.
A sanitized summary (base, path, status, bytes, errorCode; no raw body) is
written to data/raw/probes/probe_results.json for build_docs.py to read.
"""
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "probes"
OUT.mkdir(parents=True, exist_ok=True)

BASES = ["https://api.apidsh.com/501/api", "https://api.apidsh.com"]
PATHS = [
    "/plr/v2/public/anchor-live/areas/get",
    "/plr/languages/get.json",
    "/plr/app-versions/client/latest",
    "/plr/zbliv/public/live/app/liveCenter",
    "/scrolliv/live/app/home/get-live-list.json",
    "/zbliv/public/live/get/tipCfg.json",
]


def shape(obj, depth=0):
    if depth > 2:
        return type(obj).__name__
    if isinstance(obj, dict):
        return {k: shape(v, depth + 1) for k, v in list(obj.items())[:25]}
    if isinstance(obj, list):
        return [f"list[{len(obj)}]", shape(obj[0], depth + 1) if obj else None]
    if isinstance(obj, str):
        return f"str[{len(obj)}]"
    return type(obj).__name__


def main():
    results = []
    # First settle the base join with one path on both bases, then probe the
    # rest only on a base that answered with a non-404.
    plan = [(BASES[0], PATHS[0]), (BASES[1], PATHS[0])]
    chosen = None
    idx = 0
    while idx < len(plan):
        base, path = plan[idx]
        idx += 1
        url = base + path
        req = urllib.request.Request(url, headers={"User-Agent": "HOT51-public-audit/1.0", "Accept": "application/json"})
        status = None
        body = b""
        ctype = None
        error = None
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                status = resp.status
                ctype = resp.headers.get("Content-Type")
                body = resp.read(2_000_000)
        except urllib.error.HTTPError as e:
            status = e.code
            ctype = e.headers.get("Content-Type") if e.headers else None
            try:
                body = e.read(200_000)
            except Exception:
                body = b""
            if status == 429:
                print("STOP 429", url, "Retry-After:", e.headers.get("Retry-After") if e.headers else None)
                results.append({"base": base, "path": path, "url": url,
                                "status": status, "bytes": len(body),
                                "errorCode": None, "error": None, "stopped": True})
                break
        except Exception as e:  # network errors incl. disconnects
            error = f"{type(e).__name__}: {e}"
        name = hashlib.sha256(url.encode()).hexdigest()[:12] + ".bin"
        (OUT / name).write_bytes(body)
        entry = {"base": base, "path": path, "url": url, "status": status,
                 "content_type": ctype, "bytes": len(body), "raw_file": name,
                 "error": error, "errorCode": None}
        try:
            parsed = json.loads(body.decode("utf-8", "replace"))
            entry["json_shape"] = shape(parsed)
            if isinstance(parsed, dict):
                if isinstance(parsed.get("errorCode"), (int, str)):
                    entry["errorCode"] = parsed["errorCode"]
                for k in ("code", "msg", "message", "status", "success"):
                    if k in parsed and isinstance(parsed[k], (int, bool)):
                        entry[k] = parsed[k]
                    elif k in parsed and isinstance(parsed[k], str) and len(parsed[k]) <= 80:
                        entry[k] = parsed[k]
        except Exception:
            entry["json_shape"] = None
        results.append(entry)
        print(json.dumps(entry, ensure_ascii=False)[:1200])
        if chosen is None and status and status != 404 and base == BASES[0]:
            chosen = base
            plan.extend((chosen, p) for p in PATHS[1:])
        elif chosen is None and idx == 2 and status and status != 404:
            chosen = base
            plan.extend((chosen, p) for p in PATHS[1:])
        time.sleep(1.2)
    (OUT / "probe_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    print("chosen_base", chosen, "probed", len(results))


if __name__ == "__main__":
    main()

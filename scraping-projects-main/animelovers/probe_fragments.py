#!/usr/bin/env python3
"""Cek keberadaan path .php yang terbaca sebagai fragmen string di libapp.so.

Hanya mencatat status + struktur kunci teratas respons. Isi baris data
pengguna tidak disimpan dan tidak dicetak.
"""
import gzip
import json
import time
import urllib.error
import urllib.request

BASE = "https://apps.animekita.org/api/v1.1.9"
HEADERS = {"User-Agent": "Dart/3.1 (dart:io)", "Accept-Encoding": "gzip"}
FRAGMENTS = ["model/leaderboard.php", "eventKontribusiReward.php", "model/report/laporanOtomatis.php"]

for frag in FRAGMENTS:
    req = urllib.request.Request(f"{BASE}/{frag}", headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            body = resp.read()
            status = resp.status
    except urllib.error.HTTPError as e:
        body = e.read()
        status = e.code
    except Exception as e:
        print(f"{frag}: ERROR {type(e).__name__}: {e}")
        time.sleep(1.2)
        continue
    if body[:2] == b"\x1f\x8b":
        try:
            body = gzip.decompress(body)
        except OSError:
            pass
    desc = f"{len(body)} byte"
    try:
        d = json.loads(body)
        if isinstance(d, dict):
            desc += f", JSON dict keys={list(d.keys())[:8]}"
            for k, v in d.items():
                if isinstance(v, list):
                    desc += f", {k}: list[{len(v)}]"
        elif isinstance(d, list):
            desc += f", JSON list[{len(d)}]"
            if d and isinstance(d[0], dict):
                desc += f" item keys={list(d[0].keys())[:10]}"
    except Exception:
        desc += f", non-JSON: {body[:80]!r}"
    print(f"{frag}: HTTP {status}, {desc}")
    time.sleep(1.2)

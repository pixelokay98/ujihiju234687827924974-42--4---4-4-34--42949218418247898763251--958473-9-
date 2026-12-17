#!/usr/bin/env python3
"""Worker potongan (stride) untuk panen paralel Arctic Shift.

Pemakaian: python3 run_chunk.py <file.jsonl> <idx> <n> [sleep] [exclude_csv]
- Mengambil subreddit pada posisi idx, idx+n, idx+2n, ... dari daftar.
- Marker .done bersama (harvest.phase_c) mencegah kerja ganda antar worker.
- Argumen exclude_csv: nama subreddit (huruf kecil, pisah koma) yang dilewati
  SEBELUM pemotongan stride (mis. indonesia yang ditangani jalur cepat).
"""
import json
import sys

import harvest

path, idx, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
if len(sys.argv) > 4:
    harvest.SLEEP = float(sys.argv[4])
exclude = set()
if len(sys.argv) > 5:
    exclude = {x.strip().lower() for x in sys.argv[5].split(",") if x.strip()}

subs = [json.loads(l) for l in open(path, encoding="utf-8")]
subs = [s for s in subs if (s.get("display_name") or "").lower() not in exclude]
mine = subs[idx::n]
harvest.log(
    f"=== Chunk {idx}/{n} dari {path} dimulai: {len(mine)} subreddit, "
    f"SLEEP={harvest.SLEEP} ===")
harvest.phase_c(mine)
harvest.log(f"=== Chunk {idx}/{n} dari {path} selesai ===")

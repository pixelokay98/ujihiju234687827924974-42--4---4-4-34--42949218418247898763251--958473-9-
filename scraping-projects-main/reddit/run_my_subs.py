#!/usr/bin/env python3
"""Panen subreddit langganan pribadi user (Organic-Law7298) lewat
Arctic Shift, memakai mesin harvest.phase_c yang sama (marker .done
bersama dengan panen utama, jadi tidak ada kerja ganda).
Daftar subreddit: data/my_subreddits.jsonl (dari fetch_my_subs.py)."""
import json
import os

import harvest

MY_SUBS_FILE = os.path.join(harvest.DATA, "my_subreddits.jsonl")

subs = [json.loads(l) for l in open(MY_SUBS_FILE, encoding="utf-8")]
assert subs, "data/my_subreddits.jsonl kosong"
harvest.log("=== Panen langganan saya dimulai ===")
harvest.phase_c(subs)
harvest.log("=== Panen langganan saya selesai ===")

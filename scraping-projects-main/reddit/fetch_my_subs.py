#!/usr/bin/env python3
"""Ambil metadata subreddit langganan pribadi user dari Arctic Shift.
Sumber nama: data/my_subscriptions_raw.json (44 subreddit; profil user
u_pikomlok diabaikan). Hasil: data/my_subreddits.jsonl urut subscriber
menurun. Nama tak ditemukan tetap disertakan dengan metadata minimal.
"""
import json
import os
import time

import harvest

RAW = os.path.join(harvest.DATA, "my_subscriptions_raw.json")
OUT = os.path.join(harvest.DATA, "my_subreddits.jsonl")


def main():
    raw = json.load(open(RAW, encoding="utf-8"))
    names = raw.get("subreddits") or []
    harvest.log(f"Ambil metadata {len(names)} subreddit langganan...")
    records = []
    for name in names:
        rec = None
        try:
            resp = harvest.fetch_retry("/api/subreddits/search",
                                       {"subreddit": name})
            for r in resp.get("data") or []:
                if (r.get("display_name") or "").lower() == name.lower():
                    rec = r
                    break
        except Exception as e:
            harvest.log(f"  r/{name}: error {type(e).__name__}: {e}")
        if rec is None:
            harvest.log(f"  r/{name}: TIDAK ditemukan di Arctic Shift, "
                        f"pakai metadata minimal")
            rec = {"display_name": name}
        records.append(rec)
        harvest.log(f"  r/{name}: subscribers={rec.get('subscribers')}")
        time.sleep(harvest.SLEEP)
    records.sort(key=lambda r: -(r.get("subscribers") or 0))
    with open(OUT, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    harvest.log(f"Metadata langganan SELESAI: {len(records)} subreddit "
                f"-> {OUT}")


if __name__ == "__main__":
    main()

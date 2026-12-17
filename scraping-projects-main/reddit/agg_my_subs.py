#!/usr/bin/env python3
"""Estimasi agregat tahunan (1 percobaan saja per jenis) untuk
5 subreddit langganan terbesar. Hasil: data/my_subs_estimates.json.
422/timeout dicatat sebagai unknown, tidak dihabiskan waktu."""
import json
import os
import time

import harvest

OUT = os.path.join(harvest.DATA, "my_subs_estimates.json")
MY = os.path.join(harvest.DATA, "my_subreddits.jsonl")


def agg_once(kind, sub):
    path = f"/api/{kind}/search/aggregate"
    params = {"subreddit": sub, "aggregate": "created_utc",
              "frequency": "year", "after": 1117584000,
              "before": int(time.time())}
    try:
        resp = harvest.fetch(path, params, timeout=harvest.AGG_TIMEOUT)
        total = 0
        for b in resp.get("data") or []:
            if isinstance(b, dict):
                try:
                    total += int(b.get("count") or 0)
                except (TypeError, ValueError):
                    pass
        return total
    except Exception as e:
        harvest.log(f"  agg {kind} r/{sub}: {type(e).__name__} -> unknown")
        return None


def main():
    recs = [json.loads(l) for l in open(MY, encoding="utf-8")]
    top5 = recs[:5]
    out = {}
    for r in top5:
        name = r.get("display_name")
        p = agg_once("posts", name)
        time.sleep(1)
        c = agg_once("comments", name)
        out[name] = {"subscribers": r.get("subscribers"),
                     "posts_total_est": p, "comments_total_est": c}
        harvest.log(f"EST r/{name}: posts={p} comments={c}")
        time.sleep(1)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    harvest.log(f"Estimasi langganan tersimpan -> {OUT}")


if __name__ == "__main__":
    main()

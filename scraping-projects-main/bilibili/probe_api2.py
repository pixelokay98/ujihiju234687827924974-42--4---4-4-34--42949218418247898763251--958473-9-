#!/usr/bin/env python3
"""Probe lanjutan (self-contained): varian card/stat, jalur pgc, dan
satu verifikasi ulang search media_bangumi setelah jeda."""
import json
import time
from pathlib import Path

import requests

from wbi import HEADERS, WbiSigner

BASE = "https://api.bilibili.com"
SAMPLES = Path(__file__).parent / "data" / "samples"

BVID = "BV1saktzVEHi"          # dari popular run pertama
AID = 117730002869894
MID = 1567141152

session = requests.Session()
session.headers.update(HEADERS)
signer = WbiSigner(session=session)


def save(name, data, http):
    wrapped = {"_http": http, **data} if isinstance(data, dict) else data
    (SAMPLES / name).write_text(
        json.dumps(wrapped, ensure_ascii=False, indent=1), encoding="utf-8")


def call(name, url, params=None, signed=False, save_as=None):
    time.sleep(2)
    if signed:
        params = signer.sign(params or {})
    r = session.get(url, params=params, timeout=25)
    try:
        data = r.json()
    except ValueError:
        print(f"[{name}] HTTP {r.status_code} non-JSON {r.text[:80]!r}")
        return None
    print(f"[{name}] HTTP {r.status_code} code={data.get('code')} "
          f"msg={data.get('message')!r}")
    if save_as:
        save(save_as, data, r.status_code)
    return data


# card: varian mid, lalu varian bvid bertanda tangan
c = call("card_mid", f"{BASE}/x/web-interface/card", {"mid": MID},
         save_as="card_mid.json")
if c and c.get("data"):
    print("  card nama:", c["data"].get("name"),
          "| follower:", (c["data"].get("follower") or None))
call("card_bvid_wbi", f"{BASE}/x/web-interface/card", {"bvid": BVID},
     signed=True, save_as="card_bvid_wbi.json")

# stat: varian aid
call("archive_stat_aid", f"{BASE}/x/web-interface/archive/stat",
     {"aid": AID}, save_as="archive_stat_aid.json")

# pgc: rank list -> season_id -> detail season
rk = call("pgc_rank_list", f"{BASE}/pgc/web/rank/list",
          {"season_type": 1, "day": 3}, save_as="pgc_rank_list.json")
season_id = None
if rk and rk.get("data") and rk["data"].get("list"):
    season_id = rk["data"]["list"][0].get("season_id")
    print("  pgc rank pertama:", rk["data"]["list"][0].get("title"),
          "| season_id:", season_id)
if season_id:
    s = call("pgc_season", f"{BASE}/pgc/view/web/season",
             {"season_id": season_id}, save_as="pgc_season.json")
    if s and s.get("result"):
        eps = s["result"].get("episodes") or []
        print("  season:", s["result"].get("title"),
              "| episodes:", len(eps),
              "| rating:", (s["result"].get("rating") or {}).get("score"))

# verifikasi ulang search media_bangumi (satu kali, setelah jeda panjang)
time.sleep(5)
call("search_type_bangumi_retry", f"{BASE}/x/web-interface/search/type",
     {"search_type": "media_bangumi", "keyword": "naruto", "page": 1},
     signed=True, save_as="search_type_bangumi_retry.json")

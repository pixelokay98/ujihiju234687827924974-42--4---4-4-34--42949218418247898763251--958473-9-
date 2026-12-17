#!/usr/bin/env python3
"""Probe audit permukaan API publik Bilibili (anon, tanpa cookie).

Menjalankan panggilan nyata ke keluarga endpoint utama, menyimpan
sample mentah ke data/samples/, dan mencetak ringkasan status.
Jeda 1 detik antar-request.
"""
import json
import re
import time
from pathlib import Path

import requests

from wbi import HEADERS, WbiSigner

BASE = "https://api.bilibili.com"
SAMPLES = Path(__file__).parent / "data" / "samples"
SAMPLES.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update(HEADERS)

results = {}


def save(name: str, payload) -> None:
    path = SAMPLES / name
    if isinstance(payload, (bytes, str)):
        mode = "wb" if isinstance(payload, bytes) else "w"
        with open(path, mode, encoding=None if mode == "wb" else "utf-8") as f:
            f.write(payload)
    else:
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8"
        )


def call(name, url, params=None, signed=False, signer=None, save_as=None,
         raw=False):
    time.sleep(1)
    if signed:
        params = signer.sign(params or {})
    try:
        r = session.get(url, params=params, timeout=25)
    except Exception as e:  # noqa: BLE001
        results[name] = f"ERR {type(e).__name__}: {str(e)[:100]}"
        print(f"[{name}] {results[name]}")
        return None
    if raw:
        results[name] = f"HTTP {r.status_code} bytes={len(r.content)}"
        print(f"[{name}] {results[name]}")
        if save_as:
            save(save_as, r.content)
        return r
    try:
        data = r.json()
    except ValueError:
        results[name] = f"HTTP {r.status_code} non-JSON {r.text[:80]!r}"
        print(f"[{name}] {results[name]}")
        return None
    results[name] = f"HTTP {r.status_code} code={data.get('code')} msg={data.get('message')!r}"
    print(f"[{name}] {results[name]}")
    if save_as:
        wrapped = {"_request": f"GET {url} params={params}", "_http": r.status_code,
                   **data} if isinstance(data, dict) else data
        save(save_as, wrapped)
    return data


def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s or "")


def main():
    signer = WbiSigner(session=session)
    print("mixin_key:", signer.mixin_key)
    save("nav.json", signer.nav_payload)

    # --- search bertanda tangan WBI (bukti a) ---
    s = call("search_all_v2_wbi", f"{BASE}/x/web-interface/search/all/v2",
             {"keyword": "naruto", "page": 1}, signed=True, signer=signer,
             save_as="search_all_v2_naruto.json")
    if s and s.get("data"):
        d = s["data"]
        print("  numResults:", d.get("numResults"), "numPages:", d.get("numPages"))
        for block in d.get("result") or []:
            if block.get("result_type") == "video" and block.get("data"):
                v = block["data"][0]
                print("  video pertama:", strip_tags(v.get("title")),
                      "| bvid:", v.get("bvid"), "| author:", v.get("author"))
                break

    # search type=video bertanda tangan
    st = call("search_type_video_wbi", f"{BASE}/x/web-interface/search/type",
              {"search_type": "video", "keyword": "naruto", "page": 1},
              signed=True, signer=signer, save_as="search_type_video_naruto.json")
    if st and st.get("data"):
        print("  type-video numResults:", st["data"].get("numResults"))

    # skala: beberapa kata kunci lain (hanya numResults)
    for kw in ["minecraft", "周杰伦", "news"]:
        time.sleep(1)
        r = session.get(f"{BASE}/x/web-interface/search/all/v2",
                        params=signer.sign({"keyword": kw, "page": 1}),
                        timeout=25)
        try:
            dj = r.json()
            print(f"  skala '{kw}': code={dj.get('code')} "
                  f"numResults={(dj.get('data') or {}).get('numResults')}")
        except ValueError:
            print(f"  skala '{kw}': HTTP {r.status_code} non-JSON")

    # --- popular & ranking (tanpa WBI) ---
    pop = call("popular", f"{BASE}/x/web-interface/popular",
               {"ps": 3, "pn": 1}, save_as="popular.json")
    rank = call("ranking_v2", f"{BASE}/x/web-interface/ranking/v2",
                {"rid": 0, "type": "all"}, save_as="ranking_v2.json")
    if rank and rank.get("data"):
        lst = rank["data"].get("list") or []
        print("  ranking items:", len(lst))

    first = None
    if pop and pop.get("data") and pop["data"].get("list"):
        first = pop["data"]["list"][0]
    if not first:
        print("!! popular kosong, berhenti")
        return
    bvid = first.get("bvid")
    aid = first.get("aid")
    mid = (first.get("owner") or {}).get("mid")
    print(f"target dinamis: bvid={bvid} aid={aid} mid={mid} "
          f"title={first.get('title')!r}")

    # --- view dengan WBI + header lengkap (bukti b) ---
    view = call("view_wbi", f"{BASE}/x/web-interface/view", {"bvid": bvid},
                signed=True, signer=signer, save_as="view_attempt.json")
    cid = None
    if view and view.get("data"):
        cid = view["data"].get("cid")
        print("  view OK, cid:", cid, "| title:", view["data"].get("title"))

    # card & stat
    call("card", f"{BASE}/x/web-interface/card", {"bvid": bvid},
         save_as="card.json")
    call("archive_stat", f"{BASE}/x/web-interface/archive/stat",
         {"bvid": bvid}, save_as="archive_stat.json")
    call("archive_related", f"{BASE}/x/web-interface/archive/related",
         {"bvid": bvid}, save_as="archive_related.json")

    # pagelist -> cid (jalur alternatif bila view terblokir)
    pl = call("player_pagelist", f"{BASE}/x/player/pagelist", {"bvid": bvid},
              save_as="player_pagelist.json")
    if not cid and pl and pl.get("data"):
        cid = pl["data"][0].get("cid")
        print("  cid dari pagelist:", cid)

    # komentar video
    if aid:
        call("reply_main", f"{BASE}/x/v2/reply/main",
             {"type": 1, "oid": aid, "mode": 3, "ps": 3}, save_as="reply_main.json")
        call("reply_v2", f"{BASE}/x/v2/reply",
             {"type": 1, "oid": aid, "pn": 1, "ps": 3}, save_as="reply_v2.json")

    # danmaku
    if cid:
        call("danmaku_xml", f"https://comment.bilibili.com/{cid}.xml",
             raw=True, save_as="danmaku_sample.xml")
        call("dm_list_so", f"{BASE}/x/v1/dm/list.so", {"oid": cid},
             raw=True, save_as="dm_list_sample.bin")

    # --- space (UP) bertanda tangan WBI ---
    if mid:
        call("space_arc_search_wbi", f"{BASE}/x/space/wbi/arc/search",
             {"mid": mid, "ps": 3, "pn": 1, "keyword": ""},
             signed=True, signer=signer, save_as="space_arc_search.json")
        call("space_acc_info_wbi", f"{BASE}/x/space/wbi/acc/info",
             {"mid": mid}, signed=True, signer=signer,
             save_as="space_acc_info.json")

    # --- pgc / bangumi: cari season_id lewat search media_bangumi ---
    sb = call("search_type_bangumi_wbi", f"{BASE}/x/web-interface/search/type",
              {"search_type": "media_bangumi", "keyword": "naruto", "page": 1},
              signed=True, signer=signer, save_as="search_type_bangumi.json")
    season_id = None
    if sb and sb.get("data") and sb["data"].get("result"):
        season_id = sb["data"]["result"][0].get("season_id")
        print("  season_id:", season_id,
              "| judul:", strip_tags(sb["data"]["result"][0].get("title")))
    if season_id:
        call("pgc_season", f"{BASE}/pgc/view/web/season",
             {"season_id": season_id}, save_as="pgc_season.json")

    print("\n=== RINGKASAN ===")
    for k, v in results.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

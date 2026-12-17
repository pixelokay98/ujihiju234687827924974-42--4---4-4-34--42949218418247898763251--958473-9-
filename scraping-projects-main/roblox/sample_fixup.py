#!/usr/bin/env python3
"""Fixup pass: retry transport-failed calls via curl, add chained samples."""
import json, os, subprocess, time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE_DIR, "data", "raw")
SMP = os.path.join(BASE_DIR, "data", "samples")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
index = json.load(open(os.path.join(BASE_DIR, "data", "sample_index.json")))

def trim(obj):
    if isinstance(obj, dict):
        return {k: trim(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [trim(v) for v in obj[:3]]
    if isinstance(obj, str) and len(obj) > 300:
        return obj[:300] + "…"
    return obj

def curl_call(name, method, url, body=None, range_header=None):
    args = ["curl", "-s", "-m", "30", "-A", UA, "-X", method,
            "-w", "\n__STATUS__%{http_code}"]
    if body is not None:
        args += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    if range_header:
        args += ["-H", f"Range: {range_header}"]
    args.append(url)
    p = subprocess.run(args, capture_output=True)
    out = p.stdout
    status = None
    payload_raw = out
    if b"\n__STATUS__" in out:
        payload_raw, tail = out.rsplit(b"\n__STATUS__", 1)
        try:
            status = int(tail.strip())
        except Exception:
            status = None
    try:
        payload = json.loads(payload_raw.decode("utf-8", "replace"))
    except Exception:
        payload = {"_httpStatus": status,
                   "_bodyPreview": payload_raw[:300].decode("utf-8", "replace"),
                   "_curlExit": p.returncode}
    with open(os.path.join(RAW, name + ".json"), "w") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    with open(os.path.join(SMP, name + ".json"), "w") as f:
        json.dump(trim(payload), f, indent=1, ensure_ascii=False)
    index[name] = {"status": status, "method": method, "url": url}
    print(f"{name}: {status} (curl exit {p.returncode})")
    time.sleep(0.55)
    return status, payload

curl_call("users_by_ids", "POST", "https://users.roblox.com/v1/users",
          {"userIds": [1, 156], "excludeBannedUsers": True})
curl_call("users_by_usernames", "POST", "https://users.roblox.com/v1/usernames/users",
          {"usernames": ["builderman"], "excludeBannedUsers": False})
curl_call("presence_users", "POST", "https://presence.roblox.com/v1/presence/users",
          {"userIds": [1, 156]})
curl_call("catalog_item_details", "POST", "https://catalog.roblox.com/v1/catalog/items/details",
          {"items": [{"itemType": "Asset", "id": 301811432}]})
curl_call("catalog_search_v2", "GET",
          "https://catalog.roblox.com/v2/search/items/details?keyword=dominus&limit=10")
curl_call("badges_by_id", "GET", "https://badges.roblox.com/v1/badges/823979884544596")
curl_call("games_place_details", "GET",
          "https://games.roblox.com/v1/games/multiget-place-details?placeIds=14403")
curl_call("friends_list_builderman", "GET", "https://friends.roblox.com/v1/users/156/friends")
curl_call("accountinformation_roblox_badges_builderman", "GET",
          "https://accountinformation.roblox.com/v1/users/156/roblox-badges")
curl_call("chat_conversations_probe", "POST", "https://chat.roblox.com/v2/get-user-conversations",
          {"pageSize": 10})
curl_call("marketplace_product_info", "GET",
          "https://marketplace.roblox.com/v1/productinfo?assetId=301811432")
curl_call("assetdelivery_asset_note", "GET", "https://assetdelivery.roblox.com/v1/asset?id=1818",
          None, "bytes=0-0")

json.dump(index, open(os.path.join(BASE_DIR, "data", "sample_index.json"), "w"), indent=1)
ok = sum(1 for v in index.values() if v["status"] == 200)
print(f"\nINDEX NOW: {len(index)} calls, {ok} x HTTP 200")

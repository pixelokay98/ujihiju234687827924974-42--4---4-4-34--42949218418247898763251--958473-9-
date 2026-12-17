#!/usr/bin/env python3
"""Roblox API sampling: one real sample per public GET endpoint family,
chained from seeds (user 1, user 156, group 1). No credentials used.
Raw JSON -> data/raw/<name>.json ; trimmed -> data/samples/<name>.json ;
index -> data/sample_index.json
"""
import json, os, subprocess, time, urllib.request, urllib.error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE_DIR, "data", "raw")
SMP = os.path.join(BASE_DIR, "data", "samples")
os.makedirs(RAW, exist_ok=True)
os.makedirs(SMP, exist_ok=True)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
SLEEP = 0.55
results = {}

def fetch(method, url, body=None, extra_headers=None):
    data = None
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "") if e.headers else "", e.read()
    except Exception:
        # curl fallback (some hosts drop urllib connections)
        args = ["curl", "-s", "-m", "30", "-A", UA, "-X", method, "-w", "\n%{http_code} %{content_type}"]
        if body is not None:
            args += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
        args.append(url)
        p = subprocess.run(args, capture_output=True)
        out = p.stdout
        try:
            tail = out.rsplit(b"\n", 1)[-1].decode()
            code, ctype = tail.split(" ", 1)
            return int(code), ctype, out.rsplit(b"\n", 1)[0]
        except Exception:
            return None, "", out

def trim(obj, depth=0):
    if isinstance(obj, dict):
        return {k: trim(v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, list):
        return [trim(v, depth + 1) for v in obj[:3]]
    if isinstance(obj, str) and len(obj) > 300:
        return obj[:300] + "…"
    return obj

def call(name, method, url, body=None, extra_headers=None):
    status, ctype, raw = fetch(method, url, body, extra_headers)
    try:
        parsed = json.loads(raw.decode("utf-8", "replace"))
        payload = parsed
    except Exception:
        payload = {"_httpStatus": status, "_contentType": ctype,
                   "_bodyPreview": raw[:400].decode("utf-8", "replace")}
    with open(os.path.join(RAW, name + ".json"), "w") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    with open(os.path.join(SMP, name + ".json"), "w") as f:
        json.dump(trim(payload), f, indent=1, ensure_ascii=False)
    results[name] = {"status": status, "method": method, "url": url}
    print(f"{name}: {status}")
    time.sleep(SLEEP)
    return status, payload

U1, U156, G1 = 1, 156, 1

# ---------- users ----------
call("users_by_id", "GET", f"https://users.roblox.com/v1/users/{U1}")
call("users_by_ids", "POST", "https://users.roblox.com/v1/users",
     {"userIds": [U1, U156], "excludeBannedUsers": True})
call("users_by_usernames", "POST", "https://users.roblox.com/v1/usernames/users",
     {"usernames": ["builderman"], "excludeBannedUsers": False})
call("users_search", "GET", "https://users.roblox.com/v1/users/search?keyword=builderman&limit=10")
call("users_username_history", "GET", f"https://users.roblox.com/v1/users/{U156}/username-history?limit=10")

# ---------- friends ----------
call("friends_list", "GET", f"https://friends.roblox.com/v1/users/{U1}/friends")
call("friends_followers", "GET", f"https://friends.roblox.com/v1/users/{U1}/followers?limit=10")
call("friends_followings", "GET", f"https://friends.roblox.com/v1/users/{U1}/followings?limit=10")
call("friends_followers_count", "GET", f"https://friends.roblox.com/v1/users/{U1}/followers/count")
call("friends_followings_count", "GET", f"https://friends.roblox.com/v1/users/{U1}/followings/count")
call("friends_count", "GET", f"https://friends.roblox.com/v1/users/{U1}/friends/count")
call("friends_metadata", "GET", "https://friends.roblox.com/v1/metadata")

# ---------- presence ----------
call("presence_users", "POST", "https://presence.roblox.com/v1/presence/users",
     {"userIds": [U1, U156]})

# ---------- avatar ----------
_, wearing = call("avatar_currently_wearing", "GET",
                  f"https://avatar.roblox.com/v1/users/{U1}/currently-wearing")
call("avatar_user", "GET", f"https://avatar.roblox.com/v1/users/{U1}/avatar")
call("avatar_rules", "GET", "https://avatar.roblox.com/v1/avatar-rules")
asset_id = None
if isinstance(wearing, dict):
    ids = wearing.get("assetIds") or []
    if ids:
        asset_id = ids[0]
print("chained asset_id:", asset_id)

# ---------- thumbnails (user/group first) ----------
call("thumbnails_user_avatar", "GET",
     f"https://thumbnails.roblox.com/v1/users/avatar?userIds={U1}&size=420x420&format=Png&isCircular=false")
call("thumbnails_user_headshot", "GET",
     f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={U1}&size=150x150&format=Png&isCircular=false")
call("thumbnails_user_bust", "GET",
     f"https://thumbnails.roblox.com/v1/users/avatar-bust?userIds={U1}&size=150x150&format=Png&isCircular=false")
call("thumbnails_group_icon", "GET",
     f"https://thumbnails.roblox.com/v1/groups/icons?groupIds={G1}&size=150x150&format=Png&isCircular=false")
if asset_id:
    call("thumbnails_asset", "GET",
         f"https://thumbnails.roblox.com/v1/assets?assetIds={asset_id}&size=420x420&format=Png")

# ---------- groups ----------
call("groups_by_id", "GET", f"https://groups.roblox.com/v1/groups/{G1}")
call("groups_roles", "GET", f"https://groups.roblox.com/v1/groups/{G1}/roles")
call("groups_members", "GET", f"https://groups.roblox.com/v1/groups/{G1}/users?limit=10&sortOrder=Asc")
call("groups_user_roles", "GET", f"https://groups.roblox.com/v1/users/{U1}/groups/roles")
call("groups_search", "GET", "https://groups.roblox.com/v1/groups/search?keyword=roblox&limit=10&sortOrder=Asc")
call("groups_metadata", "GET", "https://groups.roblox.com/v1/groups/metadata")

# ---------- games (chain universe from user 1's games) ----------
_, ugames = call("games_user_games", "GET",
                 f"https://games.roblox.com/v2/users/{U1}/games?limit=10&sortOrder=Desc")
universe_id, root_place_id = None, None
if isinstance(ugames, dict):
    data = ugames.get("data") or []
    if data:
        universe_id = data[0].get("id")
        root_place_id = data[0].get("rootPlaceId")
if not universe_id:
    _, pd = call("games_place_details_seed", "GET",
                 "https://games.roblox.com/v1/games/multiget-place-details?placeIds=192800")
    if isinstance(pd, list) and pd:
        universe_id = pd[0].get("universeId")
        root_place_id = pd[0].get("placeId")
print("chained universe_id:", universe_id, "root_place_id:", root_place_id)

if universe_id:
    call("games_by_universe", "GET", f"https://games.roblox.com/v1/games?universeIds={universe_id}")
    call("games_favorites_count", "GET", f"https://games.roblox.com/v1/games/{universe_id}/favorites/count")
    call("games_media", "GET", f"https://games.roblox.com/v1/games/{universe_id}/media")
    call("games_product_info", "GET", f"https://games.roblox.com/v1/games/games-product-info?universeIds={universe_id}")
    call("games_playability", "GET", f"https://games.roblox.com/v1/games/multiget-playability-status?universeIds={universe_id}")
    call("games_votes_legacy", "GET", f"https://games.roblox.com/v1/games/votes?universeIds={universe_id}")
    call("games_recommendations", "GET", f"https://games.roblox.com/v1/games/recommendations/game/{universe_id}")
    call("thumbnails_game_icon", "GET",
         f"https://thumbnails.roblox.com/v1/games/icons?universeIds={universe_id}&size=512x512&format=Png")
    call("badges_universe", "GET", f"https://badges.roblox.com/v1/universes/{universe_id}/badges?limit=10")
    call("develop_universe", "GET", f"https://develop.roblox.com/v1/universes/{universe_id}")
    call("develop_universe_places", "GET", f"https://develop.roblox.com/v1/universes/{universe_id}/places?limit=10")
if root_place_id:
    call("games_place_details", "GET",
         f"https://games.roblox.com/v1/games/multiget-place-details?placeIds={root_place_id}")

# ---------- badges ----------
call("badges_user_roblox", "GET", f"https://badges.roblox.com/v1/users/{U1}/badges?limit=10&sortOrder=Asc")
_, ub = call("badges_user_builderman", "GET", f"https://badges.roblox.com/v1/users/{U156}/badges?limit=10&sortOrder=Asc")
call("badges_metadata", "GET", "https://badges.roblox.com/v1/badges/metadata")
badge_id = None
if isinstance(ub, dict):
    d = ub.get("data") or []
    if d:
        badge_id = d[0].get("id")
if badge_id:
    call("badges_by_id", "GET", f"https://badges.roblox.com/v1/badges/{badge_id}")

# ---------- accountinformation ----------
call("accountinformation_roblox_badges", "GET",
     f"https://accountinformation.roblox.com/v1/users/{U1}/roblox-badges")
call("accountinformation_promotion_channels", "GET",
     f"https://accountinformation.roblox.com/v1/users/{U1}/promotion-channels")

# ---------- catalog / economy / marketplace (chained asset) ----------
call("catalog_categories", "GET", "https://catalog.roblox.com/v1/categories")
call("catalog_search_v2", "GET", "https://catalog.roblox.com/v2/search/items/details?keyword=dominus&limit=5")
if asset_id:
    call("catalog_item_details", "POST", "https://catalog.roblox.com/v1/catalog/items/details",
         {"items": [{"itemType": "Asset", "id": asset_id}]})
    call("catalog_asset_favorites_count", "GET",
         f"https://catalog.roblox.com/v1/favorites/assets/{asset_id}/count")
    call("economy_asset_details", "GET", f"https://economy.roblox.com/v2/assets/{asset_id}/details")
    call("marketplace_product_info", "GET",
         f"https://marketplace.roblox.com/v1/productinfo?assetId={asset_id}")
    call("inventory_is_owned", "GET",
         f"https://inventory.roblox.com/v1/users/{U1}/items/Asset/{asset_id}/is-owned")

# ---------- inventory ----------
call("inventory_can_view", "GET", f"https://inventory.roblox.com/v1/users/{U1}/can-view-inventory")
call("inventory_collectibles", "GET", f"https://inventory.roblox.com/v1/users/{U1}/assets/collectibles?limit=10")
call("inventory_v2_hats", "GET", f"https://inventory.roblox.com/v2/users/{U1}/inventory?assetTypes=Hat&itemsPerPage=10")

# ---------- economy auth walls ----------
call("economy_group_currency", "GET", f"https://economy.roblox.com/v1/groups/{G1}/currency")
call("economy_user_currency", "GET", "https://economy.roblox.com/v1/user/currency")

# ---------- develop extra ----------
call("develop_group_universes", "GET", f"https://develop.roblox.com/v1/groups/{G1}/universes?limit=10")

# ---------- misc services ----------
call("premiumfeatures_validate_membership", "GET",
     f"https://premiumfeatures.roblox.com/v1/users/{U1}/validate-membership")
call("trades_metadata", "GET", "https://trades.roblox.com/v1/trades/metadata")
call("trades_can_trade_with", "GET", f"https://trades.roblox.com/v1/users/{U156}/can-trade-with")
call("clientsettings_client_version", "GET", "https://clientsettings.roblox.com/v2/client-version/WindowsPlayer")
call("clientsettings_installer_cdns", "GET", "https://clientsettings.roblox.com/v1/installer-cdns")
call("locale_supported_locales", "GET", "https://locale.roblox.com/v1/locales/supported-locales")
call("followings_user_universes", "GET", f"https://followings.roblox.com/v2/users/{U1}/universes")
call("notifications_unread_count", "GET", "https://notifications.roblox.com/v2/stream-notifications/unread-count")
call("chat_conversations_probe", "POST", "https://chat.roblox.com/v2/get-user-conversations",
     {"pageSize": 10})
call("search_catalog_json_legacy", "GET", "https://search.roblox.com/catalog/json?Keyword=dominus&PageNumber=1")
call("assetdelivery_asset_note", "GET", "https://assetdelivery.roblox.com/v1/asset?id=1818",
     None, {"Range": "bytes=0-0"})

with open(os.path.join(BASE_DIR, "data", "sample_index.json"), "w") as f:
    json.dump(results, f, indent=1)
ok = sum(1 for v in results.values() if v["status"] == 200)
print(f"\nDONE: {len(results)} calls, {ok} x HTTP 200")
for n, v in results.items():
    if v["status"] != 200:
        print("  non-200:", n, v["status"])

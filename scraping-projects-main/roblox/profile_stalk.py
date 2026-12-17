#!/usr/bin/env python3
"""Roblox public-profile dossier ("stalking") tool.

Assembles everything the PUBLIC Roblox web API reveals about a user into
one dossier JSON. Public routes only — no credentials, no session cookie.
Routes the audit verified as session-walled (friends/followers lists,
per-user badge list) are recorded as walled fields, never retried around.

Usage:
    python3 profile_stalk.py <username|userId>

Output:
    data/profiles/<username>.json   full dossier
    stdout                          readable summary

Politeness: <= 2 requests/second across all calls (0.55 s spacing),
small page limits, urllib first with curl fallback (as in sample.py).
"""
import datetime, json, os, re, subprocess, sys, time
import urllib.request, urllib.error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "data", "profiles")
os.makedirs(OUT_DIR, exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
SLEEP = 0.55
_last = [0.0]


def _throttle():
    dt = time.time() - _last[0]
    if dt < SLEEP:
        time.sleep(SLEEP - dt)
    _last[0] = time.time()


def fetch(method, url, body=None):
    """Returns (status:int, parsed_json_or_text)."""
    _throttle()
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if data:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8", "replace")
            try:
                return r.status, json.loads(raw)
            except ValueError:
                return r.status, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, raw
    except Exception:
        pass  # transport failure -> curl fallback
    args = ["curl", "-s", "-m", "30", "-A", UA, "-X", method,
            "-w", "\n%{http_code}"]
    if data:
        args += ["-H", "Content-Type: application/json", "-d",
                 data.decode()]
    args.append(url)
    p = subprocess.run(args, capture_output=True, text=True)
    out = p.stdout
    if "\n" not in out:
        return 0, {"transportError": f"curl exit {p.returncode}"}
    raw, _, code = out.rpartition("\n")
    try:
        return int(code), json.loads(raw)
    except ValueError:
        return int(code or 0), raw


def get(url):
    return fetch("GET", url)


def post(url, body):
    return fetch("POST", url, body)


PRESENCE_TYPES = {0: "Offline", 1: "Online", 2: "InGame",
                  3: "InStudio", 4: "Invisible"}


def resolve_user_id(arg):
    """arg: numeric id or username. Returns (user_id, canonical_name)."""
    if arg.isdigit():
        return int(arg), None
    status, body = post("https://users.roblox.com/v1/usernames/users",
                        {"usernames": [arg], "excludeBannedUsers": False})
    if status == 200 and body.get("data"):
        d = body["data"][0]
        return d["id"], d.get("name")
    raise SystemExit(f"Tidak bisa me-resolve username '{arg}': "
                     f"HTTP {status} {body}")


def paged(url, max_pages):
    """Follow nextPageCursor up to max_pages.
    Returns (status, items, truncated) — truncated=True when a further
    cursor remained after max_pages."""
    items, status, sep = [], None, "&" if "?" in url else "?"
    cursor = None
    for _ in range(max_pages):
        u = url + (f"{sep}cursor={cursor}" if cursor else "")
        status, body = get(u)
        if status != 200 or not isinstance(body, dict):
            return status, items, False
        items.extend(body.get("data") or [])
        cursor = body.get("nextPageCursor")
        if not cursor:
            return status, items, False
    return status, items, bool(cursor)


def build_dossier(arg):
    user_id, _ = resolve_user_id(arg)
    d = {"userId": user_id, "generatedAt": datetime.datetime.now(
        datetime.timezone.utc).isoformat(), "sources": {}}

    def record(key, url, status, data):
        d["sources"][key] = url
        return {"status": status, "data": data}

    # --- profile -------------------------------------------------------
    url = f"https://users.roblox.com/v1/users/{user_id}"
    status, body = get(url)
    if status != 200 or not isinstance(body, dict):
        raise SystemExit(f"Profil user {user_id} gagal diambil: "
                         f"HTTP {status} {body}")
    prof = {k: body.get(k) for k in
            ("name", "displayName", "description", "created", "isBanned",
             "hasVerifiedBadge", "externalAppDisplayName", "id")}
    d["profile"] = record("profile", url, status, prof)
    created = body.get("created")
    if created:
        try:
            dt = datetime.datetime.fromisoformat(
                created.replace("Z", "+00:00"))
            age = (datetime.datetime.now(datetime.timezone.utc) - dt).days
            d["accountAgeDays"] = age
        except ValueError:
            d["accountAgeDays"] = None

    # --- username history (bonus, publik terverifikasi) -----------------
    url = (f"https://users.roblox.com/v1/users/{user_id}"
           f"/username-history?limit=100")
    status, body = get(url)
    names = [x.get("name") for x in (body.get("data") or [])
             ] if status == 200 and isinstance(body, dict) else []
    d["usernameHistory"] = record("usernameHistory", url, status, names)

    # --- friends counts (publik) + lists (berdinding, dari audit) -------
    counts = {}
    for label, kind in (("friends", "friends"), ("followers", "followers"),
                        ("following", "followings")):
        url = f"https://friends.roblox.com/v1/users/{user_id}/{kind}/count"
        status, body = get(url)
        counts[label] = (body or {}).get("count") if status == 200 else None
        d["sources"][f"{label}Count"] = url
    d["socialCounts"] = {"status": 200, "data": counts}
    d["socialLists"] = {
        "status": "walled",
        "note": ("Daftar friends/followers/following butuh sesi; "
                 "terverifikasi saat audit 2026-12-04, tidak dicoba ulang."),
        "data": {
            "friendsList": {"http": 403,
                            "url": f"https://friends.roblox.com/v1/users/"
                                   f"{user_id}/friends"},
            "followersList": {"http": 401,
                              "url": f"https://friends.roblox.com/v1/users/"
                                     f"{user_id}/followers"},
            "followingsList": {"http": 401,
                               "url": f"https://friends.roblox.com/v1/users/"
                                      f"{user_id}/followings"},
        },
    }

    # --- presence (POST publik) ------------------------------------------
    url = "https://presence.roblox.com/v1/presence/users"
    status, body = post(url, {"userIds": [user_id]})
    pres = None
    if status == 200 and isinstance(body, dict):
        lst = body.get("userPresences") or []
        if lst:
            p = lst[0]
            pres = {"userPresenceType": p.get("userPresenceType"),
                    "userPresenceTypeLabel": PRESENCE_TYPES.get(
                        p.get("userPresenceType")),
                    "lastLocation": p.get("lastLocation"),
                    "placeId": p.get("placeId"),
                    "rootPlaceId": p.get("rootPlaceId"),
                    "gameId": p.get("gameId"),
                    "universeId": p.get("universeId"),
                    "lastOnline": p.get("lastOnline")}
    d["presence"] = record("presence", url, status, pres)

    # --- avatar -----------------------------------------------------------
    url = f"https://avatar.roblox.com/v1/users/{user_id}/avatar"
    status, body = get(url)
    avatar = None
    worn_ids = []
    if status == 200 and isinstance(body, dict):
        avatar = {"playerAvatarType": body.get("playerAvatarType"),
                  "scales": body.get("scales"),
                  "bodyColors": body.get("bodyColors"),
                  "assets": body.get("assets") or [],
                  "emotes": body.get("emotes") or []}
        worn_ids = [a.get("id") for a in avatar["assets"] if a.get("id")]
    d["avatar"] = record("avatar", url, status, avatar)

    url = f"https://avatar.roblox.com/v1/users/{user_id}/currently-wearing"
    status, body = get(url)
    cw_ids = []
    if status == 200 and isinstance(body, dict):
        cw_ids = body.get("assetIds") or []
    for aid in cw_ids:
        if aid not in worn_ids:
            worn_ids.append(aid)
    d["currentlyWearing"] = record("currentlyWearing", url, status, cw_ids)

    # resolve worn asset details via economy v2 (publik, legacy tapi hidup)
    resolved = []
    for aid in worn_ids[:30]:
        url = f"https://economy.roblox.com/v2/assets/{aid}/details"
        status, body = get(url)
        if status == 200 and isinstance(body, dict):
            resolved.append({
                "assetId": aid,
                "name": body.get("Name"),
                "assetTypeId": body.get("AssetTypeId"),
                "creator": (body.get("Creator") or {}).get("Name"),
                "priceInRobux": body.get("PriceInRobux"),
                "isLimited": body.get("IsLimited"),
                "isLimitedUnique": body.get("IsLimitedUnique"),
                "collectibleItemId": body.get("CollectibleItemId"),
            })
        else:
            resolved.append({"assetId": aid, "resolveStatus": status})
    d["wornAssetDetails"] = {
        "status": 200,
        "source": "https://economy.roblox.com/v2/assets/{assetId}/details",
        "data": resolved}

    # --- thumbnails (URL saja) --------------------------------------------
    thumbs = {}
    for label, path in (
            ("headshot", "users/avatar-headshot"),
            ("bust", "users/avatar-bust"),
            ("fullBody", "users/avatar")):
        size = "420x420" if label == "fullBody" else "150x150"
        url = (f"https://thumbnails.roblox.com/v1/{path}"
               f"?userIds={user_id}&size={size}&format=Png&isCircular=false")
        status, body = get(url)
        img = None
        if status == 200 and isinstance(body, dict):
            data = body.get("data") or []
            if data:
                img = data[0].get("imageUrl")
        thumbs[label] = img
        d["sources"][f"thumbnail_{label}"] = url
    d["thumbnails"] = {"status": 200, "data": thumbs}

    # --- groups + roles ------------------------------------------------------
    url = f"https://groups.roblox.com/v2/users/{user_id}/groups/roles"
    status, body = get(url)
    groups = []
    if status == 200 and isinstance(body, dict):
        for entry in body.get("data") or []:
            g = entry.get("group") or {}
            r = entry.get("role") or {}
            owner = (g.get("owner") or {}).get("userId") == user_id
            groups.append({"groupId": g.get("id"), "groupName": g.get("name"),
                           "memberCount": g.get("memberCount"),
                           "roleName": r.get("name"), "roleRank": r.get("rank"),
                           "isOwner": owner})
    d["groups"] = record("groups", url, status, groups)

    # --- inventory ---------------------------------------------------------
    url = f"https://inventory.roblox.com/v1/users/{user_id}/can-view-inventory"
    status, body = get(url)
    can_view = (body or {}).get("canView") if status == 200 else None
    d["canViewInventory"] = record("canViewInventory", url, status, can_view)

    url = (f"https://inventory.roblox.com/v1/users/{user_id}"
           f"/assets/collectibles?limit=100&sortOrder=Desc")
    status, items, truncated = paged(url, max_pages=20)
    rap_total = 0
    coll = []
    for it in items:
        rap = it.get("recentAveragePrice") or 0
        rap_total += rap
        coll.append({"assetId": it.get("assetId"), "name": it.get("name"),
                     "recentAveragePrice": rap,
                     "originalPrice": it.get("originalPrice"),
                     "assetStock": it.get("assetStock")})
    d["collectibles"] = record(
        "collectibles", url, status,
        {"count": len(coll), "totalRecentAveragePrice": rap_total,
         "truncatedAtPageCap": truncated, "items": coll})

    # --- games: favorites + created ---------------------------------------
    url = (f"https://games.roblox.com/v2/users/{user_id}"
           f"/favorite/games?limit=50&sortOrder=Desc")
    status, items, fav_trunc = paged(url, max_pages=4)
    favs = [{"universeId": g.get("id"), "name": g.get("name"),
             "rootPlaceId": (g.get("rootPlace") or {}).get("id")}
            for g in items]
    d["favoriteGames"] = record("favoriteGames", url, status,
                                {"count": len(favs),
                                 "truncatedAtPageCap": fav_trunc,
                                 "items": favs})

    url = (f"https://games.roblox.com/v2/users/{user_id}"
           f"/games?limit=50&sortOrder=Desc")
    status, items, cg_trunc = paged(url, max_pages=4)
    created_games = []
    for g in items:
        created_games.append({
            "universeId": g.get("id"), "name": g.get("name"),
            "playing": g.get("playing"), "visits": g.get("placeVisits"),
            "created": g.get("created"), "updated": g.get("updated"),
            "genre": g.get("genre")})
    d["createdGames"] = record("createdGames", url, status,
                               {"count": len(created_games),
                                "truncatedAtPageCap": cg_trunc,
                                "items": created_games})

    # --- badges: berdinding (terverifikasi audit, tidak dicoba ulang) -----
    d["badges"] = {
        "status": "walled",
        "note": ("Daftar badge per user menjawab 401 (code 9002) untuk "
                 "user 1 dan 156 saat audit 2026-12-04; route publik badge "
                 "hanya per universe dan per id badge."),
        "data": {"url": f"https://badges.roblox.com/v1/users/{user_id}/badges",
                 "http": 401}}

    return d


def print_summary(d):
    p = (d.get("profile") or {}).get("data") or {}
    print("=" * 64)
    print(f"DOSSIER PUBLIK ROBLOX — {p.get('name')} (id {d['userId']})")
    print("=" * 64)
    print(f"Display name     : {p.get('displayName')}")
    print(f"Dibuat           : {p.get('created')} "
          f"(umur akun {d.get('accountAgeDays')} hari)")
    print(f"Banned           : {p.get('isBanned')}   "
          f"Verified badge: {p.get('hasVerifiedBadge')}")
    desc = (p.get("description") or "").strip()
    print(f"Bio              : {desc[:200] if desc else '(kosong)'}")
    hist = (d.get("usernameHistory") or {}).get("data") or []
    if hist:
        print(f"Riwayat username : {', '.join(hist)}")
    c = (d.get("socialCounts") or {}).get("data") or {}
    print(f"Friends/Followers/Following : {c.get('friends')} / "
          f"{c.get('followers')} / {c.get('following')} "
          f"(daftarnya berdinding sesi)")
    pr = (d.get("presence") or {}).get("data") or {}
    if pr:
        print(f"Presence         : {pr.get('userPresenceTypeLabel')} — "
              f"{pr.get('lastLocation')} (online terakhir "
              f"{pr.get('lastOnline')})")
    else:
        print("Presence         : (tidak ada data)")
    av = (d.get("avatar") or {}).get("data") or {}
    worn = (d.get("wornAssetDetails") or {}).get("data") or []
    print(f"Avatar           : {av.get('playerAvatarType')}, "
          f"{len(worn)} aset dipakai:")
    for w in worn:
        print(f"  - [{w.get('assetId')}] {w.get('name')} "
              f"(oleh {w.get('creator')})")
    th = (d.get("thumbnails") or {}).get("data") or {}
    print(f"Thumbnail        : headshot={th.get('headshot')}")
    print(f"                   full={th.get('fullBody')}")
    gs = (d.get("groups") or {}).get("data") or []
    print(f"Grup ({len(gs)})         :")
    for g in gs[:15]:
        own = " [OWNER]" if g.get("isOwner") else ""
        print(f"  - {g.get('groupName')} — {g.get('roleName')} "
              f"(rank {g.get('roleRank')}){own}")
    if len(gs) > 15:
        print(f"  … dan {len(gs) - 15} grup lain (lihat JSON)")
    print(f"Inventory terbuka: {d.get('canViewInventory', {}).get('data')}")
    col = (d.get("collectibles") or {}).get("data") or {}
    print(f"Collectibles     : {col.get('count')} item, total RAP "
          f"{col.get('totalRecentAveragePrice')} Robux")
    fg = (d.get("favoriteGames") or {}).get("data") or {}
    print(f"Game favorit     : {fg.get('count')}")
    for g in (fg.get("items") or [])[:10]:
        print(f"  - {g.get('name')} (universe {g.get('universeId')})")
    cg = (d.get("createdGames") or {}).get("data") or {}
    print(f"Game buatan      : {cg.get('count')}")
    for g in (cg.get("items") or [])[:10]:
        print(f"  - {g.get('name')} (universe {g.get('universeId')}, "
              f"{g.get('visits')} kunjungan)")
    print("Badges           : BERDINDING (daftar per user = 401, "
          "terverifikasi audit)")
    print("=" * 64)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    d = build_dossier(sys.argv[1])
    name = ((d.get("profile") or {}).get("data") or {}).get("name") \
        or str(d["userId"])
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", name)
    path = os.path.join(OUT_DIR, f"{safe}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    print_summary(d)
    print(f"\nDossier tersimpan: {path}")


if __name__ == "__main__":
    main()

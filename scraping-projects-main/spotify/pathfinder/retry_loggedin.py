import json, subprocess, re, os, sys, time, hmac, hashlib, struct
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
OUT = "/home/hatch/workspace/spotify-scraper/data/pathfinder_data"
PF = "https://api-partner.spotify.com/pathfinder/v1/query"

sp_dc = sys.stdin.read().strip()
print("sp_dc received, length:", len(sp_dc))
assert len(sp_dc) > 50, "cookie too short"

# --- TOTP from current web-player bundle (v61, extracted 2026-12-03) ---
SECRET61 = ',7/*F("rLJ2oxaKL^f+E1xvP@N'
def totp_secret_bytes(s):
    nums = [ord(c) ^ ((i % 33) + 9) for i, c in enumerate(s)]
    return "".join(str(n) for n in nums).encode()
def totp(key, ts_ms):
    counter = int(ts_ms // 1000 // 30)
    msg = struct.pack(">Q", counter)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    o = digest[-1] & 0x0F
    code = (struct.unpack(">I", digest[o:o + 4])[0] & 0x7FFFFFFF) % 1000000
    return f"{code:06d}"
KEY = totp_secret_bytes(SECRET61)

def curl(url, headers=(), data=None):
    cmd = ["curl", "-s", "-m", "30", "-A", UA]
    for h in headers: cmd += ["-H", h]
    if data is not None: cmd += ["-d", data]
    cmd.append(url)
    return subprocess.run(cmd, capture_output=True, text=True).stdout

st = curl("https://open.spotify.com/api/server-time")
server_time = json.loads(st)["serverTime"]
print("serverTime:", server_time)
token = None
for reason in ("init", "transport"):
    q = (f"reason={reason}&productType=web_player&totp={totp(KEY, time.time() * 1000)}"
         f"&totpServer={totp(KEY, server_time * 1000)}&totpVer=61")
    resp = curl(f"https://open.spotify.com/api/token?{q}", headers=[f"Cookie: sp_dc={sp_dc}"])
    try:
        d = json.loads(resp)
    except Exception:
        d = {}
    if d.get("accessToken"):
        token = d["accessToken"]
        print("mint OK, reason =", reason, "| isAnonymous:", d.get("isAnonymous"))
        break
    print("mint attempt reason =", reason, "->", resp[:120])
assert token, "mint failed"

ops = {o["name"]: o for o in json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json"))}
summary_prev = {s["name"]: s for s in json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/harvest_summary.json"))}
TARGETS = ["profileAttributes", "libraryV3", "userLocation", "userAccountId", "userTopContent",
           "queryWhatsNewFeed", "whatsNewFeedNewItems",
           "getAlbum", "getAlbumNameAndTracks", "getArtistNameAndTracks", "queryAlbumTrackUris",
           "assistedCurationSearchAlbum", "assistedCurationSearchArtist",
           "queryInlineCurationSearchAlbum", "queryInlineCurationSearchArtist",
           "countryHubContent", "watchFeedEntity", "isFollowingUsers"]
S = {"track": "spotify:track:3CeCwYWvdfXbZLXFhBrbnf", "album": "spotify:album:151w1FgRZfnKZA9FEcg9Z3",
     "artist": "spotify:artist:06HL4z0CvFAxyc27GXpf02", "playlist": "spotify:playlist:37i9dQZF1DXcBWIGoYBM5M",
     "episode": "spotify:episode:2JthPa0KCZfuvKCBlxfCJs", "show": "spotify:show:26DYQBOVR0qSUQAAPLq2MJ",
     "user": "spotify:user:spotify"}
KIND = {"getAlbum": "album", "getAlbumNameAndTracks": "album", "queryAlbumTrackUris": "album",
        "getArtistNameAndTracks": "artist", "assistedCurationSearchAlbum": "album",
        "assistedCurationSearchArtist": "artist", "queryInlineCurationSearchAlbum": "album",
        "queryInlineCurationSearchArtist": "artist", "watchFeedEntity": "track", "countryHubContent": "track",
        "isFollowingUsers": "user"}

def call(op, variables):
    body = json.dumps({"operationName": op, "variables": variables,
                       "extensions": {"persistedQuery": {"version": 1, "sha256Hash": ops[op]["sha256Hash"]}}})
    out = curl(PF, headers=[f"Authorization: Bearer {token}", "app-platform: WebPlayer",
                            "content-type: application/json"], data=body)
    try: return json.loads(out)
    except Exception: return {"raw": out[:300]}

def default_for(op, var, typ):
    kind = KIND.get(op, "track")
    v = var.lower()
    if "uri" in v: return [S[kind]] if typ.startswith("[") else S[kind]
    if v.endswith("id") or v == "id": return S[kind].split(":")[-1]
    if "timezone" in v: return "Asia/Jakarta"
    if "searchterm" in v or v in ("query", "term"): return "Taylor Swift"
    if "locale" in v or "language" in v: return "en"
    if "market" in v or "country" in v: return "ID"
    if "offset" in v: return 0
    if typ.rstrip("!") == "Int" or "limit" in v or "size" in v or "count" in v or "first" in v: return 10
    if typ.rstrip("!") == "Float": return 0.0
    if typ.rstrip("!") == "Boolean": return False
    if "input" in v and "affinity" in typ.lower(): return {"offset": 0, "limit": 10, "sortBy": "AFFINITY", "timeRange": "LONG_TERM"}
    if typ.rstrip("!") == "String": return "Taylor Swift"
    if typ.rstrip("!") == "ID": return S[kind]
    return None

results = []
for name in TARGETS:
    variables = dict(summary_prev.get(name, {}).get("variables_used", {}))
    if "uri" not in variables: variables["uri"] = S[KIND.get(name, "track")]
    status, note, resp = "ERROR", "", None
    for _ in range(9):
        resp = call(name, variables)
        errs = resp.get("errors") if isinstance(resp, dict) else None
        data = resp.get("data") if isinstance(resp, dict) else None
        if data and any(x is not None for x in data.values()):
            status, note = "DATA", ",".join(list(data.keys())[:4]); break
        if data:
            status, note = "EMPTY", json.dumps(data)[:90]; break
        if not errs: status, note = "EMPTY", "no data no errors"; break
        msg = str(errs[0].get("message", ""))
        m = re.search(r"Variable '?\$(?P<var>[A-Za-z0-9_]+)'? of required type '?(?P<typ>[A-Za-z0-9_\[\]!]+)'? was not provided", msg) or re.search(r"missing variable `?\$(?P<var>[A-Za-z0-9_]+)`?:? for required GraphQL type `?(?P<typ>[A-Za-z0-9_\[\]!]+)", msg)
        if m:
            val = default_for(name, m.group("var"), m.group("typ").rstrip("!"))
            if val is None: note = f"no default for ${m.group('var')}"; break
            variables[m.group("var")] = val; continue
        note = msg[:120]; break
    if status == "DATA":
        json.dump(resp, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    results.append({"name": name, "status": status, "note": note})
    print(status, name, "-", note[:100])
    time.sleep(0.1)
json.dump(results, open("/home/hatch/workspace/spotify-scraper/pathfinder/harvest_loggedin_summary.json", "w"), indent=1)
print("done")

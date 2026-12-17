import json, subprocess, re, os, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
OUT = "/home/hatch/workspace/spotify-scraper/data/pathfinder_data"
subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "https://open.spotify.com/embed/track/3CeCwYWvdfXbZLXFhBrbnf", "-o", "/tmp/embed5.html"], capture_output=True)
TOK = re.search(r'"accessToken":"([^"]+)"', open("/tmp/embed5.html").read()).group(1)
ops = {o["name"]: o for o in json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json"))}
TRACK = "spotify:track:3CeCwYWvdfXbZLXFhBrbnf"
ARTIST = "spotify:artist:06HL4z0CvFAxyc27GXpf02"
IMG = "spotify:image:289c7f686f5b78ceeb224453cf9a15697a678a79"

def call(op, variables):
    body = json.dumps({"operationName": op, "variables": variables, "extensions": {"persistedQuery": {"version": 1, "sha256Hash": ops[op]["sha256Hash"]}}})
    out = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "-A", UA, "-H", f"Authorization: Bearer {TOK}",
                          "-H", "app-platform: WebPlayer", "-H", "content-type: application/json", "-d", body,
                          "https://api-partner.spotify.com/pathfinder/v1/query"], capture_output=True, text=True).stdout
    try: return json.loads(out)
    except Exception: return {"raw": out[:300]}

ATTEMPTS = {
    "queryArtistRelatedVideos": [{"uri": ARTIST, "limit": 10, "offset": 0, "showMapped": True, "showUnmapped": False}],
    "queryNpvArtist": [{"uri": TRACK, "artistUri": ARTIST, "trackUri": TRACK, "enableRelatedAudioTracks": True, "enableRelatedVideos": True}],
    "fetchExtractedColors": [{"uris": [TRACK], "imageUris": [IMG]}],
    "getDynamicColorsByUris": [{"uris": [TRACK], "imageUris": [IMG]}],
    "home": [{"timeZone": "Asia/Jakarta", "homeEndUserIntegration": {}}],
    "browseAll": [{"browseEndUserIntegration": {}, "pagePagination": {"offset": 0, "limit": 10}, "sectionPagination": {"offset": 0, "limit": 10}}],
    "npvPageContent": [{"uri": TRACK, "nowPlayingUri": TRACK, "endUserIntegration": {}}],
    "centralisedStatePlayerOptions": [{"deviceInfo": {"clientId": "web_player"}}],
    "getAlbum": [{"uri": "spotify:album:0VBjFJFcHhu7QDocog6D3s"}, {"uri": "spotify:album:19O46pvAPG1Xg6fxAuSU5F"}],
}
results = []
for name, tries in ATTEMPTS.items():
    got, last = None, None
    for v in tries:
        r = call(name, v); last = r
        if isinstance(r, dict) and r.get("data") and any(x is not None for x in r["data"].values()):
            got = (v, r); break
    if got:
        json.dump(got[1], open(os.path.join(OUT, name + ".json"), "w"), indent=1)
        results.append({"name": name, "status": "DATA", "note": ",".join(list(got[1]["data"].keys())[:4])})
    else:
        msg = ""
        if isinstance(last, dict) and last.get("errors"): msg = str(last["errors"][0].get("message", ""))[:160]
        elif isinstance(last, dict): msg = "data: " + json.dumps(last.get("data"))[:100]
        results.append({"name": name, "status": "ERROR", "note": msg})
    time.sleep(0.1)
json.dump(results, open("/home/hatch/workspace/spotify-scraper/pathfinder/harvest_retry2_summary.json", "w"), indent=1)
for r in results: print(r["status"], r["name"], "-", r["note"][:150])

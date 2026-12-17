import json, subprocess, re, os, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
OUT = "/home/hatch/workspace/spotify-scraper/data/pathfinder_data"
subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "https://open.spotify.com/embed/track/3CeCwYWvdfXbZLXFhBrbnf", "-o", "/tmp/embed4.html"], capture_output=True)
TOK = re.search(r'"accessToken":"([^"]+)"', open("/tmp/embed4.html").read()).group(1)
ops = {o["name"]: o for o in json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json"))}
TRACK = "spotify:track:3CeCwYWvdfXbZLXFhBrbnf"
ALBUM = "spotify:album:151w1FgRZfnKZA9FEcg9Z3"
ARTIST = "spotify:artist:06HL4z0CvFAxyc27GXpf02"
PLAYLIST = "spotify:playlist:37i9dQZF1DXcBWIGoYBM5M"
EPISODE = "spotify:episode:2JthPa0KCZfuvKCBlxfCJs"
SHOW = "spotify:show:26DYQBOVR0qSUQAAPLq2MJ"
USER = "spotify:user:spotify"

def call(op, variables):
    body = json.dumps({"operationName": op, "variables": variables, "extensions": {"persistedQuery": {"version": 1, "sha256Hash": ops[op]["sha256Hash"]}}})
    out = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "-A", UA, "-H", f"Authorization: Bearer {TOK}",
                          "-H", "app-platform: WebPlayer", "-H", "content-type: application/json", "-d", body,
                          "https://api-partner.spotify.com/pathfinder/v1/query"], capture_output=True, text=True).stdout
    try: return json.loads(out)
    except Exception: return {"raw": out[:300]}

ATTEMPTS = {
    "getEpisodeName": [{"uri": EPISODE}],
    "getPodcastOrBookName": [{"uri": SHOW}],
    "internalLinkRecommenderEpisode": [{"uri": EPISODE}],
    "internalLinkRecommenderShow": [{"uri": SHOW}],
    "similarAudiobooks": [{"uri": SHOW}],
    "queryArtistDiscoveredOn": [{"uri": ARTIST}],
    "queryArtistRelatedVideos": [{"uri": ARTIST, "limit": 10, "offset": 0}],
    "queryNpvArtist": [{"uri": TRACK, "artistUri": ARTIST, "trackUri": TRACK}],
    "fetchExtractedColorForPlaylistEntity": [{"uri": PLAYLIST}],
    "fetchExtractedColorAndImageForPlaylistEntity": [{"uri": PLAYLIST}],
    "fetchExtractedColors": [{"uris": [TRACK]}],
    "getDynamicColorsByUris": [{"uris": [TRACK]}],
    "getAlbum": [{"uri": ALBUM}],
    "getAlbumNameAndTracks": [{"uri": ALBUM}],
    "getArtistNameAndTracks": [{"uri": ARTIST}],
    "queryAlbumTracks": [{"uri": ALBUM, "offset": 0, "limit": 10}],
    "queryAlbumTrackUris": [{"uri": ALBUM}],
    "queryArtistDiscographyAll": [{"uri": ARTIST, "offset": 0, "limit": 10}],
    "queryArtistDiscographyAlbums": [{"uri": ARTIST, "offset": 0, "limit": 10}],
    "queryArtistDiscographySingles": [{"uri": ARTIST, "offset": 0, "limit": 10}],
    "queryArtistDiscographyCompilations": [{"uri": ARTIST, "offset": 0, "limit": 10}],
    "assistedCurationSearchAlbum": [{"uris": [ALBUM]}],
    "assistedCurationSearchArtist": [{"uris": [ARTIST]}],
    "queryInlineCurationSearchAlbum": [{"uris": [ALBUM]}],
    "queryInlineCurationSearchArtist": [{"uris": [ARTIST]}],
    "decorateQueuedByUsers": [{"uri": TRACK, "userUris": [USER]}],
    "isFollowingUsers": [{"uris": [USER]}],
    "isCurated": [{"uris": [PLAYLIST], "username": "spotify"}],
    "browseSection": [{"uri": PLAYLIST, "pagination": {"offset": 0, "limit": 10}}],
    "browsePage": [{"uri": PLAYLIST, "pagePagination": {"offset": 0, "limit": 10}, "sectionPagination": {"offset": 0, "limit": 10}}],
    "home": [{"timeZone": "Asia/Jakarta", "homeEndUserIntegration": "WEB_PLAYER"},
             {"timeZone": "Asia/Jakarta", "homeEndUserIntegration": {"platform": "WEB_PLAYER"}}],
    "homeSection": [{"timeZone": "Asia/Jakarta", "uri": PLAYLIST, "homeEndUserIntegration": "WEB_PLAYER"}],
    "homePinnedSections": [{"timeZone": "Asia/Jakarta", "homeEndUserIntegration": "WEB_PLAYER"}],
    "browseAll": [{"browseEndUserIntegration": "WEB_PLAYER", "pagePagination": {"offset": 0, "limit": 10}, "sectionPagination": {"offset": 0, "limit": 10}}],
    "npvPageContent": [{"uri": TRACK, "nowPlayingUri": TRACK, "endUserIntegration": "WEB_PLAYER"}],
    "userTopContent": [{"includeTopArtists": True, "includeTopTracks": True,
                        "topArtistsInput": {"offset": 0, "limit": 10, "sortBy": "AFFINITY", "timeRange": "LONG_TERM"},
                        "topTracksInput": {"offset": 0, "limit": 10, "sortBy": "AFFINITY", "timeRange": "LONG_TERM"}}],
    "centralisedStatePlayerOptions": [{"deviceInfo": {}}],
}
results = []
for name, tries in ATTEMPTS.items():
    if os.path.exists(os.path.join(OUT, name + ".json")):
        results.append({"name": name, "status": "DATA", "note": "saved in earlier partial run", "variables_used": {}})
        continue
    got = None
    for v in tries:
        r = call(name, v)
        if isinstance(r, dict) and r.get("data") and any(x is not None for x in r["data"].values()):
            got = (v, r); break
        last = r
    if got:
        json.dump(got[1], open(os.path.join(OUT, name + ".json"), "w"), indent=1)
        results.append({"name": name, "status": "DATA", "note": ",".join(list(got[1]["data"].keys())[:4]), "variables_used": got[0]})
    else:
        msg = ""
        if isinstance(last, dict) and last.get("errors"): msg = str(last["errors"][0].get("message", ""))[:120]
        elif isinstance(last, dict): msg = "data null/empty: " + json.dumps(last.get("data"))[:80]
        results.append({"name": name, "status": "ERROR", "note": msg, "variables_used": tries[-1]})
    time.sleep(0.1)
json.dump(results, open("/home/hatch/workspace/spotify-scraper/pathfinder/harvest_retry_summary.json", "w"), indent=1)
for r in results: print(r["status"], r["name"], "-", r["note"][:100])

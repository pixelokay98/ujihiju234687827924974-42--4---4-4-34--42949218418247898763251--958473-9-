import json, subprocess, re, os, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
OUT = "/home/hatch/workspace/spotify-scraper/data/pathfinder_data"
os.makedirs(OUT, exist_ok=True)
subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "https://open.spotify.com/embed/track/3CeCwYWvdfXbZLXFhBrbnf", "-o", "/tmp/embed3.html"], capture_output=True)
TOK = re.search(r'"accessToken":"([^"]+)"', open("/tmp/embed3.html").read()).group(1)

S = {
    "track": "spotify:track:3CeCwYWvdfXbZLXFhBrbnf", "track_id": "3CeCwYWvdfXbZLXFhBrbnf",
    "album": "spotify:album:7B6O898MNj77H9ShHbrpCK", "album_id": "7B6O898MNj77H9ShHbrpCK",
    "artist": "spotify:artist:06HL4z0CvFAxyc27GXpf02", "artist_id": "06HL4z0CvFAxyc27GXpf02",
    "playlist": "spotify:playlist:37i9dQZF1DXcBWIGoYBM5M", "playlist_id": "37i9dQZF1DXcBWIGoYBM5M",
    "episode": "spotify:episode:2JthPa0KCZfuvKCBlxfCJs", "episode_id": "2JthPa0KCZfuvKCBlxfCJs",
    "show": "spotify:show:26DYQBOVR0qSUQAAPLq2MJ", "show_id": "26DYQBOVR0qSUQAAPLq2MJ",
    "audiobook": "spotify:show:44dTPHiE4nqcocLpdY1NKd", "audiobook_id": "44dTPHiE4nqcocLpdY1NKd",
}
# per-op default uri kind
URI_KIND = {}
for n in ("fetchPlaylist fetchPlaylistContents fetchPlaylistMetadata playlistPermissions playlistSection thisisPlaylistExtension smartShuffle getLists getListsContents getListsMetadata".split()): URI_KIND[n] = "playlist"
for n in ("getAlbum queryAlbumTracks queryAlbumTrackUris queryAlbumMerch fetchExtractedColorAndImageForAlbumEntity fetchExtractedColorForAlbumEntity similarAlbumsBasedOnThisTrack".split()): URI_KIND[n] = "album"
for n in ("queryArtistOverview queryArtistDiscographyAll queryArtistDiscographyAlbums queryArtistDiscographySingles queryArtistDiscographyCompilations queryArtistDiscographyOverview queryArtistRelated queryArtistAppearsOn queryArtistFeaturing queryArtistPlaylists queryArtistAboutModal queryArtistMinimal queryMoreByArtist queryNpvArtist getArtistNameAndTracks fetchExtractedColorAndImageForArtistEntity fetchExtractedColorForArtistEntity ArtistConcerts".split()): URI_KIND[n] = "artist"
for n in ("getEpisodeOrChapter queryNpvEpisode episodeSponsoredContent fetchExtractedColorAndImageForEpisodeEntity fetchExtractedColorForEpisodeEntity decorateContextEpisodesOrChapters".split()): URI_KIND[n] = "episode"
for n in ("queryShowMetadataV2 queryPodcastEpisodes fetchExtractedColorAndImageForPodcastEntity fetchExtractedColorForPodcastEntity".split()): URI_KIND[n] = "show"
for n in ("queryBookChapters getAudiobooksMetadata".split()): URI_KIND[n] = "audiobook"

def default_for(op, var, typ):
    kind = URI_KIND.get(op, "track")
    v = var.lower()
    if "uri" in v: return [S[kind]] if typ.startswith("[") else S[kind]
    if v in ("id", "entityid", "itemid") or v.endswith("id"): return S[kind + "_id"]
    if "latitude" in v: return -6.2088
    if "longitude" in v: return 106.8456
    if "timezone" in v: return "Asia/Jakarta"
    if "searchterm" in v or v in ("query", "term", "q"): return "Taylor Swift"
    if "locale" in v or "language" in v: return "en"
    if "market" in v or "country" in v: return "ID"
    if "offset" in v: return 0
    if typ == "Int" or "limit" in v or "size" in v or "count" in v or "first" in v: return 10
    if typ == "Float": return 0.0
    if typ == "Boolean": return True if ("include" in v or "enable" in v) else False
    if typ == "String": return "Taylor Swift"
    if typ == "ID": return S[kind]
    return None

def call(op, h, variables):
    body = json.dumps({"operationName": op, "variables": variables, "extensions": {"persistedQuery": {"version": 1, "sha256Hash": h}}})
    out = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "-A", UA, "-H", f"Authorization: Bearer {TOK}",
                          "-H", "app-platform: WebPlayer", "-H", "content-type: application/json", "-d", body,
                          "https://api-partner.spotify.com/pathfinder/v1/query"], capture_output=True, text=True).stdout
    try: return json.loads(out)
    except Exception: return {"raw": out[:300]}

ops = {o["name"]: o for o in json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json"))}
targets = [n for n, o in ops.items() if o["type"] == "query"]
summary = []
for name in sorted(targets):
    o = ops[name]
    variables = {}
    # seed common vars upfront to cut rounds
    for var, typ in (("uri", "ID"),):
        variables[var] = default_for(name, var, typ)
    resp, status, note = None, "ERROR", ""
    for round_ in range(9):
        resp = call(name, o["sha256Hash"], variables)
        errs = resp.get("errors") if isinstance(resp, dict) else None
        data = resp.get("data") if isinstance(resp, dict) else None
        if data: status, note = "DATA", ",".join(list(data.keys())[:5]); break
        if not errs: status, note = "EMPTY", "no data, no errors"; break
        msg = str(errs[0].get("message", ""))
        if "not authorized" in msg.lower() or "unauthenticated" in msg.lower(): status, note = "LOGIN", msg[:100]; break
        m = re.search(r"Variable '?\$(?P<var>[A-Za-z0-9_]+)'? of required type '?(?P<typ>[A-Za-z0-9_\[\]!]+)'? was not provided", msg) or re.search(r"missing variable `?\$(?P<var>[A-Za-z0-9_]+)`?:? for required GraphQL type `?(?P<typ>[A-Za-z0-9_\[\]!]+)", msg)
        if m:
            var, typ = m.group("var"), m.group("typ").rstrip("!")
            val = default_for(name, var, typ)
            if val is None: status, note = "ERROR", f"no default for ${var} ({typ})"; break
            variables[var] = val; continue
        status, note = "ERROR", msg[:120]; break
    if status == "DATA":
        json.dump(resp, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    summary.append({"name": name, "status": status, "note": note, "variables_used": variables})
    time.sleep(0.1)
json.dump(summary, open("/home/hatch/workspace/spotify-scraper/pathfinder/harvest_summary.json", "w"), indent=1)
from collections import Counter
print(Counter(s["status"] for s in summary))
for s in summary: print(s["status"], s["name"], "-", s["note"][:90])

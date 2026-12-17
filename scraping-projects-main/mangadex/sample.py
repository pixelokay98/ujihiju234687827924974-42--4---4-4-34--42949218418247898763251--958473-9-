"""MangaDex public API sampler: one real sample per public GET family.
Chains IDs: manga list -> manga -> feed -> chapter -> at-home, cover,
author, group, user, statistics, tags, aggregate, recommendations, etc.
Saves full raw JSON to data/raw/<name>.json and trimmed to data/samples/<name>.json.
No credentials used anywhere."""
import json, os, time, urllib.request, urllib.error, urllib.parse

BASE = "https://api.mangadex.org"
UA = {"User-Agent": "MuseScraper/1.0 (personal documentation project)", "Accept": "application/json"}
ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "data", "raw")
SMP = os.path.join(ROOT, "data", "samples")
os.makedirs(RAW, exist_ok=True)
os.makedirs(SMP, exist_ok=True)

results = {}  # name -> (status, note)

def call(method, path, body=None):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=dict(UA, **({"Content-Type": "application/json"} if data else {})))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {}
    finally:
        time.sleep(0.45)  # stay well under rate limits

def trim(obj, depth=0):
    """Trim collections to max 3 items; keep everything else."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == "data" and isinstance(v, list):
                out[k] = [trim(x, depth + 1) for x in v[:3]]
                if len(v) > 3:
                    out["_trimmed_note"] = f"data list cut: {len(v)} -> 3 items"
            else:
                out[k] = trim(v, depth + 1)
        return out
    if isinstance(obj, list):
        return [trim(x, depth + 1) for x in obj[:10]] if len(obj) > 10 else [trim(x, depth + 1) for x in obj]
    return obj

def save(name, status, payload, note=""):
    with open(os.path.join(RAW, name + ".json"), "w") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    with open(os.path.join(SMP, name + ".json"), "w") as f:
        json.dump(trim(payload), f, ensure_ascii=False, indent=1)
    results[name] = (status, note)
    print(f"{name}: HTTP {status} {note}")

def rel_id(entity, rtype):
    for r in (entity or {}).get("relationships", []):
        if r.get("type") == rtype:
            return r.get("id")
    return None

# --- ping (plain text) ---
req = urllib.request.Request(BASE + "/ping", headers=UA)
with urllib.request.urlopen(req, timeout=30) as r:
    ping_body = r.read().decode()
    ping_status = r.status
open(os.path.join(RAW, "ping.txt"), "w").write(ping_body)
results["ping"] = (ping_status, "text/plain body saved as ping.txt")
print("ping:", ping_status, repr(ping_body))
time.sleep(0.45)

# --- tags (needed early, standalone) ---
st, tags = call("GET", "/manga/tag")
save("manga_tag_list", st, tags, f"{len(tags.get('data', []))} tags")

# --- manga list -> chain root ---
st, mlist = call("GET", "/manga?limit=3&includes[]=author&includes[]=artist&includes[]=cover_art")
save("manga_list", st, mlist)
manga = mlist["data"][0]
MID = manga["id"]
author_id = rel_id(manga, "author")
artist_id = rel_id(manga, "artist")
cover_id = rel_id(manga, "cover_art")
print("manga:", MID, manga["attributes"].get("title"))

st, m = call("GET", f"/manga/{MID}?includes[]=author&includes[]=artist&includes[]=cover_art")
save("manga_by_id", st, m)

st, rnd = call("GET", "/manga/random")
save("manga_random", st, rnd)

st, agg = call("GET", f"/manga/{MID}/aggregate?translatedLanguage[]=en")
save("manga_aggregate", st, agg)

st, rec = call("GET", f"/manga/{MID}/recommendation")
save("manga_recommendation", st, rec)

st, rel = call("GET", f"/manga/{MID}/relation")
save("manga_relation_list", st, rel)

# --- chapter list + feed -> chapter chain ---
st, clist = call("GET", "/chapter?limit=3&includes[]=scanlation_group&includes[]=user")
save("chapter_list", st, clist)

st, feed = call("GET", f"/manga/{MID}/feed?limit=5&translatedLanguage[]=en&order[publishAt]=desc&includes[]=scanlation_group&includes[]=user")
save("manga_feed", st, feed)

chapter = None
for c in feed.get("data", []):
    a = c.get("attributes", {})
    if a.get("pages", 0) > 0 and not a.get("externalUrl"):
        chapter = c
        break
if chapter is None and feed.get("data"):
    chapter = feed["data"][0]
CID = chapter["id"] if chapter else (clist["data"][0]["id"] if clist.get("data") else None)
group_id = rel_id(chapter, "scanlation_group") if chapter else None
uploader_id = rel_id(chapter, "user") if chapter else None
print("chapter:", CID, "group:", group_id, "uploader:", uploader_id)

if CID:
    st, ch = call("GET", f"/chapter/{CID}?includes[]=scanlation_group&includes[]=user&includes[]=manga")
    save("chapter_by_id", st, ch)
    st, ah = call("GET", f"/at-home/server/{CID}")
    save("at_home_server", st, ah, "baseUrl+hash+filenames only, no images downloaded")

# --- cover ---
st, cov = call("GET", f"/cover?manga[]={MID}&limit=3&includes[]=user")
save("cover_list", st, cov)
if not cover_id and cov.get("data"):
    cover_id = cov["data"][0]["id"]
if cover_id:
    st, cv = call("GET", f"/cover/{cover_id}?includes[]=user")
    save("cover_by_id", st, cv)

# --- author / artist (same entity type on MangaDex) ---
st, alist = call("GET", "/author?limit=3")
save("author_list", st, alist)
if author_id:
    st, au = call("GET", f"/author/{author_id}?includes[]=manga")
    save("author_by_id", st, au)
if artist_id and artist_id != author_id:
    st, ar = call("GET", f"/author/{artist_id}")
    save("artist_by_id", st, ar, "artist is an author entity")

# --- scanlation group ---
st, glist = call("GET", "/group?limit=3")
save("group_list", st, glist)
if group_id:
    st, g = call("GET", f"/group/{group_id}?includes[]=leader&includes[]=members")
    save("group_by_id", st, g)

# --- user ---
if uploader_id:
    st, u = call("GET", f"/user/{uploader_id}")
    save("user_by_id", st, u)
    st, ul = call("GET", f"/user/{uploader_id}/list?limit=3")
    save("user_public_lists", st, ul)
    if ul.get("data"):
        list_id = ul["data"][0]["id"]
        st, li = call("GET", f"/list/{list_id}")
        save("customlist_by_id", st, li)
        st, lf = call("GET", f"/list/{list_id}/feed?limit=3&translatedLanguage[]=en")
        save("customlist_feed", st, lf)

# --- statistics (spec marks auth; test empirically) ---
st, sm = call("GET", f"/statistics/manga/{MID}")
save("statistics_manga", st, sm, "spec says auth; tested without token")
st, sml = call("GET", f"/statistics/manga?manga[]={MID}")
save("statistics_manga_batch", st, sml)
if group_id:
    st, sg = call("GET", f"/statistics/group/{group_id}")
    save("statistics_group", st, sg, "spec says auth; tested without token")
if CID:
    st, sc = call("GET", f"/statistics/chapter/{CID}")
    save("statistics_chapter", st, sc, "spec says auth; tested without token")

# --- report reasons (spec marks auth; test) ---
st, rr = call("GET", "/report/reasons/manga")
save("report_reasons_manga", st, rr, "spec says auth; tested without token")

# --- legacy mapping (public POST in spec) ---
st, lm = call("POST", "/legacy/mapping", {"type": "manga", "ids": [1]})
save("legacy_mapping", st, lm, "public POST per spec")

print("\n=== SUMMARY ===")
for k, (s, n) in results.items():
    print(f"{k}: {s} {n}")
json.dump({k: {"status": s, "note": n} for k, (s, n) in results.items()},
          open(os.path.join(ROOT, "data", "sample_index.json"), "w"), indent=1)
print("chain ids: manga", MID, "| chapter", CID, "| group", group_id, "| uploader", uploader_id, "| author", author_id, "| cover", cover_id)

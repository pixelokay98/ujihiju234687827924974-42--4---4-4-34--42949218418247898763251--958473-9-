"""Follow-up: find a public CustomList via other uploaders/users, sample
/list/{id} and /list/{id}/feed; retry legacy mapping once; rebuild index."""
import json, os, time, urllib.request, urllib.error

BASE = "https://api.mangadex.org"
UA = {"User-Agent": "MuseScraper/1.0 (personal documentation project)", "Accept": "application/json"}
ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "data", "raw")
SMP = os.path.join(ROOT, "data", "samples")

def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers=dict(UA, **({"Content-Type": "application/json"} if data else {})))
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {}
    finally:
        time.sleep(0.45)

def trim(obj):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == "data" and isinstance(v, list):
                out[k] = [trim(x) for x in v[:3]]
                if len(v) > 3:
                    out["_trimmed_note"] = f"data list cut: {len(v)} -> 3 items"
            else:
                out[k] = trim(v)
        return out
    if isinstance(obj, list):
        return [trim(x) for x in obj[:10]]
    return obj

def save(name, payload):
    json.dump(payload, open(os.path.join(RAW, name + ".json"), "w"), ensure_ascii=False, indent=1)
    json.dump(trim(payload), open(os.path.join(SMP, name + ".json"), "w"), ensure_ascii=False, indent=1)

# gather candidate user ids: chapter uploaders + group members from saved raws
candidates = []
clist = json.load(open(os.path.join(RAW, "chapter_list.json")))
for c in clist.get("data", []):
    for r in c.get("relationships", []):
        if r.get("type") == "user":
            candidates.append(r["id"])
g = json.load(open(os.path.join(RAW, "group_by_id.json")))
for r in g.get("data", {}).get("relationships", []):
    if r.get("type") in ("user", "leader", "member"):
        candidates.append(r["id"])
candidates = list(dict.fromkeys(candidates))
print("candidate users:", len(candidates))

found = None
for uid in candidates[:8]:
    st, ul = call("GET", f"/user/{uid}/list?limit=3")
    print("user", uid, "lists:", st, len(ul.get("data", [])))
    if ul.get("data"):
        found = (uid, ul)
        break

if found:
    uid, ul = found
    save("user_public_lists", ul)
    list_id = ul["data"][0]["id"]
    st, li = call("GET", f"/list/{list_id}")
    save("customlist_by_id", li)
    print("customlist_by_id:", st, list_id)
    st, lf = call("GET", f"/list/{list_id}/feed?limit=3&translatedLanguage[]=en")
    save("customlist_feed", lf)
    print("customlist_feed:", st)
else:
    print("NO public custom list found among candidates")

# legacy mapping retry (single, long timeout)
try:
    st, lm = call("POST", "/legacy/mapping", {"type": "manga", "ids": [1]})
    save("legacy_mapping", lm)
    print("legacy_mapping:", st)
except Exception as e:
    print("legacy_mapping FAILED:", type(e).__name__, e)

# rebuild sample index from files on disk
idx = {}
for fn in sorted(os.listdir(RAW)):
    if fn.endswith(".json"):
        idx[fn[:-5]] = {"file": "data/raw/" + fn}
for fn in sorted(os.listdir(SMP)):
    if fn.endswith(".json") and fn[:-5] in idx:
        idx[fn[:-5]]["sample"] = "data/samples/" + fn
json.dump(idx, open(os.path.join(ROOT, "data", "sample_index.json"), "w"), indent=1)
print("index entries:", len(idx))

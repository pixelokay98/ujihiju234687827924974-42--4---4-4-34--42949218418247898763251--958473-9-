import json, subprocess, os, concurrent.futures
d = json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/chunkmap.json"))
hashes, names = d["hashes"], d["names"]
OUT = "/home/hatch/workspace/spotify-scraper/pathfinder/bundles/chunks"
os.makedirs(OUT, exist_ok=True)
def dl(item):
    cid, h = item
    name = names.get(cid, cid)
    fn = f"{name}.{h}.js"
    path = os.path.join(OUT, fn)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return (fn, os.path.getsize(path), "cached")
    url = f"https://open.spotifycdn.com/cdn/build/web-player/{fn}"
    r = subprocess.run(["curl", "-s", "-m", "60", "-o", path, "-w", "%{http_code}", url], capture_output=True, text=True)
    sz = os.path.getsize(path) if os.path.exists(path) else 0
    return (fn, sz, r.stdout.strip())
with concurrent.futures.ThreadPoolExecutor(12) as ex:
    res = list(ex.map(dl, hashes.items()))
ok = [r for r in res if r[2] in ("200", "cached")]
print("downloaded ok:", len(ok), "of", len(res), "total bytes:", sum(r[1] for r in ok))
bad = [r for r in res if r[2] not in ("200", "cached")]
for b in bad[:10]: print("BAD", b)

import re, json, os, glob
files = glob.glob("/home/hatch/workspace/spotify-scraper/pathfinder/bundles/*.js") + glob.glob("/home/hatch/workspace/spotify-scraper/pathfinder/bundles/chunks/*.js")
pat = re.compile(r'new [A-Za-z_$][A-Za-z0-9_$]*\.l\("([A-Za-z0-9_]+)","(query|mutation)","([a-f0-9]{64})"')
ops = {}
for f in files:
    src = open(f, encoding="utf-8", errors="replace").read()
    for name, kind, h in pat.findall(src):
        ops.setdefault(name, {"name": name, "type": kind, "sha256Hash": h, "files": set()})
        if ops[name]["sha256Hash"] != h:
            ops[name].setdefault("alt_hashes", set()).add(h)
        ops[name]["files"].add(os.path.basename(f))
out = []
for name in sorted(ops):
    o = ops[name]
    out.append({"name": o["name"], "type": o["type"], "sha256Hash": o["sha256Hash"],
                "alt_hashes": sorted(o.get("alt_hashes", [])), "files": sorted(o["files"])})
json.dump(out, open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json", "w"), indent=1)
print("total operations:", len(out))
print("queries:", sum(1 for o in out if o['type'] == 'query'), "mutations:", sum(1 for o in out if o['type'] == 'mutation'))
print("unique hashes:", len(set(o['sha256Hash'] for o in out)))
for o in out: print(f"{o['type'][:1].upper()} {o['name']} {o['sha256Hash'][:12]}…")

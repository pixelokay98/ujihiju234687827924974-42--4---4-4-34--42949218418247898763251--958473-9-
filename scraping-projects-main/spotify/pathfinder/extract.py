import re, json, os
B = "/home/hatch/workspace/spotify-scraper/pathfinder/bundles"
src = ""
for f in sorted(os.listdir(B)):
    if f.endswith(".js"):
        src += open(os.path.join(B, f), encoding="utf-8", errors="replace").read()
print("total chars", len(src))
hashes = [(m.start(), m.group(0)) for m in re.finditer(r'[a-f0-9]{64}', src)]
print("hash occurrences", len(hashes), "unique", len(set(h for _, h in hashes)))
# operation-name-like identifiers near hashes: look at window +-600 chars
def nearby_ops(pos, win=700):
    seg = src[max(0, pos-win):pos+win]
    ops = re.findall(r'"([A-Za-z][A-Za-z0-9_]{3,60})"', seg)
    return ops
results = {}
for pos, h in hashes:
    ops = nearby_ops(pos)
    cand = [o for o in ops if re.match(r'^(get|fetch|query|search|home|profile|browse|create|update|add|remove|follow|unfollow|library|user|artist|album|track|playlist|episode|show|audiobook|chapter|concert|discography|related|top|recent|made|wrapped)', o, re.I)]
    results.setdefault(h, set()).update(cand)
for h, ops in sorted(results.items()):
    print(h, sorted(ops)[:8])
# also: contexts of literal sha256Hash
for m in re.finditer(r'sha256Hash', src):
    print("CTX:", src[max(0,m.start()-260):m.start()+120].replace("\n", " ")[:380])
    print("---")
json.dump({h: sorted(ops) for h, ops in results.items()}, open("/home/hatch/workspace/spotify-scraper/pathfinder/hash_context_raw.json", "w"), indent=1)

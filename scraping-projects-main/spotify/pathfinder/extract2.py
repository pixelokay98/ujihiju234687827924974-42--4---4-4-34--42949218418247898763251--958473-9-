import re, json, os
B = "/home/hatch/workspace/spotify-scraper/pathfinder/bundles"
src = open(os.path.join(B, "web-player.7fd985c2.js"), encoding="utf-8", errors="replace").read()
# find chunk url construction
for m in re.finditer(r'\.js"', src):
    seg = src[max(0, m.start()-400):m.start()+60]
    if "chunk" in seg.lower() or "cdn" in seg.lower() or "+" in seg:
        print(seg.replace("\n", " ")[-420:])
        print("=====")
        break
# print segment containing the chunk hash map start
i = src.find('1169:"9bc89ae7"')
print(src[max(0, i-500):i+200].replace("\n", " "))

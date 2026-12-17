import json, subprocess, re, sys, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
# fresh anonymous embed token
subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "https://open.spotify.com/embed/track/3CeCwYWvdfXbZLXFhBrbnf", "-o", "/tmp/embed2.html"], capture_output=True)
tok = re.search(r'"accessToken":"([^"]+)"', open("/tmp/embed2.html").read()).group(1)
print("anon token acquired")
ops = json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json"))
results = []
for i, o in enumerate(ops):
    body = json.dumps({"operationName": o["name"], "variables": {}, "extensions": {"persistedQuery": {"version": 1, "sha256Hash": o["sha256Hash"]}}})
    out = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "-A", UA,
                          "-H", f"Authorization: Bearer {tok}", "-H", "app-platform: WebPlayer",
                          "-H", "content-type: application/json", "-d", body,
                          "https://api-partner.spotify.com/pathfinder/v1/query"], capture_output=True, text=True).stdout
    try:
        d = json.loads(out)
    except Exception:
        d = {"raw": out[:200]}
    msg = ""
    if isinstance(d, dict) and d.get("errors"):
        msg = str(d["errors"][0].get("message", ""))[:110]
    elif isinstance(d, dict) and "data" in d:
        msg = "DATA " + ",".join(list((d.get("data") or {}).keys())[:4])
    status = "NOT_FOUND" if "PersistedQueryNotFound" in msg or "persisted" in msg.lower() and "not found" in msg.lower() else ("DATA" if msg.startswith("DATA") else "REGISTERED")
    results.append({"name": o["name"], "type": o["type"], "sha256Hash": o["sha256Hash"], "probe": status, "detail": msg})
    if (i + 1) % 30 == 0: print(f"{i+1}/{len(ops)} probed")
    time.sleep(0.15)
json.dump(results, open("/home/hatch/workspace/spotify-scraper/pathfinder/operations_verified.json", "w"), indent=1)
from collections import Counter
print(Counter(r["probe"] for r in results))
for r in results:
    if r["probe"] == "NOT_FOUND": print("STALE/UNKNOWN:", r["name"], r["detail"])

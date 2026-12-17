import json, subprocess, re, os, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
OUT = "/home/hatch/workspace/spotify-scraper/data/pathfinder_data"
subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "https://open.spotify.com/embed/track/3CeCwYWvdfXbZLXFhBrbnf", "-o", "/tmp/embed6.html"], capture_output=True)
TOK = re.search(r'"accessToken":"([^"]+)"', open("/tmp/embed6.html").read()).group(1)
ops = {o["name"]: o for o in json.load(open("/home/hatch/workspace/spotify-scraper/pathfinder/operations.json"))}
def call(op, variables):
    body = json.dumps({"operationName": op, "variables": variables, "extensions": {"persistedQuery": {"version": 1, "sha256Hash": ops[op]["sha256Hash"]}}})
    out = subprocess.run(["curl", "-s", "-m", "25", "-X", "POST", "-A", UA, "-H", f"Authorization: Bearer {TOK}",
                          "-H", "app-platform: WebPlayer", "-H", "content-type: application/json", "-d", body,
                          "https://api-partner.spotify.com/pathfinder/v1/query"], capture_output=True, text=True).stdout
    try: return json.loads(out)
    except Exception: return {"raw": out[:300]}

# home scalar guesses
for val in (1, True, ["WEB_PLAYER"], {"integrationId": "WEB_PLAYER"}):
    r = call("home", {"timeZone": "Asia/Jakarta", "homeEndUserIntegration": val})
    msg = ""
    if isinstance(r, dict) and r.get("errors"): msg = str(r["errors"][0].get("message", ""))[:130]
    print("home guess", json.dumps(val)[:40], "->", "DATA" if (isinstance(r, dict) and r.get("data")) else msg)
    if isinstance(r, dict) and r.get("data"):
        json.dump(r, open(os.path.join(OUT, "home.json"), "w"), indent=1); break
    time.sleep(0.1)

# player options: iterative field discovery
dev = {"clientId": "web_player"}
for i in range(8):
    r = call("centralisedStatePlayerOptions", {"deviceInfo": dev})
    if isinstance(r, dict) and r.get("data") and any(x is not None for x in r["data"].values()):
        json.dump(r, open(os.path.join(OUT, "centralisedStatePlayerOptions.json"), "w"), indent=1)
        print("playerOptions DATA with deviceInfo:", json.dumps(dev)); break
    msg = str(r["errors"][0].get("message", "")) if isinstance(r, dict) and r.get("errors") else ""
    m = re.search(r"at `\$deviceInfo\.([A-Za-z0-9_]+)`", msg)
    print("playerOptions round", i, "->", msg[:120])
    if not m: break
    field = m.group(1)
    dev[field] = "1.0" if "version" in field.lower() else ("WEB" if "type" in field.lower() or "platform" in field.lower() else "web_player")
    time.sleep(0.1)

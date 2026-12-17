#!/usr/bin/env python3
"""Probe Roblox service subdomains: root + /docs availability."""
import json, time, urllib.request, urllib.error

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

SERVICES = [
    "accountinformation", "accountsettings", "ads", "assetdelivery", "auth",
    "avatar", "badges", "billing", "catalog", "chat", "contacts", "develop",
    "discovery", "economy", "economycreator", "engagementpayouts", "friends",
    "games", "groups", "inventory", "itemconfiguration", "locale",
    "marketplace", "notifications", "premiumfeatures", "presence",
    "privatemessages", "publish", "search", "textfilter", "thumbnails",
    "trades", "twostepverification", "users", "voice", "apis",
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read()
            return r.status, r.headers.get("Content-Type", ""), body
    except urllib.error.HTTPError as e:
        try:
            body = e.read()
        except Exception:
            body = b""
        return e.code, e.headers.get("Content-Type", "") if e.headers else "", body
    except Exception as e:
        return None, str(e), b""

results = {}
for svc in SERVICES:
    entry = {}
    for path in ["/", "/docs"]:
        status, ctype, body = fetch(f"https://{svc}.roblox.com{path}")
        entry[path] = {"status": status, "ctype": ctype, "len": len(body)}
        if path == "/docs" and body:
            text = body.decode("utf-8", "replace")
            entry["docs_snippet"] = text[:2000]
        time.sleep(0.5)
    results[svc] = entry
    print(svc, entry["/"]["status"], entry["/docs"]["status"], entry["/docs"]["ctype"], entry["/docs"]["len"])

with open("/tmp/probe_services.json", "w") as f:
    json.dump(results, f, indent=1)
print("saved /tmp/probe_services.json")

#!/usr/bin/env python3
"""Download first-party per-domain API reference markdown from Creator Hub."""
import os, re, time, urllib.request, urllib.error

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
OUT = "/tmp/domains"
os.makedirs(OUT, exist_ok=True)

CANDIDATES = [
    "abtesting", "accountinformation", "accountsettings", "ads", "api",
    "assetdelivery", "auth", "avatar", "badges", "billing", "catalog",
    "cdnproviders", "chat", "clientsettings", "contacts", "develop",
    "discussions", "discovery", "economy", "economycreator",
    "engagementpayouts", "followings", "friends", "gameinternationalization",
    "gamejoin", "gamepersistence", "games", "groups", "groupsmoderation",
    "inventory", "itemconfiguration", "locale", "marketplace", "metrics",
    "midas", "notifications", "points", "premiumfeatures", "presence",
    "privatemessages", "publish", "search", "textfilter", "thumbnails",
    "trades", "translationroles", "translations", "twostepverification",
    "users", "voice",
]

for slug in CANDIDATES:
    url = f"https://create.roblox.com/docs/cloud/reference/domains/{slug}.md"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            text = r.read().decode("utf-8", "replace")
        m = re.search(r"endpoints:\s*(\d+)", text)
        v = re.search(r"versions:\s*\[([^\]]*)\]", text)
        base = re.search(r"api_base_url:\s*\"([^\"]+)\"", text)
        with open(f"{OUT}/{slug}.md", "w") as f:
            f.write(text)
        print(f"{slug}: 200 endpoints={m.group(1) if m else '?'} versions={v.group(1) if v else '?'} base={base.group(1) if base else '?'} bytes={len(text)}")
    except urllib.error.HTTPError as e:
        print(f"{slug}: HTTP {e.code}")
    except Exception as e:
        print(f"{slug}: ERR {e}")
    time.sleep(0.6)
print("done")

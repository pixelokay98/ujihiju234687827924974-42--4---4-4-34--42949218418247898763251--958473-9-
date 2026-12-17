import sys
from curl_cffi import requests as creq

urls = [
    "https://www.reddit.com/r/popular.json?limit=3",
    "https://old.reddit.com/r/popular.json?limit=3",
    "https://www.reddit.com/r/indonesia/hot.json?limit=3",
]
for u in urls:
    try:
        r = creq.get(u, impersonate="chrome", timeout=25)
        print(u, "->", r.status_code, len(r.content), r.text[:120].replace("\n", " "))
    except Exception as e:
        print(u, "-> ERR", type(e).__name__, str(e)[:120])

import json, re, urllib.request

html = open('/tmp/ytm_home.html', encoding='utf-8', errors='ignore').read()
key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html).group(1)
ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html).group(1)

body = {
    "context": {"client": {"clientName": "WEB_REMIX", "clientVersion": ver, "hl": "en", "gl": "ID"}},
    "query": "Taylor Swift Love Story",
}
req = urllib.request.Request(
    f"https://music.youtube.com/youtubei/v1/search?key={key}&prettyPrint=false",
    data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json",
             "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36",
             "Origin": "https://music.youtube.com", "Referer": "https://music.youtube.com/"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.load(r)

out = json.dumps(data)[:400]
print("OK, top-level keys:", list(data.keys()))
print(out)
open('/home/hatch/workspace/ytmusic-scraper/data/probe_search_raw.json', 'w').write(json.dumps(data, indent=1))
print("saved full response")

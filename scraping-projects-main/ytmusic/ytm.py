"""Minimal YouTube Music Innertube client (anonymous, WEB_REMIX) via curl."""
import json, re, subprocess, sys

HOME_HTML = '/tmp/ytm_home.html'
BASE = 'https://music.youtube.com/youtubei/v1'

def _cfg():
    html = open(HOME_HTML, encoding='utf-8', errors='ignore').read()
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html).group(1)
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html).group(1)
    return key, ver

KEY, VER = _cfg()

def call(endpoint, body, client=None, extra_ctx=None):
    ctx_client = {"clientName": "WEB_REMIX", "clientVersion": VER, "hl": "en", "gl": "ID"}
    if client:
        ctx_client.update(client)
    if extra_ctx:
        ctx_client.update(extra_ctx)
    payload = {"context": {"client": ctx_client}}
    payload.update(body)
    url = f"{BASE}/{endpoint}?key={KEY}&prettyPrint=false"
    p = subprocess.run(
        ['curl', '-s', '-m', '60', '-X', 'POST', url,
         '-H', 'Content-Type: application/json',
         '-H', 'User-Agent: Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36',
         '-H', 'Origin: https://music.youtube.com', '-H', 'Referer: https://music.youtube.com/',
         '--data', json.dumps(payload), '-w', '\n__HTTP__%{http_code}'],
        capture_output=True, text=True)
    out = p.stdout
    m = re.search(r'\n__HTTP__(\d+)$', out)
    code = int(m.group(1)) if m else 0
    raw = out[:m.start()] if m else out
    try:
        return code, json.loads(raw)
    except Exception:
        return code, {"_unparsed": raw[:500]}

def trim(obj, depth=0):
    if depth > 8:
        return '...'
    if isinstance(obj, dict):
        return {k: trim(v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, list):
        return [trim(v, depth + 1) for v in obj[:3]] + ([f'... ({len(obj)} items total)'] if len(obj) > 3 else [])
    if isinstance(obj, str) and len(obj) > 300:
        return obj[:300] + '...'
    return obj

if __name__ == '__main__':
    print('client version:', VER)

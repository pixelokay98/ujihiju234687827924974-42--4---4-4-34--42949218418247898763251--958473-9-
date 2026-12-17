"""Final player round WITH login: client matrix + audio download proof.
Cookie file via stdin only; values never printed or stored."""
import hashlib, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
VID = '7nVctvQVz0U'

data_in = sys.stdin.read()
print(f"stdin received: {len(data_in)} chars")
cookies = {}
for line in data_in.splitlines():
    if not line or line.startswith('#'):
        continue
    parts = line.split('\t')
    if len(parts) >= 7:
        cookies[parts[5]] = parts[6]
print(f"cookies parsed: {len(cookies)}; SAPISID present: {'SAPISID' in cookies}")
if 'SAPISID' not in cookies:
    sys.exit(1)
COOKIE_HDR = '; '.join(f"{k}={v}" for k, v in cookies.items())

def auth_hdr(origin):
    ts = str(int(time.time()))
    digest = hashlib.sha1(f"{ts} {cookies['SAPISID']} {origin}".encode()).hexdigest()
    return f"SAPISIDHASH {ts}_{digest}"

def player(domain, key, client, origin, name, ua=None):
    payload = {"context": {"client": dict(client, hl="en", gl="ID")},
               "videoId": VID, "racyCheckOk": True, "contentCheckOk": True,
               "playbackContext": {"contentPlaybackContext": {"vis": 0, "splay": False, "lactMilliseconds": "-1", "signatureTimestamp": 20000}}}
    url = f"https://{domain}/youtubei/v1/player?key={key}&prettyPrint=false"
    p = subprocess.run(['curl', '-s', '-m', '60', '-X', 'POST', url,
                        '-H', 'Content-Type: application/json',
                        '-H', f'User-Agent: {ua or "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"}',
                        '-H', f'Origin: {origin}', '-H', f'Referer: {origin}/',
                        '-H', f'Cookie: {COOKIE_HDR}', '-H', f'Authorization: {auth_hdr(origin)}',
                        '-H', 'X-Goog-AuthUser: 0',
                        '--data', json.dumps(payload), '-w', '\n__HTTP__%{http_code}'],
                       capture_output=True, text=True)
    out = p.stdout
    m = re.search(r'\n__HTTP__(\d+)$', out)
    code = int(m.group(1)) if m else 0
    raw = out[:m.start()] if m else out
    try:
        d = json.loads(raw)
    except Exception:
        d = {}
    ps = (d.get('playabilityStatus') or {})
    sd = d.get('streamingData') or {}
    fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
    direct = [f for f in fmts if f.get('url')]
    ciphered = [f for f in fmts if f.get('signatureCipher')]
    audio = [f for f in fmts if (f.get('mimeType') or '').startswith('audio')]
    print(f"{name}: HTTP {code} playability={ps.get('status')} reason={ps.get('reason')} formats={len(fmts)} direct={len(direct)} ciphered={len(ciphered)} audio={len(audio)}")
    if fmts:
        with open(os.path.join(ROOT, 'data', f'player_login_{name}.json'), 'w') as f:
            json.dump(d, f, indent=1)
    best = max([f for f in direct if (f.get('mimeType') or '').startswith('audio')], key=lambda f: f.get('bitrate') or 0, default=None)
    if best:
        with open(os.path.join(ROOT, 'data', 'audio_url_login.json'), 'w') as f:
            json.dump({"client": name, "itag": best.get('itag'), "mime": best.get('mimeType'),
                       "bitrate": best.get('bitrate'), "url": best['url']}, f, indent=1)
        print('  BEST DIRECT AUDIO:', best.get('itag'), best.get('mimeType'), best.get('bitrate'))
    return best

from ytm import KEY as MUSIC_KEY
best = None
best = player('music.youtube.com', MUSIC_KEY, {"clientName": "WEB_REMIX", "clientVersion": "1.20261130.07.00"}, 'https://music.youtube.com', 'WEB_REMIX') or best
best = player('www.youtube.com', MUSIC_KEY, {"clientName": "WEB", "clientVersion": "2.20240111.09.00"}, 'https://www.youtube.com', 'WEB') or best
best = player('www.youtube.com', MUSIC_KEY, {"clientName": "TVHTML5", "clientVersion": "7.20230405.08.00"}, 'https://www.youtube.com', 'TVHTML5') or best
best = player('music.youtube.com', MUSIC_KEY, {"clientName": "ANDROID_MUSIC", "clientVersion": "7.27.52", "androidSdkVersion": 30, "osName": "Android", "osVersion": "11"}, 'https://music.youtube.com', 'ANDROID_MUSIC', ua='com.google.android.apps.youtube.music/7.27.52 (Linux; U; Android 11) gzip') or best
best = player('music.youtube.com', MUSIC_KEY, {"clientName": "IOS_MUSIC", "clientVersion": "7.27.1", "deviceMake": "Apple", "deviceModel": "iPhone14,3", "osName": "iOS", "osVersion": "15.6"}, 'https://music.youtube.com', 'IOS_MUSIC') or best
print('done')

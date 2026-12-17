"""Logged-in YouTube Music audit. Cookie file arrives via stdin only;
nothing is written to disk except API responses. Never prints cookie values."""
import hashlib, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytm import trim, VER, KEY

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw_loggedin')
SMP = os.path.join(ROOT, 'data', 'samples_loggedin')
os.makedirs(RAW, exist_ok=True)
os.makedirs(SMP, exist_ok=True)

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
    print('ABORT: no SAPISID')
    sys.exit(1)

ORIGIN = 'https://music.youtube.com'
ts = str(int(time.time()))
digest = hashlib.sha1(f"{ts} {cookies['SAPISID']} {ORIGIN}".encode()).hexdigest()
AUTH = f"SAPISIDHASH {ts}_{digest}"
COOKIE_HDR = '; '.join(f"{k}={v}" for k, v in cookies.items())

def call_auth(endpoint, body):
    payload = {"context": {"client": {"clientName": "WEB_REMIX", "clientVersion": VER, "hl": "en", "gl": "ID"}}}
    payload.update(body)
    url = f"https://music.youtube.com/youtubei/v1/{endpoint}?key={KEY}&prettyPrint=false"
    p = subprocess.run(['curl', '-s', '-m', '60', '-X', 'POST', url,
                        '-H', 'Content-Type: application/json',
                        '-H', 'User-Agent: Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36',
                        '-H', f'Origin: {ORIGIN}', '-H', f'Referer: {ORIGIN}/',
                        '-H', f'Cookie: {COOKIE_HDR}',
                        '-H', f'Authorization: {AUTH}',
                        '-H', 'X-Goog-AuthUser: 0',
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

def save(name, code, data):
    with open(os.path.join(RAW, name + '.json'), 'w') as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(SMP, name + '.json'), 'w') as f:
        json.dump(trim(data), f, indent=1, ensure_ascii=False)
    print(f"{name}: HTTP {code}, {os.path.getsize(os.path.join(RAW, name + '.json'))} bytes")

# account menu (logged in)
code, d = call_auth('account/account_menu', {})
save('account_menu', code, d)
texts = re.findall(r'"text":\s*"([^"]{2,60})"', json.dumps(d))
print('account menu texts:', texts[:12])

# library landing
code, d = call_auth('browse', {"browseId": "FEmusic_library_landing"})
save('library_landing', code, d)
lib_ids = sorted(set(re.findall(r'"browseId":\s*"(FE[\w-]+|VL[\w-]+)"', json.dumps(d))))
print('library sub-ids:', lib_ids[:15])

# history
code, d = call_auth('browse', {"browseId": "FEmusic_history"})
save('history', code, d)

# liked songs playlist (VLLM) + library songs if present
for bid, name in [('VLLM', 'liked_songs'), ('FEmusic_library_songs', 'library_songs'),
                  ('FEmusic_library_albums', 'library_albums'), ('FEmusic_library_artists', 'library_artists')]:
    code, d = call_auth('browse', {"browseId": bid})
    save(name, code, d)

# player retest with login
VID = '7nVctvQVz0U'
code, d = call_auth('player', {"videoId": VID,
                               "playbackContext": {"contentPlaybackContext": {"vis": 0, "splay": False, "lactMilliseconds": "-1", "signatureTimestamp": 20000}},
                               "racyCheckOk": True, "contentCheckOk": True})
save('player_login', code, d)
ps = (d.get('playabilityStatus') or {})
sd = d.get('streamingData') or {}
fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
direct = [f for f in fmts if f.get('url')]
ciphered = [f for f in fmts if f.get('signatureCipher')]
audio = [f for f in fmts if (f.get('mimeType') or '').startswith('audio')]
print(f"player_login: playability={ps.get('status')} reason={ps.get('reason')} formats={len(fmts)} direct={len(direct)} ciphered={len(ciphered)} audio={len(audio)}")
with open(os.path.join(ROOT, 'data', 'player_login_formats.json'), 'w') as f:
    json.dump({"playability": ps, "n_formats": len(fmts), "n_direct": len(direct), "n_ciphered": len(ciphered),
               "audio": [{"itag": f.get('itag'), "mime": f.get('mimeType'), "bitrate": f.get('bitrate'),
                          "has_url": bool(f.get('url')), "has_cipher": bool(f.get('signatureCipher'))} for f in audio]}, f, indent=1)
best = max([f for f in direct if (f.get('mimeType') or '').startswith('audio')], key=lambda f: f.get('bitrate') or 0, default=None)
if best:
    with open(os.path.join(ROOT, 'data', 'audio_url_login.json'), 'w') as f:
        json.dump({"itag": best.get('itag'), "mime": best.get('mimeType'), "bitrate": best.get('bitrate'), "url": best['url']}, f, indent=1)
    print('best direct audio:', best.get('itag'), best.get('mimeType'), best.get('bitrate'))

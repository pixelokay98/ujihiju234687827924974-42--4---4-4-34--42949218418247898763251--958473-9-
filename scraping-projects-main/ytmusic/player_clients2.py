"""Player attempts round 2: android key/UA, embedded-player clients."""
import json, subprocess

VID = '7nVctvQVz0U'
ANDROID_KEY = 'AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8'  # public key embedded in the Android app

def raw_post(url, payload, ua, extra_headers=None):
    headers = ['-H', 'Content-Type: application/json', '-H', f'User-Agent: {ua}']
    for h in (extra_headers or []):
        headers += ['-H', h]
    p = subprocess.run(['curl', '-s', '-m', '60', '-X', 'POST', url, *headers,
                        '--data', json.dumps(payload), '-w', '\n__HTTP__%{http_code}'],
                       capture_output=True, text=True)
    out = p.stdout
    code = int(out.rsplit('__HTTP__', 1)[1]) if '__HTTP__' in out else 0
    body = out.rsplit('\n__HTTP__', 1)[0]
    try:
        return code, json.loads(body)
    except Exception:
        return code, {'_raw': body[:300]}

def report(name, code, d):
    ps = (d.get('playabilityStatus') or {})
    sd = d.get('streamingData') or {}
    fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
    direct = [f for f in fmts if f.get('url')]
    ciphered = [f for f in fmts if f.get('signatureCipher')]
    audio = [f for f in fmts if (f.get('mimeType') or '').startswith('audio')]
    print(f"{name}: HTTP {code} playability={ps.get('status')} reason={ps.get('reason')} formats={len(fmts)} direct={len(direct)} ciphered={len(ciphered)} audio={len(audio)}")
    if fmts:
        with open(f'/home/hatch/workspace/ytmusic-scraper/data/player_{name}.json', 'w') as f:
            json.dump(d, f, indent=1)
    return direct, audio

# (a) ANDROID with the Android app key + app UA
payload = {"context": {"client": {"clientName": "ANDROID", "clientVersion": "19.09.37",
                                  "androidSdkVersion": 30, "osName": "Android", "osVersion": "11", "hl": "en", "gl": "US"}},
           "videoId": VID, "racyCheckOk": True, "contentCheckOk": True}
code, d = raw_post(f'https://www.youtube.com/youtubei/v1/player?key={ANDROID_KEY}&prettyPrint=false',
                   payload, 'com.google.android.youtube/19.09.37 (Linux; U; Android 11) gzip')
report('ANDROID_appkey', code, d)

# (b) WEB_EMBEDDED_PLAYER via music key
import re
html = open('/tmp/ytm_home.html', encoding='utf-8', errors='ignore').read()
WEBKEY = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html).group(1)
payload = {"context": {"client": {"clientName": "WEB_EMBEDDED_PLAYER", "clientVersion": "1.20240111.01.00", "hl": "en", "gl": "US"},
                       "thirdParty": {"embedUrl": "https://www.youtube.com/"}},
           "videoId": VID, "playbackContext": {"contentPlaybackContext": {"signatureTimestamp": 20000}},
           "racyCheckOk": True, "contentCheckOk": True}
code, d = raw_post(f'https://music.youtube.com/youtubei/v1/player?key={WEBKEY}&prettyPrint=false',
                   payload, 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36',
                   ['Origin: https://music.youtube.com', 'Referer: https://music.youtube.com/'])
direct, audio = report('WEB_EMBEDDED', code, d)

# (c) TVHTML5_SIMPLY_EMBEDDED_PLAYER
payload = {"context": {"client": {"clientName": "TVHTML5_SIMPLY_EMBEDDED_PLAYER", "clientVersion": "2.0", "hl": "en", "gl": "US"},
                       "thirdParty": {"embedUrl": "https://www.youtube.com/"}},
           "videoId": VID, "playbackContext": {"contentPlaybackContext": {"signatureTimestamp": 20000}},
           "racyCheckOk": True, "contentCheckOk": True}
code, d = raw_post(f'https://www.youtube.com/youtubei/v1/player?key={WEBKEY}&prettyPrint=false',
                   payload, 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36')
report('TV_EMBEDDED', code, d)

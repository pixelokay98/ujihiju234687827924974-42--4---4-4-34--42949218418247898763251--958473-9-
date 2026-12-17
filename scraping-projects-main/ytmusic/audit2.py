"""Audit round 2 (anonymous): embedded player responses in page HTML,
attestation challenge, more client contexts, other videos."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytm import call, KEY, VER

ROOT = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
VIDS = {'audited_song': '7nVctvQVz0U', 'big_buck_bunny_trailer': 'aqz-KE-bpKQ'}

def fetch(url):
    p = subprocess.run(['curl', '-s', '-m', '60', url, '-A', UA,
                        '-H', 'Accept-Language: en-US,en;q=0.9',
                        '-H', 'Referer: https://music.youtube.com/'],
                       capture_output=True, text=True)
    return p.stdout

def probe_html(name, html):
    print(f"{name}: page {len(html)} bytes")
    m = re.search(r'ytInitialPlayerResponse\s*=\s*(\{.+?\});</script>', html, re.S) or \
        re.search(r'"playabilityStatus":\{"status":"([A-Z_]+)"', html)
    if not html:
        print('  empty page')
        return
    ps = re.search(r'"playabilityStatus":\{"status":"([A-Z_]+)"(?:,"reason":"([^"]*)")?', html)
    if ps:
        print(f"  embedded playability: {ps.group(1)} {ps.group(2) or ''}")
    print(f"  has streamingData: {'streamingData' in html}; has signatureCipher: {'signatureCipher' in html}; has direct googlevideo url: {'googlevideo.com/videoplayback' in html}")

for label, vid in VIDS.items():
    probe_html(f'music watch page [{label}]', fetch(f'https://music.youtube.com/watch?v={vid}'))
    probe_html(f'youtube embed page [{label}]', fetch(f'https://www.youtube.com/embed/{vid}'))

# attestation challenge (the poToken/BotGuard gate itself)
code, d = call('attestation', {"challenge": "dummy", "engagementType": "ENGAGEMENT_TYPE_UNDEFINED"})
print(f"attestation: HTTP {code}, keys: {list(d.keys())[:6]}")
with open(os.path.join(ROOT, 'data', 'attestation.json'), 'w') as f:
    json.dump(d, f, indent=1)

# more client contexts for player
EXTRA = {
    'ANDROID_VR': {"clientName": "ANDROID_VR", "clientVersion": "1.60.19", "deviceMake": "Oculus", "deviceModel": "Quest 3", "osName": "Android", "osVersion": "12L"},
    'VISIONOS': {"clientName": "VISIONOS", "clientVersion": "1.02", "deviceMake": "Apple", "deviceModel": "RealityDevice14,1", "osName": "visionOS", "osVersion": "1.2"},
    'WEB_REMIX_fresh_sts': None,  # handled below with a realistic signatureTimestamp
}
for name, client in EXTRA.items():
    if client is None:
        continue
    code, d = call('player', {"videoId": VIDS['audited_song'], "racyCheckOk": True, "contentCheckOk": True}, client=client)
    ps = (d.get('playabilityStatus') or {})
    sd = d.get('streamingData') or {}
    fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
    print(f"{name}: HTTP {code} playability={ps.get('status')} reason={ps.get('reason')} formats={len(fmts)}")

# second video via the standard WEB_REMIX path (rule out per-video restriction)
code, d = call('player', {"videoId": VIDS['big_buck_bunny_trailer'], "racyCheckOk": True, "contentCheckOk": True})
ps = (d.get('playabilityStatus') or {})
sd = d.get('streamingData') or {}
fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
print(f"WEB_REMIX other video: HTTP {code} playability={ps.get('status')} reason={ps.get('reason')} formats={len(fmts)}")

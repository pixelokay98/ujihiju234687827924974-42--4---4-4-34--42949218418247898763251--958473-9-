"""Test player endpoint across Innertube client contexts (anonymous)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytm import call

VID = '7nVctvQVz0U'
CLIENTS = {
    'ANDROID_MUSIC': {"clientName": "ANDROID_MUSIC", "clientVersion": "5.26.1", "androidSdkVersion": 30, "osName": "Android", "osVersion": "11"},
    'IOS_MUSIC': {"clientName": "IOS_MUSIC", "clientVersion": "5.26.1", "deviceMake": "Apple", "deviceModel": "iPhone14,3", "osName": "iOS", "osVersion": "15.6"},
    'ANDROID': {"clientName": "ANDROID", "clientVersion": "19.09.37", "androidSdkVersion": 30, "osName": "Android", "osVersion": "11"},
    'TVHTML5': {"clientName": "TVHTML5", "clientVersion": "7.20230405.08.00"},
    'WEB': {"clientName": "WEB", "clientVersion": "2.20240111.09.00"},
}
for name, client in CLIENTS.items():
    code, d = call('player', {"videoId": VID, "racyCheckOk": True, "contentCheckOk": True}, client=client)
    ps = (d.get('playabilityStatus') or {}).get('status')
    sd = d.get('streamingData') or {}
    fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
    direct = [f for f in fmts if f.get('url')]
    ciphered = [f for f in fmts if f.get('signatureCipher')]
    audio = [f for f in fmts if (f.get('mimeType') or '').startswith('audio')]
    print(f"{name}: HTTP {code} playability={ps} formats={len(fmts)} direct={len(direct)} ciphered={len(ciphered)} audio={len(audio)}")
    if direct:
        with open(f'/home/hatch/workspace/ytmusic-scraper/data/player_{name}.json', 'w') as f:
            json.dump(d, f, indent=1)
        best = max([f for f in direct if (f.get('mimeType') or '').startswith('audio')], key=lambda f: f.get('bitrate') or 0, default=None)
        if best:
            with open('/home/hatch/workspace/ytmusic-scraper/data/audio_url.json', 'w') as f:
                json.dump({"client": name, "itag": best.get('itag'), "mime": best.get('mimeType'),
                           "bitrate": best.get('bitrate'), "url": best['url']}, f, indent=1)
            print('  best direct audio:', best.get('itag'), best.get('mimeType'), best.get('bitrate'))

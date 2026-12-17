"""YouTube Music feature audit: one real sample per feature (anonymous)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytm import call, trim

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw')
SMP = os.path.join(ROOT, 'data', 'samples')
os.makedirs(RAW, exist_ok=True)
os.makedirs(SMP, exist_ok=True)

results = {}

def save(name, code, data):
    with open(os.path.join(RAW, name + '.json'), 'w') as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(SMP, name + '.json'), 'w') as f:
        json.dump(trim(data), f, indent=1, ensure_ascii=False)
    size = os.path.getsize(os.path.join(RAW, name + '.json'))
    results[name] = (code, size)
    print(f"{name}: HTTP {code}, {size} bytes")

# --- search family ---
code, d = call('search', {"query": "Taylor Swift Love Story"})
save('search_all', code, d)
raw = json.dumps(d)
song_vid = None
m = re.search(r'"musicResponsiveListItemRenderer".*?"videoId":"([\w-]{11})"', raw, re.S)
if m: song_vid = m.group(1)
if not song_vid:
    m = re.search(r'"videoId":"([\w-]{11})"', raw)
    song_vid = m.group(1) if m else None
print('song videoId:', song_vid)

FILTERS = {
    'search_songs':   'EgWKAQIIAWoKEAoQAxAEEAUQCg%3D%3D',
    'search_albums':  'EgWKAQIYAWoKEAoQAxAEEAUQCg%3D%3D',
    'search_artists': 'EgWKAQIgAWoKEAoQAxAEEAUQCg%3D%3D',
    'search_videos':  'EgWKAQIQAWoKEAoQAxAEEAUQCg%3D%3D',
}
for name, params in FILTERS.items():
    code, d = call('search', {"query": "Taylor Swift", "params": params})
    save(name, code, d)

# search suggestions
code, d = call('music/get_search_suggestions', {"input": "taylor sw"})
save('search_suggestions', code, d)

# --- browse: fixed pages ---
for name, bid in [('browse_home', 'FEmusic_home'),
                  ('browse_explore', 'FEmusic_explore'),
                  ('browse_charts', 'FEmusic_charts'),
                  ('browse_new_releases', 'FEmusic_new_releases'),
                  ('browse_moods_genres', 'FEmusic_moods_and_genres'),
                  ('browse_podcasts', 'FEmusic_podcasts'),
                  ('browse_library_anon', 'FEmusic_library_landing')]:
    code, d = call('browse', {"browseId": bid})
    save(name, code, d)

# --- entity pages chained from search results ---
m = re.search(r'"browseId":"(MPREb_[\w-]+)"', raw)
if m:
    code, d = call('browse', {"browseId": m.group(1)})
    save('browse_album', code, d)
    print('album browseId:', m.group(1))
m = re.search(r'"browseId":"(UC[\w-]{20,})"', raw)
if m:
    code, d = call('browse', {"browseId": m.group(1)})
    save('browse_artist', code, d)
    print('artist browseId:', m.group(1))
m = re.search(r'"browseId":"(VL(?:PL|RD)[\w-]+)"', raw)
if m:
    code, d = call('browse', {"browseId": m.group(1)})
    save('browse_playlist', code, d)
    print('playlist browseId:', m.group(1))

# --- player + next + lyrics ---
if song_vid:
    code, d = call('player', {"videoId": song_vid,
                              "playbackContext": {"contentPlaybackContext": {"vis": 0, "splay": False, "lactMilliseconds": "-1", "signatureTimestamp": 20000}},
                              "racyCheckOk": True, "contentCheckOk": True})
    save('player', code, d)
    sd = d.get('streamingData') or {}
    fmts = (sd.get('formats') or []) + (sd.get('adaptiveFormats') or [])
    direct = [f for f in fmts if f.get('url')]
    ciphered = [f for f in fmts if f.get('signatureCipher')]
    audio = [f for f in fmts if (f.get('mimeType') or '').startswith('audio')]
    print(f"player: {len(fmts)} formats, {len(direct)} direct-url, {len(ciphered)} ciphered, {len(audio)} audio")
    with open(os.path.join(ROOT, 'data', 'player_formats.json'), 'w') as f:
        json.dump({"playability": d.get('playabilityStatus'), "n_formats": len(fmts),
                   "n_direct": len(direct), "n_ciphered": len(ciphered),
                   "audio": [{"itag": f.get('itag'), "mime": f.get('mimeType'), "bitrate": f.get('bitrate'),
                              "has_url": bool(f.get('url')), "has_cipher": bool(f.get('signatureCipher'))} for f in audio]}, f, indent=1)

    code, d = call('next', {"videoId": song_vid, "playlistId": "RDAMVM" + song_vid,
                            "isAudioOnly": True, "tunerSettingValue": "AUTOMIX_SETTING_NORMAL"})
    save('next_radio', code, d)
    m = re.search(r'"browseId":"(MPLYt_[\w-]+)"', json.dumps(d))
    if not m:
        m = re.search(r'(MPLYt_[\w-]{10,})', json.dumps(d))
    if m:
        code, d2 = call('browse', {"browseId": m.group(1)})
        save('browse_lyrics', code, d2)
        print('lyrics browseId:', m.group(1))
    else:
        print('lyrics browseId not found in next response')

    code, d = call('next', {"videoId": song_vid})
    save('next_upnext', code, d)

# --- account surface (anonymous, expected gated) ---
code, d = call('account/account_menu', {})
save('account_menu_anon', code, d)

print()
for k, (c, s) in results.items():
    print(f"{k}: HTTP {c}, {s} bytes")

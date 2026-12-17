"""Chained part of the audit: entity pages, player, next/radio, lyrics."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ytm import call, trim

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw')
SMP = os.path.join(ROOT, 'data', 'samples')

def save(name, code, data):
    with open(os.path.join(RAW, name + '.json'), 'w') as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(SMP, name + '.json'), 'w') as f:
        json.dump(trim(data), f, indent=1, ensure_ascii=False)
    print(f"{name}: HTTP {code}, {os.path.getsize(os.path.join(RAW, name + '.json'))} bytes")

songs = open(os.path.join(RAW, 'search_songs.json')).read()
albums = open(os.path.join(RAW, 'search_albums.json')).read()
artists = open(os.path.join(RAW, 'search_artists.json')).read()
search_all = open(os.path.join(RAW, 'search_all.json')).read()

vid = re.search(r'"videoId":\s*"([\w-]{11})"', songs)
song_vid = vid.group(1) if vid else None
print('song videoId:', song_vid)

m = re.search(r'"browseId":\s*"(MPREb_[\w-]+)"', albums)
if m:
    save('browse_album', *call('browse', {"browseId": m.group(1)}))
    print('album:', m.group(1))
m = re.search(r'"browseId":\s*"(UC[\w-]{20,})"', artists)
if m:
    save('browse_artist', *call('browse', {"browseId": m.group(1)}))
    print('artist:', m.group(1))
m = re.search(r'"browseId":\s*"(VL(?:PL|RD)[\w-]+)"', search_all)
if m:
    save('browse_playlist', *call('browse', {"browseId": m.group(1)}))
    print('playlist:', m.group(1))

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
    print(f"player: {len(fmts)} formats, {len(direct)} direct, {len(ciphered)} ciphered, {len(audio)} audio")
    with open(os.path.join(ROOT, 'data', 'player_formats.json'), 'w') as f:
        json.dump({"playability": d.get('playabilityStatus'), "n_formats": len(fmts),
                   "n_direct": len(direct), "n_ciphered": len(ciphered),
                   "audio": [{"itag": f.get('itag'), "mime": f.get('mimeType'), "bitrate": f.get('bitrate'),
                              "has_url": bool(f.get('url')), "has_cipher": bool(f.get('signatureCipher'))} for f in audio]}, f, indent=1)
    if direct:
        best_audio = max([f for f in direct if (f.get('mimeType') or '').startswith('audio')],
                         key=lambda f: f.get('bitrate') or 0, default=None)
        if best_audio:
            with open(os.path.join(ROOT, 'data', 'audio_url.json'), 'w') as f:
                json.dump({"itag": best_audio.get('itag'), "mime": best_audio.get('mimeType'),
                           "bitrate": best_audio.get('bitrate'), "url": best_audio['url']}, f, indent=1)
            print('best direct audio itag:', best_audio.get('itag'), best_audio.get('mimeType'))

    code, d = call('next', {"videoId": song_vid, "playlistId": "RDAMVM" + song_vid,
                            "isAudioOnly": True, "tunerSettingValue": "AUTOMIX_SETTING_NORMAL"})
    save('next_radio', code, d)
    m = re.search(r'(MPLYt_[\w-]{10,})', json.dumps(d))
    if m:
        save('browse_lyrics', *call('browse', {"browseId": m.group(1)}))
        print('lyrics:', m.group(1))
    else:
        print('lyrics browseId not found in next response')

    code, d = call('next', {"videoId": song_vid})
    save('next_upnext', code, d)

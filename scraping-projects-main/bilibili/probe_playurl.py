#!/usr/bin/env python3
"""Probe: bisakah stream Bilibili diputar dari lingkungan ini?
Uji /x/player/playurl (DASH + durl), unsigned & WBI, lalu unduh potongan
byte pertama dari URL media yang dikembalikan (bukti byte benar-benar
mengalir dari CDN bilivideo).
"""
import json
import sys
import urllib.request
import urllib.error

sys.path.insert(0, '/home/hatch/workspace/bilibili-scraper')
from wbi import WbiSigner  # noqa: E402

API = 'https://api.bilibili.com'
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                   '(KHTML, like Gecko) Chrome/131.0 Safari/537.36',
     'Referer': 'https://www.bilibili.com/'}


def get_json(url, params=None):
    if params:
        from urllib.parse import urlencode
        url = url + '?' + urlencode(params)
    req = urllib.request.Request(url, headers=H)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read(400)
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {'_raw': repr(body[:200])}


def fetch_bytes(url, n=2048):
    h = dict(H)
    h['Range'] = f'bytes=0-{n - 1}'
    req = urllib.request.Request(url, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read(n)
            return r.status, r.headers.get('Content-Type'), len(data), data[:16]
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Content-Type') if e.headers else None, 0, b''
    except Exception as e:
        return f'ERR {type(e).__name__}', str(e)[:80], 0, b''


def try_playurl(label, params, signer=None):
    if signer:
        params = signer.sign(params)
    status, d = get_json(API + '/x/player/playurl', params)
    code = d.get('code')
    data = d.get('data') or {}
    print(f'== {label}: HTTP {status} code={code} msg={d.get("message")}')
    if code != 0:
        return False
    if data.get('dash'):
        dash = data['dash']
        v = dash['video'][0]
        a = (dash.get('audio') or [{}])[0]
        print(f'   DASH: durasi {dash.get("duration")}s, video id={v.get("id")} '
              f'{v.get("width")}x{v.get("height")} codecs={v.get("codecs")}')
        print(f'   audio id={a.get("id")} codecs={a.get("codecs")}')
        for kind, item in (('video', v), ('audio', a)):
            url = item.get('baseUrl') or item.get('base_url')
            if url:
                st, ct, n, head = fetch_bytes(url)
                print(f'   byte {kind}: HTTP {st} ct={ct} terbaca={n}B head={head!r}')
        return True
    if data.get('durl'):
        u = data['durl'][0]
        print(f'   DURL: {u.get("length")}ms, {u.get("size")}B, url host={u["url"].split("/")[2]}')
        st, ct, n, head = fetch_bytes(u['url'])
        print(f'   byte durl: HTTP {st} ct={ct} terbaca={n}B head={head!r}')
        return True
    print('   data keys:', list(data.keys()))
    return False


def main():
    bvid, cid = 'BV1saktzVEHi', 44178014881  # pasangan terbukti dari pagelist audit
    ok = try_playurl('playurl DASH unsigned',
                     {'bvid': bvid, 'cid': cid, 'fnval': 80, 'qn': 80, 'fourk': 1})
    if not ok:
        signer = WbiSigner()
        try_playurl('playurl DASH WBI-signed',
                    {'bvid': bvid, 'cid': cid, 'fnval': 80, 'qn': 80, 'fourk': 1}, signer)
    try_playurl('playurl DURL (mp4) unsigned',
                {'bvid': bvid, 'cid': cid, 'fnval': 0, 'qn': 64})


if __name__ == '__main__':
    main()

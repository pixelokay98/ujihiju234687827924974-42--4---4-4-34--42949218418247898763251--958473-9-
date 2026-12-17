#!/usr/bin/env python3
"""Probe awal WP REST cosplaytele.com: types + total posts via header."""
import json
import time
import urllib.request

BASE = 'https://cosplaytele.com'
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 '
        'Chrome/120 Mobile Safari/537.36'}


def get(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, dict(r.headers), r.read()


st, hd, body = get('/wp-json/wp/v2/types')
types = json.loads(body)
print('types status', st)
for slug, t in types.items():
    print(' type:', slug, '| name:', t.get('name'),
          '| rest_base:', t.get('rest_base'),
          '| hierarchical:', t.get('hierarchical'))
time.sleep(1)

st, hd, body = get('/wp-json/wp/v2/posts?per_page=1')
print('posts status', st, 'X-WP-Total:', hd.get('X-WP-Total'),
      'X-WP-TotalPages:', hd.get('X-WP-TotalPages'))
posts = json.loads(body)
if posts:
    p = posts[0]
    print('post keys:', sorted(p.keys()))
    print('contoh slug:', p.get('slug'), '| link:', p.get('link'))
time.sleep(1)

for tax in ('categories', 'tags'):
    st, hd, body = get(f'/wp-json/wp/v2/{tax}?per_page=1')
    print(tax, 'status', st, 'X-WP-Total:', hd.get('X-WP-Total'))
    time.sleep(1)

st, hd, body = get('/wp-json/wp/v2/media?per_page=1')
print('media status', st, 'X-WP-Total:', hd.get('X-WP-Total'))
time.sleep(1)

st, hd, body = get('/wp-json/wp/v2/pages?per_page=1')
print('pages status', st, 'X-WP-Total:', hd.get('X-WP-Total'))
time.sleep(1)

st, hd, body = get('/wp-json/wp/v2/users?per_page=1')
print('users status', st, 'X-WP-Total:', hd.get('X-WP-Total'))

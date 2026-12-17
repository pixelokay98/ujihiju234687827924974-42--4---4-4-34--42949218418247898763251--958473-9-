#!/usr/bin/env python3
"""Probe 3: pola unduhan lengkap, taksonomi, media, wpp, feed, telegram."""
import json
import re
import time
import urllib.request

BASE = 'https://cosplaytele.com'
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 '
        'Chrome/120 Mobile Safari/537.36'}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.headers, r.read()


# 1. Semua href unik di konten demon-sister
p = json.load(open('/home/hatch/workspace/cosplaytele-scraper/data/raw/'
                   'post_demon_sister.json'))[0]
content = p['content']['rendered']
hrefs = sorted(set(re.findall(r'href="([^"]+)"', content)))
print('href unik di konten post:', len(hrefs))
for h in hrefs:
    if 'cosplaytele.com/wp-content' not in h:
        print('  ', h[:180])

# 2. Kategori + tag post tsb
st, hd, body = get(BASE + '/wp-json/wp/v2/categories?include=400,193,1023')
for c in json.loads(body):
    print('kategori:', c['id'], c['slug'], '|', c['name'], '| count:',
          c['count'], '| parent:', c['parent'], '| tax:', c['taxonomy'])
time.sleep(1)
st, hd, body = get(BASE + '/wp-json/wp/v2/tags?include=672')
for t in json.loads(body):
    print('tag:', t['id'], t['slug'], '|', t['name'], '| count:', t['count'])
time.sleep(1)

# 3. Daftar taksonomi
st, hd, body = get(BASE + '/wp-json/wp/v2/taxonomies')
for slug, t in json.loads(body).items():
    print('taksonomi:', slug, '|', t.get('name'), '| types:',
          t.get('types'), '| rest_base:', t.get('rest_base'))
time.sleep(1)

# 4. Media featured
st, hd, body = get(BASE + '/wp-json/wp/v2/media/536001')
m = json.loads(body)
print('media 536001:', m.get('media_type'), m.get('mime_type'),
      '| source:', m.get('source_url'))
print('  sizes:', list(m.get('media_details', {}).get('sizes', {}).keys()))
time.sleep(1)

# 5. Popular posts v1
try:
    st, hd, body = get(BASE + '/wp-json/wordpress-popular-posts/v1/popular-posts')
    print('wpp v1 popular-posts HTTP', st, 'bytes:', len(body))
except Exception as e:
    print('wpp v1 popular-posts:', e)
time.sleep(1)

# 6. Feed RSS
req = urllib.request.Request(BASE + '/feed/', headers=UA)
with urllib.request.urlopen(req, timeout=90) as r:
    data = r.read(400000).decode('utf-8', 'replace')
print('feed items (dalam 400KB pertama):', data.count('<item>'),
      '| channel title:', re.findall(r'<title>([^<]*)</title>', data)[:1])
time.sleep(1)

# 7. Yoast get_head untuk URL post
try:
    st, hd, body = get(BASE + '/wp-json/yoast/v1/get_head?url='
                       'https://cosplaytele.com/demon-sister/')
    print('yoast get_head (post) HTTP', st, 'bytes:', len(body))
except Exception as e:
    print('yoast get_head (post):', e)
time.sleep(1)

# 8. Telegram paginasi + halaman info
st, hd, body = get('https://t.me/s/cosplaytele2?before=9542')
h = body.decode('utf-8', 'replace')
ids = sorted(set(int(x) for x in
                 re.findall(r'data-post="cosplaytele2/(\d+)"', h)))
print('t.me/s?before=9542 HTTP', st, '| id post di halaman:',
      (min(ids), max(ids)) if ids else None, '| jumlah wrap:',
      h.count('tgme_widget_message_wrap'))
time.sleep(1)
try:
    st, hd, body = get('https://t.me/cosplaytele2')
    h = body.decode('utf-8', 'replace')
    m2 = re.search(r'counter_value">([^<]+)</span> '
                   r'<span class="counter_type">subscribers', h)
    print('t.me/cosplaytele2 HTTP', st, '| subscribers:',
          m2.group(1) if m2 else '?')
except Exception as e:
    print('t.me/cosplaytele2:', e)

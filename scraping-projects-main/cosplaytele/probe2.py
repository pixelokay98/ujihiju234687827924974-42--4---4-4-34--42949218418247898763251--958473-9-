#!/usr/bin/env python3
"""Probe lanjutan: total taksonomi/media/dll + pola tautan unduh di post."""
import json
import re
import time
import urllib.request

BASE = 'https://cosplaytele.com'
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 '
        'Chrome/120 Mobile Safari/537.36'}
RAW = '/home/hatch/workspace/cosplaytele-scraper/data/raw'


def get(path, base=BASE):
    req = urllib.request.Request(base + path, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.headers, r.read()


def total_of(path):
    st, hd, body = get(path)
    return st, hd.get('x-wp-total'), hd.get('x-wp-totalpages'), body


for ep in ('categories', 'tags', 'media', 'pages', 'users', 'comments'):
    st, tot, pages, _ = total_of(f'/wp-json/wp/v2/{ep}?per_page=1')
    print(f'{ep}: HTTP {st} total={tot} pages={pages}')
    time.sleep(1)

# Detail satu post: demon-sister (post terbaru saat audit)
st, hd, body = get('/wp-json/wp/v2/posts?slug=demon-sister')
posts = json.loads(body)
p = posts[0]
open(f'{RAW}/post_demon_sister.json', 'wb').write(body)
print('post id:', p['id'], '| title:', p['title']['rendered'][:80])
print('categories:', p['categories'], '| tags:', p['tags'],
      '| featured_media:', p['featured_media'], '| author:', p['author'])
content = p['content']['rendered']
hosts = sorted(set(re.findall(r'https?://([^/"]+)', content)))
print('host di content:', hosts)
for pat in ('pixeldrain', 'mega', 'terabox', 'drive.google', 'mediafire',
            'gofile', 'filemoon', 'dood', 'streamtape', 'krakenfiles',
            'upload.ee', 'rapidgator', '1fichier', 'workupload'):
    hits = [u for u in re.findall(r'href="([^"]+)"', content) if pat in u]
    if hits:
        print(' unduh', pat, ':', hits[:3])
imgs = re.findall(r'<img[^>]+src="([^"]+)"', content)
print('img di content:', len(imgs))
for i in imgs[:3]:
    print('  ', i[:150])
time.sleep(1)

# Search endpoint
st, hd, body = get('/wp-json/wp/v2/search?search=Arlecchino&per_page=3')
print('search HTTP', st, 'total:', hd.get('x-wp-total'),
      'hasil:', len(json.loads(body)))
time.sleep(1)

# Yoast head
st, hd, body = get('/wp-json/yoast/v1/get_head?url=https://cosplaytele.com/')
print('yoast get_head HTTP', st, 'bytes:', len(body))
time.sleep(1)

# Popular posts plugin
try:
    st, hd, body = get('/wp-json/wordpress-popular-posts/v1/popular-posts')
    print('wpp popular-posts HTTP', st, 'bytes:', len(body))
except Exception as e:
    print('wpp popular-posts gagal:', e)
time.sleep(1)

# Feed RSS (ambil sebagian)
req = urllib.request.Request(BASE + '/feed/', headers=UA)
with urllib.request.urlopen(req, timeout=60) as r:
    print('feed HTTP', r.status, r.headers.get('Content-Type'))
    head = r.read(3000).decode('utf-8', 'replace')
print('feed judul:', re.findall(r'<title>([^<]*)</title>', head)[:2])
print('feed item count di 3KB pertama:', head.count('<item>'))

#!/usr/bin/env python3
"""Ambil sampel live cosplaytele.com + kanal Telegram ke data/samples/.
Sampel disimpan apa adanya (aturan sampel baru): wrapper
{request, status, headers(relevan), body}."""
import json
import os
import re
import time
import urllib.request

BASE = 'https://cosplaytele.com'
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 '
        'Chrome/120 Mobile Safari/537.36'}
OUT = '/home/hatch/workspace/cosplaytele-scraper/data/samples'
RAW = '/home/hatch/workspace/cosplaytele-scraper/data/raw'
os.makedirs(OUT, exist_ok=True)
KEEP = ('x-wp-total', 'x-wp-totalpages', 'content-type', 'link')


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.headers, r.read()


def save_json(name, request, status, headers, body):
    hd = {k: headers.get(k) for k in KEEP if headers.get(k) is not None}
    doc = {'request': request, 'status': status, 'headers': hd,
           'body': json.loads(body)}
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(json.dumps(doc, ensure_ascii=False, indent=1) + '\n')
    print(name, status, os.path.getsize(os.path.join(OUT, name)))


def fetch(name, path):
    st, hd, body = get(BASE + path)
    save_json(name, f'GET {path}', st, hd, body)
    time.sleep(1)
    return body


fetch('wp_rest_index.json', '/wp-json/')
fetch('posts_list.json', '/wp-json/wp/v2/posts?per_page=5')
fetch('posts_search.json',
      '/wp-json/wp/v2/search?search=Arlecchino&per_page=5')
fetch('categories_list.json',
      '/wp-json/wp/v2/categories?per_page=5&orderby=count&order=desc')
fetch('category_by_id.json', '/wp-json/wp/v2/categories/1023')
fetch('tags_list.json',
      '/wp-json/wp/v2/tags?per_page=5&orderby=count&order=desc')
fetch('media_list.json', '/wp-json/wp/v2/media?per_page=3')
fetch('media_by_id.json', '/wp-json/wp/v2/media/536001')
fetch('pages_list.json', '/wp-json/wp/v2/pages?per_page=10')
fetch('users_list.json', '/wp-json/wp/v2/users?per_page=10')

# Post detail: pakai respons yang sudah terverifikasi di raw (slug sama)
raw = open(os.path.join(RAW, 'post_demon_sister.json'), 'rb').read()
doc = {'request': 'GET /wp-json/wp/v2/posts?slug=demon-sister',
       'status': 200, 'headers': {}, 'body': json.loads(raw)}
with open(os.path.join(OUT, 'post_detail.json'), 'w', encoding='utf-8') as f:
    f.write(json.dumps(doc, ensure_ascii=False, indent=1) + '\n')
print('post_detail.json 200', os.path.getsize(
    os.path.join(OUT, 'post_detail.json')))

# Popular posts (coba batasi via limit; bila diabaikan simpan apa adanya)
try:
    st, hd, body = get(BASE + '/wp-json/wordpress-popular-posts/v1/'
                       'popular-posts?limit=5')
    save_json('popular_posts.json',
              'GET /wp-json/wordpress-popular-posts/v1/popular-posts'
              '?limit=5', st, hd, body)
except Exception as e:
    print('popular_posts gagal:', e)
time.sleep(1)

# oEmbed
try:
    st, hd, body = get(BASE + '/wp-json/oembed/1.0/embed?url='
                       'https://cosplaytele.com/demon-sister/')
    save_json('oembed_post.json',
              'GET /wp-json/oembed/1.0/embed?url='
              'https://cosplaytele.com/demon-sister/', st, hd, body)
except Exception as e:
    print('oembed:', e)
time.sleep(1)

# Feed RSS apa adanya (XML)
st, hd, body = get(BASE + '/feed/')
with open(os.path.join(OUT, 'feed_rss.xml'), 'wb') as f:
    f.write(body)
print('feed_rss.xml', st, len(body))
time.sleep(1)

# Sitemap index apa adanya (XML) — bukti jalur hitung kedua
st, hd, body = get(BASE + '/sitemap_index.xml')
with open(os.path.join(OUT, 'sitemap_index.xml'), 'wb') as f:
    f.write(body)
print('sitemap_index.xml', st, len(body))
time.sleep(1)

# Telegram: ekstraksi terstruktur dari pratinjau publik (HTML mentah di raw)
h = open(os.path.join(RAW, 'tg_preview.html'), encoding='utf-8').read()
sub = re.search(r'counter_value">([^<]+)</span> '
                r'<span class="counter_type">subscribers', h)
posts = []
for m in re.finditer(
        r'data-post="cosplaytele2/(\d+)".*?'
        r'tgme_widget_message_text[^>]*>(.*?)</div>\s*</div>.*?'
        r'tgme_widget_message_views">([^<]+)<', h, re.S):
    text = re.sub(r'<br\s*/?>', '\n', m.group(2))
    text = re.sub('<[^>]+>', '', text).strip()
    posts.append({'id': int(m.group(1)), 'text': text,
                  'views': m.group(3)})
photos = re.findall(r"background-image:url\('([^']+)'\)", h)
tg = {'request': 'GET https://t.me/s/cosplaytele2', 'status': 200,
      'channel': {'username': 'cosplaytele2', 'title': 'Cosplaytele',
                  'subscribers_display': sub.group(1) if sub else None},
      'posts_with_text': posts,
      'photo_cdn_urls_count': len(photos),
      'photo_cdn_urls_sample': photos[:5],
      'note': 'Ekstraksi terstruktur dari HTML pratinjau publik; HTML '
              'mentah tersimpan di data/raw/tg_preview.html (tidak '
              'diupload). Paginasi: ?before=<id post> terverifikasi.'}
with open(os.path.join(OUT, 'telegram_preview.json'), 'w',
          encoding='utf-8') as f:
    f.write(json.dumps(tg, ensure_ascii=False, indent=1) + '\n')
print('telegram_preview.json', os.path.getsize(
    os.path.join(OUT, 'telegram_preview.json')), '| posts:', len(posts))
print('SELESAI')

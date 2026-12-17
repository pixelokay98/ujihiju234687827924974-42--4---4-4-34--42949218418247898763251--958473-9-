#!/usr/bin/env python3
"""Hitung URL post dari sitemap Yoast cosplaytele.com (jalur independen)."""
import re
import time
import urllib.request

UA = {'User-Agent': 'Mozilla/5.0'}
FILES = ['post-sitemap.xml', 'post-sitemap2.xml', 'post-sitemap3.xml',
         'post-sitemap4.xml', 'post-sitemap5.xml', 'post-sitemap6.xml']

total = 0
for name in FILES:
    req = urllib.request.Request(f'https://cosplaytele.com/{name}',
                                 headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode('utf-8', 'replace')
    n = len(re.findall(r'<loc>', body))
    imgs = len(re.findall(r'<image:loc>', body))
    print(name, 'url:', n, 'image entries:', imgs)
    total += n
    time.sleep(1)
print('TOTAL post URL di sitemap:', total)

for name in ('page-sitemap.xml', 'category-sitemap.xml',
             'post_tag-sitemap.xml'):
    req = urllib.request.Request(f'https://cosplaytele.com/{name}',
                                 headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode('utf-8', 'replace')
    print(name, 'url:', len(re.findall(r'<loc>', body)))
    time.sleep(1)

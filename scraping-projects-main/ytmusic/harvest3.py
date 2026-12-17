"""Pagination (continuation), queue, and account-menu inspection."""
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

# continuation from song search
songs = json.load(open(os.path.join(RAW, 'search_songs.json')))
s = json.dumps(songs)
m = re.search(r'"continuation":\s*"([\w%-]{40,})"', s)
if m:
    code, d = call('search', {"continuation": m.group(1)})
    save('search_continuation', code, d)
else:
    print('no continuation token in search_songs')

# queue endpoint
code, d = call('music/get_queue', {"videoIds": ["7nVctvQVz0U"]})
save('get_queue', code, d)

# what does the anonymous account menu contain?
am = json.load(open(os.path.join(RAW, 'account_menu_anon.json')))
texts = re.findall(r'"text":\s*"([^"]{2,60})"', json.dumps(am))
print('account menu texts:', texts[:10])
lib = json.load(open(os.path.join(RAW, 'browse_library_anon.json')))
texts = re.findall(r'"text":\s*"([^"]{2,80})"', json.dumps(lib))
print('library anon texts:', texts[:10])

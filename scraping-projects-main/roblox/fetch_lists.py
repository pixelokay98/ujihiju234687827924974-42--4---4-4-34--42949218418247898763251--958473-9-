"""Fetch friends/followers/followings lists with the user's Roblox session.
Cookie arrives via stdin only, is never written to disk, and is used solely
for friends.roblox.com GETs in this single run."""
import json, os, subprocess, sys, time

raw = sys.stdin.read()
pairs = []
for line in raw.splitlines():
    if not line or line.startswith('#'):
        continue
    parts = line.split('\t')
    if len(parts) == 7:
        pairs.append(f"{parts[5]}={parts[6]}")
cookie = '; '.join(pairs)
has_sec = any(p.startswith('.ROBLOSECURITY=') for p in pairs)
print(f"cookies parsed: {len(pairs)}, roblosecurity present: {has_sec}")
if not has_sec:
    print("no .ROBLOSECURITY in export, aborting")
    sys.exit(1)

BASE = os.path.expanduser("~/workspace/roblox-scraper")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"

def get(url):
    p = subprocess.run(['curl', '-s', '-m', '40', '-A', UA,
                        '-H', f'Cookie: {cookie}',
                        '-w', '\n__HTTP__%{http_code}', url],
                       capture_output=True, text=True)
    out = p.stdout
    code = int(out.rsplit('__HTTP__', 1)[1]) if '__HTTP__' in out else 0
    body = out.rsplit('\n__HTTP__', 1)[0]
    try:
        data = json.loads(body)
    except Exception:
        data = {"_raw": body[:400]}
    time.sleep(0.55)
    return code, data

def save(folder, name, obj):
    d = os.path.join(BASE, 'data', folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), 'w') as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)

# 1) verify session
code, me = get('https://users.roblox.com/v1/users/authenticated')
print('authenticated:', code, me.get('name'), me.get('id'))
if code != 200:
    print('session rejected:', json.dumps(me)[:300])
    sys.exit(1)
my_id = me['id']
save('member', 'authenticated.json',
     {'id': me.get('id'), 'name': me.get('name'), 'displayName': me.get('displayName')})

def fetch_list(kind, uid, max_pages):
    items, cursor, pages = [], None, 0
    limit = 100
    while pages < max_pages:
        url = f'https://friends.roblox.com/v1/users/{uid}/{kind}?limit={limit}&sortOrder=Asc'
        if cursor:
            url += f'&cursor={cursor}'
        code, data = get(url)
        if code == 400 and pages == 0 and limit != 25:
            limit = 25
            continue
        if code != 200:
            return {'http': code, 'error': data}
        items.extend(data.get('data', []))
        cursor = data.get('nextPageCursor')
        pages += 1
        if not cursor:
            break
    return {'http': 200, 'fetched': len(items), 'pages': pages,
            'truncated': bool(cursor), 'data': items}

summary = {}
targets = [(my_id, 'me'), (156, 'builderman'), (1, 'roblox')]
for uid, label in targets:
    for kind in ['friends', 'followers', 'followings']:
        r = fetch_list(kind, uid, 50 if kind == 'friends' else 2)
        save('raw_loggedin', f'{label}_{kind}.json', r)
        info = {k: r[k] for k in ('http', 'fetched', 'pages', 'truncated') if k in r}
        summary[f'{label}_{kind}'] = info
        print(label, kind, info, flush=True)

# 2) find one account with a non-empty friends list, from builderman's followings sample
found = None
bf = os.path.join(BASE, 'data', 'raw_loggedin', 'builderman_followings.json')
if os.path.exists(bf):
    pool = [u['id'] for u in json.load(open(bf)).get('data', [])][:30]
    for uid in pool:
        code, cnt = get(f'https://friends.roblox.com/v1/users/{uid}/friends/count')
        n = cnt.get('count', 0) if code == 200 else 0
        if 0 < n <= 200:
            found = uid
            print('friendful candidate:', uid, 'friends:', n)
            break
if found:
    r = fetch_list('friends', found, 50)
    save('raw_loggedin', f'friendful_{found}_friends.json', r)
    summary[f'friendful_{found}_friends'] = {k: r[k] for k in ('http', 'fetched', 'pages', 'truncated') if k in r}
    print('friendful friends:', summary[f'friendful_{found}_friends'])

# 3) trimmed samples: first 10 entries per list
raw_dir = os.path.join(BASE, 'data', 'raw_loggedin')
for name in os.listdir(raw_dir):
    obj = json.load(open(os.path.join(raw_dir, name)))
    if isinstance(obj, dict) and 'data' in obj:
        trim = {k: obj[k] for k in ('http', 'fetched', 'pages', 'truncated') if k in obj}
        trim['data'] = obj['data'][:10]
        save('samples_loggedin', name, trim)

print('\nSUMMARY', json.dumps(summary, indent=1))

"""Test the per-user badge list WITH the owner's session (cookie export via
stdin only, never stored). Targets: own account, builderman, Roblox, 4852."""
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
print(f"cookies parsed: {len(pairs)}, roblosecurity: {any(p.startswith('.ROBLOSECURITY=') for p in pairs)}")

BASE = os.path.expanduser("~/workspace/roblox-scraper")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"

def get(url):
    p = subprocess.run(['curl', '-s', '-m', '40', '-A', UA, '-H', f'Cookie: {cookie}',
                        '-w', '\n__HTTP__%{http_code}', url], capture_output=True, text=True)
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

code, me = get('https://users.roblox.com/v1/users/authenticated')
print('authenticated:', code, me.get('name'), me.get('id'))
if code != 200:
    print('session no longer valid:', json.dumps(me)[:250])
    sys.exit(1)

for uid, label in [(me['id'], 'me'), (156, 'builderman'), (1, 'roblox'), (4852, 'user4852')]:
    items, cursor, pages = [], None, 0
    first_code = None
    while pages < 3:
        url = f'https://badges.roblox.com/v1/users/{uid}/badges?limit=100&sortOrder=Asc'
        if cursor:
            url += f'&cursor={cursor}'
        code, data = get(url)
        if first_code is None:
            first_code = code
        if code != 200:
            save('raw_loggedin', f'badges_{label}.json', {'http': code, 'error': data})
            print(label, 'badges HTTP', code, json.dumps(data)[:200])
            break
        items.extend(data.get('data', []))
        cursor = data.get('nextPageCursor')
        pages += 1
        if not cursor:
            break
    else:
        cursor = None
    if first_code == 200:
        result = {'http': 200, 'fetched': len(items), 'pages': pages,
                  'truncated': bool(cursor), 'data': items}
        save('raw_loggedin', f'badges_{label}.json', result)
        trim = dict(result)
        trim['data'] = items[:10]
        save('samples_loggedin', f'badges_{label}.json', trim)
        names = [b.get('name') for b in items[:5]]
        print(label, 'badges:', len(items), 'fetched, first names:', names)

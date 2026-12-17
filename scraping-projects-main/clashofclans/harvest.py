"""Clash of Clans API sample harvest: one real sample per route.
Token arrives via stdin only; never written to disk or printed.
Retries on 403 (egress IP rotates; only some pool IPs are whitelisted)."""
import json, os, subprocess, sys, time, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data', 'raw')
SMP = os.path.join(ROOT, 'data', 'samples')
os.makedirs(RAW, exist_ok=True)
os.makedirs(SMP, exist_ok=True)
BASE = 'https://api.clashofclans.com/v1'

token = sys.stdin.read().strip()
print(f"token received: {len(token)} chars, looks like JWT: {token.count('.') == 2}")
if token.count('.') != 2:
    print('ABORT: not a JWT')
    sys.exit(1)

def trim(obj, depth=0):
    if depth > 7:
        return '...'
    if isinstance(obj, dict):
        return {k: trim(v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, list):
        return [trim(v, depth + 1) for v in obj[:3]] + ([f'... ({len(obj)} items total)'] if len(obj) > 3 else [])
    if isinstance(obj, str) and len(obj) > 300:
        return obj[:300] + '...'
    return obj

results = {}

def get(name, path, save=True):
    url = BASE + path
    last = None
    for attempt in range(12):
        p = subprocess.run(['curl', '-s', '-m', '45', url,
                            '-H', f'Authorization: Bearer {token}',
                            '-H', 'Accept: application/json',
                            '-w', '\n__HTTP__%{http_code}'], capture_output=True, text=True)
        out = p.stdout
        code = int(out.rsplit('__HTTP__', 1)[1]) if '__HTTP__' in out else 0
        body = out.rsplit('\n__HTTP__', 1)[0]
        try:
            data = json.loads(body)
        except Exception:
            data = {"_unparsed": body[:300]}
        last = (code, data)
        if code == 403 and attempt < 11:
            time.sleep(1.2)
            continue
        if code == 429 and attempt < 11:
            time.sleep(5)
            continue
        break
    code, data = last
    if save:
        with open(os.path.join(RAW, name + '.json'), 'w') as f:
            json.dump(data, f, indent=1)
        with open(os.path.join(SMP, name + '.json'), 'w') as f:
            json.dump(trim(data), f, indent=1, ensure_ascii=False)
    results[name] = code
    print(f"{name}: HTTP {code} ({path})")
    return code, data

def enc(tag):
    return urllib.parse.quote(tag, safe='')

# --- reference lists ---
_, locations = get('locations', '/locations')
loc_items = locations.get('items', []) if isinstance(locations, dict) else []
indo = next((l for l in loc_items if l.get('name') == 'Indonesia'), None)
global_loc = next((l for l in loc_items if l.get('isCountry') is False), None)
print('locations:', len(loc_items), '| Indonesia:', indo, '| first non-country:', global_loc)

_, labels_c = get('labels_clans', '/labels/clans')
_, labels_p = get('labels_players', '/labels/players')
_, goldpass = get('goldpass_current', '/goldpass/seasons/current')

_, leagues = get('leagues', '/leagues')
league_items = leagues.get('items', []) if isinstance(leagues, dict) else []
if league_items:
    lid = league_items[-1]['id']  # Legend League is last/highest
    get('league_info', f'/leagues/{lid}')
    _, seasons = get('league_seasons', f'/leagues/{lid}/seasons')
    s_items = seasons.get('items', []) if isinstance(seasons, dict) else []
    if s_items:
        get('league_season_rankings', f"/leagues/{lid}/seasons/{s_items[0]['id']}")

for name, base in [('capitalleagues', '/capitalleagues'), ('warleagues', '/warleagues'),
                   ('builderbaseleagues', '/builderbaseleagues'), ('leaguetiers', '/leaguetiers')]:
    _, d = get(name, base)
    items = d.get('items', []) if isinstance(d, dict) else []
    if items:
        get(name + '_info', f"{base}/{items[0]['id']}")

# --- locations detail + rankings ---
for loc, lname in [(indo, 'indonesia'), (global_loc, 'global')]:
    if not loc:
        continue
    lid = loc['id']
    if lname == 'indonesia':
        get('location_info', f'/locations/{lid}')
    for r in ['players', 'clans', 'players-builder-base', 'clans-builder-base', 'capitals']:
        get(f'rankings_{lname}_{r}', f'/locations/{lid}/rankings/{r}?limit=5')

# --- clan chain ---
_, search = get('clans_search', '/clans?name=Indonesia&limit=5')
clans = search.get('items', []) if isinstance(search, dict) else []
player_tag = None
if clans:
    ctag = clans[0]['tag']
    get('clan_info', f'/clans/{enc(ctag)}')
    _, members = get('clan_members', f'/clans/{enc(ctag)}/members')
    get('clan_warlog', f'/clans/{enc(ctag)}/warlog?limit=3')
    get('clan_currentwar', f'/clans/{enc(ctag)}/currentwar')
    _, lg = get('clan_leaguegroup', f'/clans/{enc(ctag)}/currentwar/leaguegroup')
    get('clan_capitalraidseasons', f'/clans/{enc(ctag)}/capitalraidseasons?limit=2')
    m_items = members.get('items', []) if isinstance(members, dict) else []
    if m_items:
        player_tag = m_items[0]['tag']
    # a CWL warTag from the league group, if present
    if isinstance(lg, dict) and lg.get('rounds'):
        for rnd in lg['rounds']:
            for wt in rnd.get('warTags', []):
                if wt and wt != '#0':
                    get('cwl_war', f'/clanwarleagues/wars/{enc(wt)}')
                    break
            else:
                continue
            break

# --- player chain ---
if player_tag:
    get('player_info', f'/players/{enc(player_tag)}')
    get('player_battlelog', f'/players/{enc(player_tag)}/battlelog')
    _, lh = get('player_leaguehistory', f'/players/{enc(player_tag)}/leaguehistory')
    # try to seed a ranked league group from league history
    s = json.dumps(lh) if isinstance(lh, dict) else ''
    import re
    m = re.search(r'"(leagueGroupTag|groupTag)":\s*"(#[A-Z0-9]+)"', s)
    m2 = re.search(r'"seasonId":\s*"([0-9-]+)"', s)
    if m and m2:
        get('leaguegroup', f'/leaguegroup/{enc(m.group(2))}/{m2.group(1)}')
    else:
        print('leaguegroup: no seed found in leaguehistory (recorded as unsampled)')

print()
print(json.dumps(results, indent=0))

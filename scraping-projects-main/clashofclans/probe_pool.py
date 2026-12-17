"""Enumerate the egress pool seen by api.clashofclans.com, via the connector
helper (credential injected by the surrogate exchange; never handled here).
Single-attempt calls; each invalidIp error reveals that request's exit IP."""
import re, sys
from collections import Counter
sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.clash-of-clans-api/bin")
from coc_api import get

seen = Counter()
ok = 0
N = 60
for i in range(N):
    status, body = get('/locations', retries=1)
    if status == 200:
        ok += 1
        seen['<200 whitelisted>'] += 1
        continue
    m = re.search(r'from IP ([0-9.]+)', (body or {}).get('message', ''))
    seen[m.group(1) if m else f'<{status}>'] += 1

print(f"probes: {N}, HTTP 200: {ok}, distinct exits: {len([k for k in seen if k.startswith('87')])}")
for ip, n in seen.most_common():
    print(f"{n:3d}  {ip}")

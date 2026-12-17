"""Map the egress IP pool that api.clashofclans.com actually sees.
Each 403 invalidIp error message reveals the source IP of that request."""
import json, re, subprocess, sys, time
from collections import Counter

token = sys.stdin.read().strip()
print(f"token received: {len(token)} chars, JWT: {token.count('.') == 2}")
if token.count('.') != 2:
    sys.exit(1)

seen = Counter()
ok = 0
for i in range(40):
    p = subprocess.run(['curl', '-s', '-m', '30', 'https://api.clashofclans.com/v1/locations',
                        '-H', f'Authorization: Bearer {token}', '-H', 'Accept: application/json',
                        '-w', '\n__HTTP__%{http_code}'], capture_output=True, text=True)
    out = p.stdout
    code = int(out.rsplit('__HTTP__', 1)[1]) if '__HTTP__' in out else 0
    body = out.rsplit('\n__HTTP__', 1)[0]
    if code == 200:
        ok += 1
        seen['<HTTP 200 — whitelisted exit>'] += 1
        continue
    m = re.search(r'from IP ([0-9.]+)', body)
    seen[m.group(1) if m else f'<{code}: {body[:80]}>'] += 1
    time.sleep(0.4)

print(f"\nprobes done. 200s: {ok}")
for ip, n in seen.most_common():
    print(f"{n:3d}  {ip}")

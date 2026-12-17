"""Second session test: send the FULL cookie jar from a Netscape export
(read via stdin, never stored) instead of .ROBLOSECURITY alone."""
import json, subprocess, sys

text = sys.stdin.read()
pairs = []
for line in text.splitlines():
    if not line or line.startswith('#'):
        continue
    parts = line.split('\t')
    if len(parts) == 7:
        pairs.append(f"{parts[5]}={parts[6]}")
header = '; '.join(pairs)
sec = [p for p in pairs if p.startswith('.ROBLOSECURITY=')]
print(f"cookies parsed: {len(pairs)}, roblosecurity present: {bool(sec)}, value len: {len(sec[0].split('=',1)[1]) if sec else 0}")

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
p = subprocess.run(['curl', '-s', '-m', '40', '-A', UA, '-H', f'Cookie: {header}',
                    '-w', '\n__HTTP__%{http_code}',
                    'https://users.roblox.com/v1/users/authenticated'],
                   capture_output=True, text=True)
out = p.stdout
code = out.rsplit('__HTTP__', 1)[1] if '__HTTP__' in out else '?'
print('HTTP', code)
print(out.rsplit('\n__HTTP__', 1)[0][:300])

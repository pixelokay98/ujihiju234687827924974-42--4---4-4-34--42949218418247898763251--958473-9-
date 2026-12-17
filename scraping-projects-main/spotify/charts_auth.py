import sys, json, re, secrets, hashlib, base64, urllib.parse, subprocess, os
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
sp_dc = sys.stdin.read().strip()
print("sp_dc length:", len(sp_dc))
assert len(sp_dc) > 50

CLIENT_ID = "44407c71b3b24071865aaa4fea948a15"
REDIRECT = "https://charts.spotify.com"
verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode()
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
state = secrets.token_hex(8)

def run(args, inp=None):
    return subprocess.run(args, capture_output=True, text=True, input=inp)

params = urllib.parse.urlencode({
    "response_type": "code", "client_id": CLIENT_ID, "redirect_uri": REDIRECT,
    "code_challenge": challenge, "code_challenge_method": "S256",
    "state": state, "prompt": "none", "response_mode": "web_message",
})
url = f"https://accounts.spotify.com/oauth2/v2/auth?{params}"
r = run(["curl", "-s", "-m", "30", "-A", UA, "-H", f"Cookie: sp_dc={sp_dc}", "-D", "/tmp/auth_headers.txt", url])
body = r.stdout
headers = open("/tmp/auth_headers.txt").read()
print("auth status line:", headers.splitlines()[0] if headers else "?")
code = None
m = re.search(r'[?&]code=([A-Za-z0-9_\-.]+)', headers)
if m: code = m.group(1)
if not code:
    m = re.search(r'"code"\s*:\s*"([A-Za-z0-9_\-.]+)"', body) or re.search(r'[?&]code=([A-Za-z0-9_\-.]+)', body)
    if m: code = m.group(1)
if not code:
    print("NO CODE. body head:", body[:600])
    em = re.search(r'"error"\s*:\s*"([^"]+)"', body) or re.search(r'[?&]error=([a-z_]+)', headers + body)
    print("error:", em.group(1) if em else "unknown")
    sys.exit(0)
print("auth code acquired:", code[:12] + "...")

form = urllib.parse.urlencode({
    "grant_type": "authorization_code", "client_id": CLIENT_ID, "code": code,
    "redirect_uri": REDIRECT, "code_verifier": verifier,
})
r = run(["curl", "-s", "-m", "30", "-A", UA, "-X", "POST",
         "-H", "content-type: application/x-www-form-urlencoded",
         "-H", f"Cookie: sp_dc={sp_dc}", "-H", "Origin: https://charts.spotify.com",
         "-H", "Referer: https://charts.spotify.com/", "-d", form,
         "https://accounts.spotify.com/api/token"])
try:
    tok = json.loads(r.stdout)
except Exception:
    tok = {}
if "access_token" not in tok:
    print("TOKEN EXCHANGE FAILED:", r.stdout[:300]); sys.exit(0)
token = tok["access_token"]
print("charts token acquired, expires_in:", tok.get("expires_in"), "scope:", tok.get("scope"))

OUT = "/home/hatch/workspace/spotify-scraper/data/charts"
os.makedirs(OUT, exist_ok=True)
for name, path in [
    ("regional-global-daily-latest", "auth/v0/charts/regional-global-daily/latest"),
    ("regional-id-daily-latest", "auth/v0/charts/regional-id-daily/latest"),
    ("regional-global-weekly-latest", "auth/v0/charts/regional-global-weekly/latest"),
    ("regional-id-weekly-latest", "auth/v0/charts/regional-id-weekly/latest"),
    ("viral-global-daily-latest", "auth/v0/charts/viral-global-daily/latest"),
]:
    r = run(["curl", "-s", "-m", "30", "-A", UA, "-H", f"Authorization: Bearer {token}",
             "-w", "\n%{http_code}", f"https://charts-spotify-com-service.spotify.com/{path}"])
    body, _, code_http = r.stdout.rpartition("\n")
    print(name, "-> HTTP", code_http.strip(), "bytes", len(body))
    if code_http.strip() == "200":
        json.dump(json.loads(body), open(os.path.join(OUT, name + ".json"), "w"), indent=1)
        d = json.loads(body)
        s = json.dumps(d)
        print("   keys:", s[:220])

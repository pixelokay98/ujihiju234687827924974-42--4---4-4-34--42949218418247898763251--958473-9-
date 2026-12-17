import sys, re, secrets, hashlib, base64, urllib.parse, subprocess
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
sp_dc = sys.stdin.read().strip()
print("sp_dc length:", len(sp_dc))
assert len(sp_dc) > 50
verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode()
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
params = urllib.parse.urlencode({"response_type": "code", "client_id": "44407c71b3b24071865aaa4fea948a15",
                                 "redirect_uri": "https://charts.spotify.com", "code_challenge": challenge,
                                 "code_challenge_method": "S256", "state": secrets.token_hex(8),
                                 "prompt": "none", "response_mode": "web_message"})
r = subprocess.run(["curl", "-s", "-m", "30", "-A", UA, "-H", f"Cookie: sp_dc={sp_dc}",
                    f"https://accounts.spotify.com/oauth2/v2/auth?{params}"], capture_output=True, text=True)
m = re.search(r'"code"\s*:\s*"([A-Za-z0-9_\-.]+)"', r.stdout) or re.search(r'[?&]code=([A-Za-z0-9_\-.]+)', r.stdout)
print("CODE:", m.group(1) if m else "NONE")
print("VERIFIER:", verifier)
if not m: print("body head:", r.stdout[:300])

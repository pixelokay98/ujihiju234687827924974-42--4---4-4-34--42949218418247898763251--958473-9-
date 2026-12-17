import json, time, urllib.request, urllib.parse
SALT = "doujindesu-scrapers-cannot-read-this-super-secret-salt-2026-v2"
def _ln(bucket):
    s = SALT + "_" + str(bucket); r = 0
    for ch in s:
        r = ((r << 5) - r + ord(ch)) & 0xFFFFFFFF
        if r >= 0x80000000: r -= 0x100000000
    o = abs(r) or 123456789; out = []
    for _ in range(32):
        o = (o * 1664525 + 1013904223) % 4294967296
        out.append(chr(33 + o % 93))
    return "".join(out)
def _dec(hexstr, key):
    bs = bytes.fromhex(hexstr); res = []; i = 42
    for x, g in enumerate(bs):
        res.append((g ^ ord(key[x % len(key)]) ^ (x * 13) ^ i) & 255)
        i = (i + g) % 256
    return json.loads(urllib.parse.unquote(bytes(res).decode('latin1')))
def get(path, tries=3):
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request("https://doujin.desu.xxx" + path, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r: d = json.loads(r.read())
            if isinstance(d, dict) and "_enc_resp_" in d:
                b = int(time.time() * 1000) // 3600000
                for bb in (b, b - 1, b + 1):
                    try: return _dec(d["_enc_resp_"], _ln(bb))
                    except Exception: continue
                raise RuntimeError("dekripsi gagal")
            return d
        except Exception as e:
            last = e; time.sleep(1)
    raise last

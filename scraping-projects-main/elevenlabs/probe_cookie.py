#!/usr/bin/env python3
"""Probe: apakah sesi web ElevenLabs (ekspor cookie Netscape dari stdin)
bisa dipakai memanggil API? Data hanya dibaca dari stdin, tidak disimpan.
Tidak mencetak nilai kredensial apa pun — hanya panjang dan status HTTP."""
import sys, json, urllib.request, urllib.error

raw = sys.stdin.read()
print(f"input diterima: {len(raw)} karakter")
cookies = {}
fern = None
for line in raw.splitlines():
    line = line.rstrip("\n")
    if not line or line.startswith("#"):
        continue
    parts = line.split("\t")
    if len(parts) < 7:
        continue
    name, value = parts[5], parts[6]
    cookies[name] = value
    if name == "fern_token":
        fern = value
print(f"cookie terparse: {len(cookies)} -> {sorted(cookies.keys())}")
print(f"fern_token ada: {bool(fern)} (panjang {len(fern) if fern else 0})")
cookie_header = "; ".join(f"{k}={v}" for k, v in cookies.items())
print(f"panjang header Cookie: {len(cookie_header)}")

def probe(label, url, headers):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read(200).decode("utf-8", "replace")
            print(f"{label}: HTTP {r.status} {body[:160]}")
    except urllib.error.HTTPError as e:
        body = e.read(200).decode("utf-8", "replace")
        print(f"{label}: HTTP {e.code} {body[:160]}")
    except Exception as e:
        print(f"{label}: ERROR {type(e).__name__} {e}")

base = "https://api.elevenlabs.io"
ua = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) Chrome/120.0"}
probe("A GET /v1/user (Cookie)", f"{base}/v1/user", {**ua, "Cookie": cookie_header})
probe("B GET /v1/user/subscription (Cookie)", f"{base}/v1/user/subscription", {**ua, "Cookie": cookie_header})
if fern:
    probe("C GET /v1/user (Bearer fern_token)", f"{base}/v1/user", {**ua, "Authorization": f"Bearer {fern}"})
probe("D GET /v1/history (Cookie)", f"{base}/v1/history", {**ua, "Cookie": cookie_header})

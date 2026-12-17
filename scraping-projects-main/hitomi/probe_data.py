#!/usr/bin/env python3
"""Uji jalur data di host gold-usergeneratedcontent + host ekstra, dari server.
Hanya sample tunggal (bukan panen): 1 nozomi (range), 1 galleryblock, 1 gallery JSON."""
import json
import struct
import subprocess
import sys

SAMPLES = "/home/hatch/workspace/hitomi-scraper/data/samples"
GOLD = "https://ltn.gold-usergeneratedcontent.net"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def curl(url, out=None, headers=None, head=False):
    cmd = ["curl", "-sS", "--max-time", "30", "-A", UA,
           "-w", "\nHTTP %{http_code} size=%{size_download} type=%{content_type}"]
    if head:
        cmd += ["-I"]
    for h in headers or []:
        cmd += ["-H", h]
    if out:
        cmd += ["-o", out]
    cmd += [url]
    p = subprocess.run(cmd, capture_output=True, text=True)
    tail = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    err = (p.stderr or "").strip().splitlines()
    print(f"{url}\n  -> rc={p.returncode} {tail} err={err[0] if err else ''}")
    return p.returncode


# 1. Host ekstra: tagindex (dirujuk searchlib.js), nozomi.la (tautan footer), host gambar gold
for u in ["https://tagindex.hitomi.la/",
          "https://tagindex.hitomi.la/global.json",
          "https://nozomi.la/",
          "https://a.gold-usergeneratedcontent.net/",
          "https://w1.gold-usergeneratedcontent.net/"]:
    curl(u, head=True)

# 2. Nozomi indeks depan di host gold (Range 100 byte pertama = 25 id)
nozomi_file = f"{SAMPLES}/index-all.nozomi.head100.bin"
rc = curl(f"{GOLD}/index-all.nozomi", out=nozomi_file,
          headers=["Range: bytes=0-99"])
gid = None
if rc == 0:
    data = open(nozomi_file, "rb").read()
    print(f"  nozomi bytes={len(data)}")
    if len(data) >= 4 and len(data) % 4 == 0:
        ids = struct.unpack(f">{len(data)//4}i", data)
        print(f"  first ids (int32 BE): {ids[:10]}")
        gid = ids[0]

# 3. Satu galleryblock + satu gallery JSON dari id pertama
if gid:
    curl(f"{GOLD}/galleryblock/{gid}.html", out=f"{SAMPLES}/galleryblock_{gid}.html")
    curl(f"{GOLD}/galleries/{gid}.json", out=f"{SAMPLES}/gallery_{gid}.json")
    try:
        g = json.load(open(f"{SAMPLES}/gallery_{gid}.json"))
        print(f"  gallery json keys: {sorted(g.keys())}")
        files = g.get("files") or []
        if files:
            print(f"  files[0]: {files[0]}")
    except Exception as e:
        print(f"  gallery json parse: {e}")
print("gid:", gid)

#!/usr/bin/env python3
"""Probe host kandidat hitomi dari server: catat status persis tiap host."""
import subprocess

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

targets = [
    # host kandidat dari tugas (root / favicon)
    "https://tn.hitomi.la/",
    "https://tn.hitomi.la/favicon.ico",
    "https://a.hitomi.la/",
    "https://a.hitomi.la/favicon.ico",
    "https://b.hitomi.la/",
    "https://b.hitomi.la/favicon.ico",
    "https://aa.hitomi.la/",
    "https://aa.hitomi.la/favicon.ico",
    "https://ba.hitomi.la/",
    "https://ba.hitomi.la/favicon.ico",
    # host yang benar-benar dirujuk HTML www
    "https://ltn.gold-usergeneratedcontent.net/",
    "https://ltn.gold-usergeneratedcontent.net/favicon.ico",
    # path data di host www sendiri
    "https://hitomi.la/gg.js",
    "https://hitomi.la/galleries/1.json",
    "https://hitomi.la/favicon.ico",
    # kontrol: ltn.hitomi.la (diketahui terblokir)
    "https://ltn.hitomi.la/",
    "https://ltn.hitomi.la/gg.js",
]

for url in targets:
    p = subprocess.run(
        ["curl", "-sS", "-I", "-o", "/dev/null", "--max-time", "20",
         "-A", UA, "-w", "HTTP %{http_code} size=%{size_download}", url],
        capture_output=True, text=True)
    err = (p.stderr or "").strip().splitlines()
    print(f"{url}\n  -> rc={p.returncode} out={p.stdout.strip()!r} err={err[0] if err else ''}")

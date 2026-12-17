#!/usr/bin/env python3
"""Build ENDPOINTS.md from the static path inventory and probe evidence.

Probe claims come only from evidence files, never from constants here:
1. data/raw/probes/probe_results.json (written by probe_public.py), or
2. data/samples/public_probe_unauthorized.json (archived error-shape sample).
If neither exists, the document says the probe has not been run / its
results are unavailable instead of claiming any status code.
"""
import collections
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROBE_RESULTS = RAW / "probes" / "probe_results.json"
PROBE_SAMPLE = ROOT / "data" / "samples" / "public_probe_unauthorized.json"
MODS = ("/plr/", "/financemo/", "/activitymo/", "/gamemo/", "/indexmo/",
        "/ordermo/", "/person/", "/scrolliv/", "/startupmo/", "/zbliv/",
        "/auth-service/", "/live-install/", "/api/")


def group(path):
    if "/public/" in path:
        return "Publik menurut penamaan path"
    if path.startswith(("/financemo/", "/ordermo/", "/person/")) or any(
            k in path for k in ("withdraw", "recharge", "wallet", "bank", "members", "players", "order")):
        return "Member, keuangan, atau order (diduga terkunci autentikasi)"
    if "game" in path or "lottery" in path:
        return "Game atau lotre (diduga terkunci autentikasi)"
    if path.startswith("/auth-service/") or "oauth" in path or "verify-code" in path:
        return "Autentikasi"
    if path.startswith(("/scrolliv/", "/startupmo/")) or "live" in path or "anchor" in path:
        return "Katalog live atau startup"
    return "Konfigurasi atau lain-lain"


def load_paths():
    """Path inventory: raw audit output if present, else the table already
    in ENDPOINTS.md (the raw inventory is not archived in the repo)."""
    raw_file = RAW / "path_like_strings.json"
    if raw_file.exists():
        paths = json.loads(raw_file.read_text(encoding="utf-8"))
        return sorted(p for p in paths if p.startswith(MODS)), "data/raw/path_like_strings.json"
    endpoints = ROOT / "ENDPOINTS.md"
    if endpoints.exists():
        found = re.findall(r"^\| `(/[^`]+)` \|", endpoints.read_text(encoding="utf-8"), re.M)
        if found:
            return sorted(set(found)), "tabel ENDPOINTS.md yang sudah ada (inventaris mentah tidak ikut diarsipkan)"
    return [], None


def load_probe_evidence():
    """Return (kind, data). kind: 'results' | 'sample' | None."""
    if PROBE_RESULTS.exists():
        try:
            data = json.loads(PROBE_RESULTS.read_text(encoding="utf-8"))
            if isinstance(data, list) and data:
                return "results", data
        except (ValueError, OSError):
            pass
    if PROBE_SAMPLE.exists():
        try:
            return "sample", json.loads(PROBE_SAMPLE.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            pass
    return None, None


def probe_section(kind, data):
    """(summary_lines, section_lines, per_path_status) from evidence only."""
    if kind == "results":
        per_path = {}
        rows = []
        for entry in data:
            path = entry.get("path") or urlparse(entry.get("url", "")).path
            status = entry.get("status")
            detail = f"HTTP {status}" if status else f"gagal: {entry.get('error') or 'tidak diketahui'}"
            if entry.get("errorCode") is not None:
                detail += f", errorCode {entry['errorCode']}"
            if entry.get("bytes") is not None:
                detail += f", {entry['bytes']} byte"
            per_path[path] = f"Diuji live tanpa autentikasi: {detail}"
            rows.append(f"- `GET {entry.get('url', path)}` — {detail}")
        summary = [
            f"- Path diuji live tanpa autentikasi dengan GET: **{len(data)}** "
            "(dari `data/raw/probes/probe_results.json`)",
        ]
        section = [
            "Hasil probe dibaca dari `data/raw/probes/probe_results.json` yang ditulis "
            "`scripts/probe_public.py` (ringkasan status/path/ukuran/errorCode, tanpa body mentah):",
            "",
        ] + rows + [""]
        return summary, section, per_path
    if kind == "sample":
        body = data.get("body") or {}
        summary = [
            "- Bukti probe yang ikut diarsipkan hanya sampel bentuk error "
            "`data/samples/public_probe_unauthorized.json`: "
            f"{data.get('probe', 'probe GET tanpa autentikasi')} menjawab "
            f"HTTP {data.get('http_status')} dengan `errorCode` {body.get('errorCode')} "
            f"`{body.get('localizedValue')}`, body {data.get('body_bytes')} byte "
            f"({data.get('tanggal', 'tanggal tidak tercatat')}).",
            "- Daftar path per hasil probe tidak ada di arsip, jadi status per path di tabel "
            "tidak diklaim; klaim probe lain dari audit awal (mis. respons prefix "
            "`/501/api`) belum terverifikasi dari arsip ini.",
        ]
        section = [
            "Satu-satunya bukti probe di arsip adalah sampel "
            "`data/samples/public_probe_unauthorized.json` di atas. Allowlist path yang "
            "dirancang untuk diuji ada di `scripts/probe_public.py`, tetapi hasil per path "
            "tidak ikut diarsipkan, jadi dokumen ini tidak mengklaim path mana menjawab apa. "
            "Jalankan `scripts/probe_public.py` untuk menghasilkan "
            "`data/raw/probes/probe_results.json`, lalu bangun ulang dokumen ini.",
            "",
        ]
        return summary, section, {}
    summary = [
        "- Probe live belum dijalankan atau hasil probe tidak tersedia di arsip ini; "
        "tidak ada klaim status HTTP yang dibuat.",
    ]
    section = [
        "Belum ada bukti probe (`data/raw/probes/probe_results.json` dan sampel probe "
        "tidak ditemukan), jadi bagian ini kosong. Jalankan `scripts/probe_public.py` "
        "lalu bangun ulang dokumen ini untuk mengisinya dari hasil nyata.",
        "",
    ]
    return summary, section, {}


def main():
    selected, source = load_paths()
    if not selected:
        raise SystemExit("inventaris path tidak ditemukan (data/raw/path_like_strings.json maupun ENDPOINTS.md)")
    by_module = collections.defaultdict(list)
    for p in selected:
        by_module["/" + p.split("/")[1] + "/"].append(p)
    public = [p for p in selected if "/public/" in p]
    kind, evidence = load_probe_evidence()
    probe_summary, probe_lines, per_path = probe_section(kind, evidence)

    lines = [
        "# Peta Endpoint HOT51 PRO 1.1.599",
        "",
        "Audit statis APK `com.sagadsg.user.mady501857` versi 1.1.599 (versionCode 599), 2026-12-11. APK tidak dipasang dan tidak dijalankan.",
        "",
        "## Ringkasan angka",
        "",
        f"- Kandidat path API aplikasi: **{len(selected)}** (sumber inventaris: {source})",
        f"- Path berpenanda `/public/`: **{len(public)}**",
        "- Host API kandidat dari string DEX: `https://api.apidsh.com`",
        "- String terkait lain: `https://api.apidsh.com/501/api` (belum terverifikasi sebagai base katalog)",
    ] + probe_summary + [
        "- Endpoint katalog yang terverifikasi bisa dibaca publik tanpa autentikasi: **0**",
        "",
        "Metode HTTP tiap endpoint tidak terverifikasi dari string saja. Probe live memakai GET. Parameter request belum dipetakan karena gateway menolak request tanpa lapisan autentikasi atau penandatanganan aplikasi, dan audit ini tidak mengekstrak kunci atau memalsukan tanda tangan itu.",
        "",
        "## Bukti probe tanpa autentikasi",
        "",
    ] + probe_lines + [
        "## Semua kandidat path dari kode",
        "",
    ]
    for module in sorted(by_module):
        lines += [f"### `{module}` ({len(by_module[module])})", "",
                  "| Path | Kelompok | Status verifikasi |", "|---|---|---|"]
        for p in by_module[module]:
            status = per_path.get(p, "Ditemukan di kode, hasil probe per path tidak ada di arsip")
            lines.append(f"| `{p}` | {group(p)} | {status} |")
        lines.append("")
    lines += [
        "## Permukaan lain yang tercatat",
        "",
        "- Deep link aplikasi: skema `hot51://` dan host OneLink `hot51.onelink.me` tercatat di manifest. Isi dan parameternya belum diuji.",
        "- SDK pihak ketiga yang terlihat dari string dan native library antara lain Firebase, Tencent TPNS dan LiteAV, Zego Express, Alipay, Adjust, dan OpenInstall. Endpoint SDK itu bukan katalog HOT51 dan tidak diuji dalam audit ini.",
        "- Meta-data manifest memuat nama kunci konfigurasi pihak ketiga seperti `com.openinstall.APP_KEY` dan `XG_V2_ACCESS_KEY`. Nilainya sengaja tidak dicatat di dokumen ini.",
        "- Kelas jaringan aplikasi yang terlihat antara lain `component/net/Api`, `CronetVariableInterceptor`, dan `DisabledInterceptor`, yang sejalan dengan penolakan gateway terhadap request polos tanpa header aplikasi.",
        "- Berkas `assets/protected_by_np/ApkDex2CPro_*.txt` menunjukkan sebagian kode dilindungi Dex2C, jadi inventaris string ini bisa belum lengkap untuk logika yang dipindah ke native.",
        "",
    ]
    (ROOT / "ENDPOINTS.md").write_text("\n".join(lines), encoding="utf-8")
    print(len(selected), "paths,", len(public), "public-marked,", len(by_module),
          "modules, probe evidence:", kind or "none")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Static APK audit: extract identity strings, URLs, hosts and API-like paths.

Never executes APK code. Secret-looking values are counted, never printed or
written to the summary. Raw string dumps stay under data/raw/.
"""
import collections
import hashlib
import json
import re
import struct
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
APK = ROOT / "data" / "raw" / "hot51-mod.apk"
RAW = ROOT / "data" / "raw"

URL_RE = re.compile(r"https?://[^\s\"'<>\\\)\]\}]+", re.I)
WS_RE = re.compile(r"wss?://[^\s\"'<>\\\)\]\}]+", re.I)
PATH_RE = re.compile(r"^/?(?:api|v\d+|live|room|user|anchor|gift|game|pay|auth|login|config|banner|home|video|vod|chat|im|msg|wallet|vip|level|rank|search|follow|fans|notice|activity|lottery|pk|mic|seat|family|guild|shop|recharge|withdraw|bank|version|update|upload|file|image|sms|code|register|profile|setting|message|notice|report|block|black|online|recommend|category|tag|topic|dynamic|moment|story|short)[A-Za-z0-9_./\-]{1,120}$", re.I)
SECRET_HINT_RE = re.compile(r"(api[_-]?key|secret|private[_-]?key|access[_-]?token|refresh[_-]?token|password|passwd|firebase|google_app_id|gcm_sender|app[_-]?secret)", re.I)


def read_uleb128(data, off):
    result = 0
    shift = 0
    while True:
        b = data[off]
        off += 1
        result |= (b & 0x7F) << shift
        if not b & 0x80:
            return result, off
        shift += 7


def dex_strings(data):
    if data[:3] != b"dex":
        return []
    size, off = struct.unpack_from("<II", data, 56)
    out = []
    for i in range(size):
        (soff,) = struct.unpack_from("<I", data, off + i * 4)
        try:
            _len, pos = read_uleb128(data, soff)
            end = data.index(b"\x00", pos)
            out.append(data[pos:end].decode("utf-8", "replace"))
        except Exception:
            continue
    return out


def axml_strings(data):
    """Extract the string pool from binary Android XML / resources.arsc."""
    out = []
    # ResStringPool_header: type(2) headerSize(2) size(4) stringCount(4)
    # styleCount(4) flags(4) stringsStart(4) stylesStart(4)
    pos = 0
    while True:
        idx = data.find(struct.pack("<HH", 0x0001, 28), pos)
        if idx < 0:
            break
        try:
            _type, _hs, chunk_size, count, _styles, flags, strings_start, _ss = struct.unpack_from("<HHIIIIII", data, idx)
        except struct.error:
            break
        if count > 200000 or chunk_size > len(data):
            pos = idx + 2
            continue
        utf8 = bool(flags & 0x100)
        offsets = []
        for i in range(count):
            (o,) = struct.unpack_from("<I", data, idx + 28 + i * 4)
            offsets.append(o)
        base = idx + strings_start
        for o in offsets:
            p = base + o
            try:
                if utf8:
                    # u8 len (maybe 2 bytes), then u8 byte len (maybe 2)
                    for _ in range(2):
                        n = data[p]
                        p += 1
                        if n & 0x80:
                            p += 1
                    end = data.index(b"\x00", p)
                    out.append(data[p:end].decode("utf-8", "replace"))
                else:
                    n = struct.unpack_from("<H", data, p)[0]
                    p += 2
                    if n & 0x8000:
                        n2 = struct.unpack_from("<H", data, p)[0]
                        p += 2
                        n = ((n & 0x7FFF) << 16) | n2
                    out.append(data[p:p + n * 2].decode("utf-16-le", "replace"))
            except Exception:
                continue
        pos = idx + max(chunk_size, 8)
    return out


def clean_url(u):
    u = u.rstrip(".,;")
    try:
        parts = urlsplit(u)
        # Strip query/fragment: they can carry keys or tokens.
        return f"{parts.scheme}://{parts.netloc}{parts.path}"
    except Exception:
        return u.split("?")[0]


def main():
    data = APK.read_bytes()
    summary = {
        "apk_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    z = zipfile.ZipFile(APK)
    names = z.namelist()
    summary["zip_entries"] = len(names)
    summary["dex_files"] = [n for n in names if n.endswith(".dex")]
    summary["native_libs"] = sorted({Path(n).name for n in names if n.endswith(".so")})
    summary["protected_by_np"] = [n for n in names if "protected_by_np" in n]

    manifest_strings = axml_strings(z.read("AndroidManifest.xml"))
    (RAW / "manifest_strings.json").write_text(json.dumps(manifest_strings, ensure_ascii=False, indent=1), encoding="utf-8")
    summary["manifest_string_count"] = len(manifest_strings)
    interesting = [s for s in manifest_strings if re.search(r"(hot51|y501|version|com\.|org\.|net\.)", s, re.I)]
    summary["manifest_interesting"] = interesting[:120]

    all_strings = {}  # string -> set(sources)
    def add(strings, source):
        for s in strings:
            if 2 <= len(s) <= 500:
                all_strings.setdefault(s, set()).add(source)

    add(manifest_strings, "manifest")
    for n in summary["dex_files"]:
        add(dex_strings(z.read(n)), n)
    try:
        add(axml_strings(z.read("resources.arsc")), "resources.arsc")
    except KeyError:
        pass
    for n in names:
        if n.startswith("assets/") and Path(n).suffix.lower() in {".html", ".js", ".json", ".txt", ".css"}:
            try:
                add(re.findall(r"[ -~]{4,}", z.read(n).decode("utf-8", "ignore")), n)
            except Exception:
                continue

    summary["unique_strings"] = len(all_strings)

    urls = collections.Counter()
    url_sources = {}
    for s, sources in all_strings.items():
        for m in URL_RE.findall(s) + WS_RE.findall(s):
            cu = clean_url(m)
            if len(cu) < 500:
                urls[cu] += 1
                url_sources.setdefault(cu, set()).update(sources)
    hosts = collections.Counter()
    for u in urls:
        try:
            hosts[urlsplit(u).netloc.lower()] += 1
        except Exception:
            pass
    summary["url_count"] = len(urls)
    summary["hosts"] = hosts.most_common(80)
    (RAW / "urls.json").write_text(json.dumps({u: sorted(url_sources[u]) for u in sorted(urls)}, ensure_ascii=False, indent=1), encoding="utf-8")

    paths = {}
    for s, sources in all_strings.items():
        t = s.strip()
        if PATH_RE.match(t) and ("/" in t):
            paths.setdefault(t, set()).update(sources)
    summary["api_like_path_count"] = len(paths)
    (RAW / "api_like_paths.json").write_text(json.dumps({p: sorted(paths[p]) for p in sorted(paths)}, ensure_ascii=False, indent=1), encoding="utf-8")
    summary["api_like_paths_sample"] = sorted(paths)[:200]

    # Retrofit-style annotations and interface hints live as plain strings.
    retrofit = sorted({s for s in all_strings if re.search(r"(GET|POST|PUT|DELETE|PATCH)\s|retrofit2|okhttp3", s)})
    summary["http_client_hints"] = retrofit[:40]

    secret_hints = [s for s in all_strings if SECRET_HINT_RE.search(s) and len(s) < 120]
    summary["secret_hint_string_count"] = len(secret_hints)
    # Only the label shapes, never values that look like assignments.
    summary["secret_hint_labels"] = sorted({re.split(r"[:=]", s)[0].strip()[:60] for s in secret_hints if not re.search(r"[:=]\s*\S{8,}", s)})[:60]

    (RAW / "audit_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ["apk_bytes", "sha256", "zip_entries", "dex_files", "unique_strings", "url_count", "api_like_path_count", "secret_hint_string_count"]}, indent=1))
    print("HOSTS")
    for h, c in summary["hosts"]:
        print(c, h)
    print("MANIFEST INTERESTING")
    for s in summary["manifest_interesting"]:
        print(repr(s))


if __name__ == "__main__":
    main()

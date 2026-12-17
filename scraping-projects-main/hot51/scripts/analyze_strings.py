#!/usr/bin/env python3
"""Second pass: manifest attributes + broader API path mining from DEX strings."""
import collections
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from audit_apk import axml_strings, dex_strings, APK, RAW


def manifest_attrs(data):
    strings = axml_strings(data)
    # Walk chunks; start-element chunk type 0x0102.
    pos = 8
    elements = []
    while pos + 8 <= len(data):
        ctype, header_size, size = struct.unpack_from("<HHI", data, pos)
        if size < 8 or pos + size > len(data):
            break
        if ctype == 0x0102:
            # ResXMLTree_node(16) + attrExt: ns, name, attributeStart,
            # attributeSize, attributeCount, idIndex, classIndex, styleIndex
            try:
                _line, _comment, _ns, name_idx, attr_start, attr_size, attr_count, _id_idx = struct.unpack_from("<IIIIHHHH", data, pos + 8)
                name = strings[name_idx] if name_idx < len(strings) else str(name_idx)
                attrs = {}
                base = pos + 16 + attr_start
                for i in range(attr_count):
                    aoff = base + i * attr_size
                    _ans, aname_idx, raw_idx = struct.unpack_from("<III", data, aoff)
                    _vsize, _zero, dtype, vdata = struct.unpack_from("<HBBI", data, aoff + 12)
                    aname = strings[aname_idx] if aname_idx < len(strings) else str(aname_idx)
                    if raw_idx != 0xFFFFFFFF and raw_idx < len(strings):
                        val = strings[raw_idx]
                    elif dtype == 0x03 and vdata < len(strings):
                        val = strings[vdata]
                    elif dtype == 0x10:
                        val = vdata
                    elif dtype == 0x12:
                        val = bool(vdata)
                    else:
                        val = f"type={dtype:#x} data={vdata:#x}"
                    attrs[aname] = val
                elements.append((name, attrs))
            except Exception:
                pass
        pos += size
    return elements


def main():
    z = zipfile.ZipFile(APK)
    elements = manifest_attrs(z.read("AndroidManifest.xml"))
    for name, attrs in elements:
        if name in ("manifest", "uses-sdk", "application"):
            safe = {k: v for k, v in attrs.items() if not re.search(r"key|secret|token|password", k, re.I)}
            print(name, json.dumps(safe, ensure_ascii=False))
    perms = [a.get("name") for n, a in elements if n == "uses-permission"]
    print("permissions", len(perms))
    print(json.dumps(perms, indent=1))
    meta = [(a.get("name")) for n, a in elements if n == "meta-data"]
    print("meta-data names", json.dumps(meta, indent=1))

    all_strings = {}
    for n in z.namelist():
        if n.endswith(".dex"):
            for s in dex_strings(z.read(n)):
                all_strings.setdefault(s, set()).add(n)

    # Path-like strings: slash-separated, mostly lowercase, no spaces.
    path_like = {}
    for s, src in all_strings.items():
        t = s.strip()
        if not (4 <= len(t) <= 160) or " " in t or "://" in t:
            continue
        if re.fullmatch(r"/?[a-z][a-z0-9_\-]*(?:/[A-Za-z0-9_\-\.\{\}]+)+/?", t):
            if re.search(r"(mo/|/mo\b|api|live|room|anchor|user|game|pay|auth|config|banner|gift|wallet|vip|rank|search|follow|notice|activity|install|oauth|token|sms|register|login|version|upload|family|guild|recharge|withdraw|bank|lottery|pk|mic|seat|video|vod|chat|msg|im/|plr|yxcen|h5)", t, re.I):
                path_like[t] = src
    (RAW / "path_like_strings.json").write_text(
        json.dumps({p: sorted(path_like[p]) for p in sorted(path_like)}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("path_like", len(path_like))
    for p in sorted(path_like):
        print(p, sorted(path_like[p]))

    # Host fragments and base-url hints (labels only for secret-ish names).
    hints = sorted({s for s in all_strings if re.fullmatch(r"[A-Za-z0-9_.\-]{3,80}", s) and re.search(r"(base_?url|api_?url|host|domain|endpoint|server_?url|ws_?url|socket)", s, re.I)})
    print("url_hints", json.dumps(hints[:120], indent=1))
    domains = collections.Counter()
    for s in all_strings:
        for m in re.findall(r"\b(?:[a-z0-9\-]+\.)+(?:com|net|org|io|cc|top|xyz|live|app|tv|me|info|site|online|club|vip|pro|fun|asia|in|id|vn|th|br|sg|hk|tw|jp|kr|cn)\b", s.lower()):
            domains[m] += 1
    print("domains")
    for d, c in domains.most_common(60):
        print(c, d)


if __name__ == "__main__":
    main()

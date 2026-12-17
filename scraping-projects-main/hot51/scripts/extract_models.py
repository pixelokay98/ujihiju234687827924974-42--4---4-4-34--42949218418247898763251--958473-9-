#!/usr/bin/env python3
"""Extract app model class fields from DEX class_defs (static, no execution).

Field names that look like credentials (password, txPin, pin, token, secret)
are filtered out before anything is written, so regenerated schema docs can
never carry them. The filter is by name segment, and the count filtered is
printed; values are never read in the first place.
"""
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from audit_apk import dex_strings, read_uleb128, APK, ROOT, RAW


SENSITIVE_SEGMENTS = {"password", "txpin", "pin", "token", "secret"}


def is_sensitive_field(name):
    segments = [s.lower() for s in re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", name)]
    if "".join(segments) in SENSITIVE_SEGMENTS:
        return True
    return any(s in SENSITIVE_SEGMENTS for s in segments)


FILTERED = 0


def parse_dex(data):
    strings = dex_strings(data)
    def ids(offset):
        size, off = struct.unpack_from("<II", data, offset)
        return size, off
    type_size, type_off = ids(64)
    types = []
    for i in range(type_size):
        (desc_idx,) = struct.unpack_from("<I", data, type_off + i * 4)
        types.append(strings[desc_idx])
    field_size, field_off = ids(80)
    fields = []
    for i in range(field_size):
        class_idx, type_idx, name_idx = struct.unpack_from("<HHI", data, field_off + i * 8)
        fields.append((types[class_idx], types[type_idx], strings[name_idx]))
    class_size, class_off = ids(96)
    classes = {}
    for i in range(class_size):
        class_idx, _access, super_idx, _iface, _src, _ann, class_data_off, _static = struct.unpack_from(
            "<IIIIIIII", data, class_off + i * 32)
        name = types[class_idx]
        entry = {"super": types[super_idx] if super_idx != 0xFFFFFFFF else None, "fields": []}
        if class_data_off:
            pos = class_data_off
            static_n, pos = read_uleb128(data, pos)
            inst_n, pos = read_uleb128(data, pos)
            direct_n, pos = read_uleb128(data, pos)
            virtual_n, pos = read_uleb128(data, pos)
            for _group, count in (("static", static_n), ("instance", inst_n)):
                idx = 0
                for _ in range(count):
                    diff, pos = read_uleb128(data, pos)
                    _acc, pos = read_uleb128(data, pos)
                    idx += diff
                    _cls, ftype, fname = fields[idx]
                    if is_sensitive_field(fname):
                        globals()["FILTERED"] += 1
                        continue
                    entry["fields"].append({"name": fname, "type": ftype})
            # Methods are not needed for schema mapping.
        classes[name] = entry
    return classes


def main():
    z = zipfile.ZipFile(APK)
    all_classes = {}
    for n in z.namelist():
        if n.endswith(".dex"):
            for name, entry in parse_dex(z.read(n)).items():
                entry = dict(entry, dex=n)
                all_classes[name] = entry
    app = {k: v for k, v in all_classes.items() if k.startswith("Lcom/example/obs/player/")}
    models = {k: v for k, v in app.items() if "/model/" in k or "/bean/" in k.lower() or re.search(r"(Live|Room|Anchor|Banner|Area|Gift|User|Player|Config|Version|Language|Notice|Rank|Leader)", k)}
    (RAW / "app_classes.json").write_text(json.dumps(app, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAW / "model_classes.json").write_text(json.dumps(models, ensure_ascii=False, indent=1), encoding="utf-8")
    print("app classes", len(app), "model-ish", len(models),
          "sensitive field names filtered", FILTERED)
    by_pkg = {}
    for k in app:
        pkg = "/".join(k.split("/")[:-1])
        by_pkg[pkg] = by_pkg.get(pkg, 0) + 1
    for pkg, c in sorted(by_pkg.items(), key=lambda x: -x[1])[:25]:
        print(c, pkg)
    print("--- model classes with fields ---")
    shown = 0
    for k in sorted(models):
        f = models[k]["fields"]
        if f and "/model/" in k:
            print(k, len(f), [x["name"] for x in f][:30])
            shown += 1
            if shown >= 60:
                break


if __name__ == "__main__":
    main()

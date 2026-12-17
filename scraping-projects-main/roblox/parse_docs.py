#!/usr/bin/env python3
"""Parse Creator Hub domain markdown files into a route inventory JSON."""
import glob, json, re

inventory = {}
for path in sorted(glob.glob("/tmp/domains/*.md")):
    slug = path.split("/")[-1][:-3]
    text = open(path).read()
    base = re.search(r"api_base_url:\s*\"([^\"]+)\"", text)
    name = re.search(r"^name:\s*\"([^\"]+)\"", text, re.M)
    routes = []
    # Split on endpoint headings
    parts = re.split(r"^### (GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) (\S+?)(?:\s+\*\(deprecated\)\*)?\s*$", text, flags=re.M)
    # parts: [pre, method, path, body, method, path, body, ...]
    for i in range(1, len(parts) - 2, 3):
        method, rpath, body = parts[i], parts[i + 1], parts[i + 2]
        # first non-empty line of body = description (until blank or ** marker)
        desc = ""
        for line in body.splitlines():
            line = line.strip()
            if not line:
                if desc:
                    break
                continue
            if line.startswith("**") or line.startswith("```") or line.startswith("|") or line.startswith("#"):
                break
            desc = (desc + " " + line).strip()
            if len(desc) > 200:
                break
        has401 = "`401`" in body or "- `401`" in body
        routes.append({"method": method, "path": rpath, "desc": desc, "doc401": has401})
    inventory[slug] = {
        "name": name.group(1) if name else slug,
        "base": base.group(1) if base else None,
        "routes": routes,
        "count": len(routes),
    }

total = 0
for slug, inv in inventory.items():
    total += inv["count"]
    gets = sum(1 for r in inv["routes"] if r["method"] == "GET")
    print(f"{slug}: {inv['count']} routes ({gets} GET) base={inv['base']}")
print("TOTAL documented routes:", total)
json.dump(inventory, open("/tmp/inventory.json", "w"), indent=1)

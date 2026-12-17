import re, json, os, html, subprocess, concurrent.futures
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
OUT = "/home/hatch/workspace/spotify-scraper/data/premium_prices"
os.makedirs(OUT, exist_ok=True)
sel = open("/tmp/countries.html", encoding="utf-8", errors="replace").read()
locales = sorted(set(re.findall(r'href="/([a-z]{2}(?:-[a-z]{2})?)/"', sel)))
countries = {}
for loc in locales:
    cc = loc.split("-")[0]
    countries.setdefault(cc, loc)
print("countries:", len(countries))

def clean(t):
    return html.unescape(t).replace("\u00a0", " ").strip()

def fetch(cc_loc):
    cc, loc = cc_loc
    url = f"https://www.spotify.com/{loc}/premium/"
    r = subprocess.run(["curl", "-sL", "-m", "30", "-A", UA, "-w", "\n%{http_code}", url],
                       capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if code.strip() != "200" or len(body) < 5000:
        return {"country": cc.upper(), "locale": loc, "status": f"HTTP {code.strip()} len {len(body)}", "plans": []}
    s = clean(body)
    plans = []
    for m in re.finditer(r'"header":"([^"]+)"', s):
        name = m.group(1)
        if "Premium" not in name and name not in ("Standard", "Platinum", "Student", "Duo", "Family"):
            continue
        seg = s[m.start():m.start() + 2200]
        pri = re.search(r'"primaryPriceDescription":"([^"]+)"', seg)
        sec = re.search(r'"secondaryPriceDescription":"([^"]+)"', seg)
        if not pri:
            continue
        plans.append({"plan": name, "primary": pri.group(1), "secondary": sec.group(1) if sec else ""})
    # dedupe by plan name
    seen, uniq = set(), []
    for p in plans:
        if p["plan"] not in seen:
            seen.add(p["plan"]); uniq.append(p)
    title = re.search(r'<title>([^<]+)</title>', s)
    return {"country": cc.upper(), "locale": loc, "status": "OK" if uniq else "NO_PLANS_FOUND",
            "title": title.group(1) if title else "", "plans": uniq}

results = []
with concurrent.futures.ThreadPoolExecutor(10) as ex:
    for res in ex.map(fetch, sorted(countries.items())):
        results.append(res)
results.sort(key=lambda x: x["country"])
json.dump(results, open(os.path.join(OUT, "premium_prices_all.json"), "w"), indent=1, ensure_ascii=False)
ok = [r for r in results if r["status"] == "OK"]
print("OK:", len(ok), "of", len(results))
for r in results:
    if r["status"] != "OK": print("MISS:", r["country"], r["status"])
for r in ok[:5]:
    print(r["country"], [(p["plan"], p["secondary"] or p["primary"]) for p in r["plans"]])

import json, re, csv, os
OUT = "/home/hatch/workspace/spotify-scraper/data/premium_prices"
d = json.load(open(os.path.join(OUT, "premium_prices_all.json")))
ZERO = re.compile(r'(US\$|USD|\$|€|£|CHF|¥|￥|Kč|EGP|COP|₩|₪|₦|₫|₴|₸|лв|zł|Ft|lei|kr\.?|R|Rs|Ksh|GH₵|TSh|USh|LKR|S/)\s?0([.,]0{1,2})?\b'
                  r'|\b0\s?(€|\$|kr\.?|Kč|¥|￥|₩|zł|Ft|лв\.?|RON|US\$|USD)'
                  r'|free for|gratis|kostenlos|gratuit|бесплатн|٠\s', re.I)
MONTHS = re.compile(r'(\d+)\s*(month|months|bulan|mes|meses|mês|monat|mois|miesi|měsíc|hónap|måned|månader|ay|شهر|شهور|ヶ月|개월|месяц|місяц|mese|luni|mjesec|mesec|mėn|mēn|mnd|aylık|m|tháng)', re.I)
CURAMT = re.compile(r'(Rp|RM|₱|₹|THB|₫|US\$|\$|€|£)\s?([0-9][0-9.,]*)')

def classify(text, country):
    t = (text or "").replace("\u200f", "").replace("\u200e", "").strip()
    m = MONTHS.search(t)
    months = int(m.group(1)) if m else None
    if ZERO.search(t):
        return {"intro_type": "GRATIS", "intro_price_text": "0", "intro_months": months}
    cm = CURAMT.search(t)
    return {"intro_type": "BERBAYAR" if cm else "TIDAK_JELAS",
            "intro_price_text": (cm.group(0) if cm else t), "intro_months": months}

rows = []
for r in d:
    for p in r["plans"]:
        if p["plan"] in ("Premium Individual", "Premium Standard"):
            c = classify(p["primary"], r["country"])
            rows.append({"country": r["country"], "plan": p["plan"], **c, "primary_raw": p["primary"]})
            break
with open(os.path.join(OUT, "premium_trials.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["country", "plan", "intro_type", "intro_price_text", "intro_months", "primary_raw"])
    w.writeheader(); w.writerows(rows)
json.dump(rows, open(os.path.join(OUT, "premium_trials.json"), "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(Counter(x["intro_type"] for x in rows))
print("durasi gratis:", Counter(x["intro_months"] for x in rows if x["intro_type"] == "GRATIS"))
print("BERBAYAR:", [(x["country"], x["intro_price_text"], x["intro_months"]) for x in rows if x["intro_type"] == "BERBAYAR"])
print("TIDAK_JELAS:", [(x["country"], x["primary_raw"][:40]) for x in rows if x["intro_type"] == "TIDAK_JELAS"][:10])
print("total:", len(rows))

import json, re, csv, os
OUT = "/home/hatch/workspace/spotify-scraper/data/premium_prices"
data = json.load(open(os.path.join(OUT, "premium_prices_all.json")))
rates = json.load(open("/tmp/rates.json"))["rates"]
CODE3 = re.compile(r'\b(AED|AFN|ALL|AMD|ANG|AOA|ARS|AUD|AWG|AZN|BAM|BBD|BDT|BGN|BHD|BMD|BOB|BRL|BSD|BWP|BYN|BZD|CAD|CDF|CHF|CLP|CNY|COP|CRC|CUP|CVE|CZK|DJF|DKK|DOP|DZD|EGP|ERN|ETB|EUR|FJD|GBP|GEL|GHS|GMD|GNF|GTQ|GYD|HKD|HNL|HRK|HTG|HUF|IDR|ILS|INR|IQD|ISK|JMD|JOD|JPY|KES|KGS|KHR|KMF|KRW|KWD|KZT|LAK|LBP|LKR|LRD|LSL|LYD|MAD|MDL|MGA|MKD|MMK|MNT|MOP|MUR|MVR|MWK|MXN|MYR|MZN|NAD|NGN|NIO|NOK|NPR|NZD|OMR|PAB|PEN|PGK|PHP|PKR|PLN|PYG|QAR|RON|RSD|RUB|RWF|SAR|SCR|SEK|SGD|THB|TJS|TMT|TND|TOP|TRY|TTD|TWD|TZS|UAH|UGX|USD|UYU|UZS|VES|VND|XAF|XCD|XOF|XPF|YER|ZAR|ZMW)\b')
SYMS = [("US$", "USD"), ("HK$", "HKD"), ("NZ$", "NZD"), ("A$", "AUD"), ("C$", "CAD"), ("S$", "SGD"),
        ("NT$", "TWD"), ("R$", "BRL"), ("Rp", "IDR"), ("RM", "MYR"), ("Rs", "PKR"), ("CHF", "CHF"), ("KSh", "KES"), ("￥", "JPY"),
        ("GH₵", "GHS"), ("zł", "PLN"), ("Kč", "CZK"), ("Ft", "HUF"), ("lei", "RON"), ("лв", "BGN"),
        ("€", "EUR"), ("£", "GBP"), ("₹", "INR"), ("¥", "JPY"), ("₩", "KRW"), ("฿", "THB"),
        ("₱", "PHP"), ("₫", "VND"), ("₴", "UAH"), ("₺", "TRY"), ("₽", "RUB"), ("₸", "KZT"),
        ("₾", "GEL"), ("₼", "AZN"), ("₦", "NGN"), ("₪", "ILS"), ("$", "USD")]
ARABIC = [("د.إ", "AED"), ("ر.س", "SAR"), ("ر.ق", "QAR"), ("د.ك", "KWD"), ("د.ب", "BHD"),
          ("ر.ع", "OMR"), ("د.ا", "JOD"), ("ج.م", "EGP"), ("د.م.", "MAD"), ("د.ت", "TND"),
          ("د.ج", "DZD"), ("ل.ل", "LBP")]
KR_BY_COUNTRY = {"NO": "NOK", "SE": "SEK", "DK": "DKK", "IS": "ISK"}

def parse_amount(t):
    m = re.search(r'\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?|\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+[.,]\d{1,2}|\d+', t)
    if not m: return None
    raw = m.group(0)
    if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d{1,2})?', raw):
        raw = raw.replace(".", "").replace(",", ".")
    elif re.fullmatch(r'\d{1,3}(,\d{3})+(\.\d{1,2})?', raw):
        raw = raw.replace(",", "")
    elif "," in raw and "." not in raw:
        raw = raw.replace(",", ".")
    try: return float(raw)
    except Exception: return None

def parse_price(text, country):
    t = text.replace("\u200f", "").replace("\u200e", "").strip()
    amount = parse_amount(t)
    code = None
    cm = CODE3.search(t)
    if cm: code = cm.group(1)
    bare_dollar = False
    if not code:
        for s, c in ARABIC + SYMS:
            if s in t: code = c; bare_dollar = (s == "$"); break
    if bare_dollar and country != "US":
        code = {"AU": "AUD", "CA": "CAD", "SG": "SGD", "HK": "HKD", "NZ": "NZD", "MX": "MXN", "TW": "TWD", "AR": "ARS", "CL": "CLP", "UY": "UYU",
                "DO": "DOP", "JM": "JMD", "TT": "TTD", "BZ": "BZD", "BS": "BSD", "BB": "BBD",
                "GY": "GYD", "SR": "SRD", "AW": "AWG", "AG": "XCD", "LC": "XCD", "VC": "XCD",
                "GD": "XCD", "KN": "XCD", "DM": "XCD", "PR": "USD", "GU": "USD", "VI": "USD",
                "EC": "USD", "SV": "USD", "PA": "USD", "ZW": "USD", "MH": "USD", "FM": "USD",
                "PW": "USD", "MP": "USD", "AS": "USD", "BQ": "USD", "CU": "USD", "TC": "USD",
                "VG": "USD", "KY": "KYD", "BM": "BMD", "FK": "FKP", "SH": "SHP"}.get(country, code)
    if not code and "kr" in t: code = KR_BY_COUNTRY.get(country)
    if not code and country == "ZA" and re.search(r'\bR\s?\d', t): code = "ZAR"
    return amount, code, t

rows = []
for r in data:
    for p in r["plans"]:
        text = p["secondary"] or p["primary"]
        amount, code, raw = parse_price(text, r["country"])
        usd = round(amount / rates[code], 2) if (amount is not None and code in rates) else None
        rows.append({"country": r["country"], "plan": p["plan"], "amount": amount,
                     "currency": code, "usd_approx": usd, "raw": raw})
with open(os.path.join(OUT, "premium_prices.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["country", "plan", "amount", "currency", "usd_approx", "raw"])
    w.writeheader(); w.writerows(rows)
json.dump(rows, open(os.path.join(OUT, "premium_prices_parsed.json"), "w"), indent=1, ensure_ascii=False)
ind = [x for x in rows if x["plan"] in ("Premium Individual", "Premium Standard") and x["usd_approx"]]
ind.sort(key=lambda x: x["usd_approx"])
print("rows:", len(rows), "| individual parsed w/ USD:", len(ind), "| no-currency rows:", sum(1 for x in rows if not x['currency']))
print("CHEAPEST:", [(x["country"], x["amount"], x["currency"], x["usd_approx"]) for x in ind[:8]])
print("PRICIEST:", [(x["country"], x["amount"], x["currency"], x["usd_approx"]) for x in ind[-8:]])
for cc in ("ID", "US", "GB", "JP", "BR", "IN", "CO", "NG", "EG", "TR", "PK"):
    print(cc, [(x["plan"], x["amount"], x["currency"], x["usd_approx"]) for x in rows if x["country"] == cc][:4])

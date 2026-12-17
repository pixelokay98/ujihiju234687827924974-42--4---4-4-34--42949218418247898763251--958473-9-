#!/usr/bin/env python3
"""Pornhub public webmasters API harvester (metadata only, no login, no video files).

Phases: categories, tags, stars, stars_detailed, videos (female-only
categories, deep per-category), sitemaps (URL universe). Resumable via data/state.json;
markers advance only after verified write. Stops cleanly on HTTP 429.
"""
import argparse, gzip, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

BASE = "https://www.pornhub.com"
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
      "Accept": "application/json"}
DELAY = 1.2
MAX_PAGE = 280          # search repeats last page beyond ~260-280 (measured)
# Videos phase focus (user request 2026-12-11): female-only categories only.
# Names verified against data/categories.json (243 official categories);
# core categories first, then every *-lesbian subcategory except
# futanari/trans variants. General mixed orderings are dropped.
FEMALE_ONLY_CATEGORIES = [
    "lesbian", "solo-female", "masturbation", "squirt", "female-orgasm",
    "fingering", "scissoring", "sapphic",
    "amateur-lesbian", "anal-lesbian", "arab-lesbian", "asian-lesbian",
    "bbw-lesbian", "big-ass-lesbian", "big-tits-lesbian", "blonde-lesbian",
    "brazilian-lesbian", "butch-lesbian", "cartoon-lesbian",
    "cartoon-uncensored-lesbian", "celebrity-lesbian", "cosplay-lesbian",
    "cunnilingus-lesbian", "dom-sub-lesbian", "ebony-lesbian",
    "face-sitting-lesbian", "feet-lesbian", "femme-lesbian",
    "fetish-lesbian", "fingering-lesbian", "first-time-lesbian",
    "fisting-lesbian", "gaming-lesbian", "girlfriend-experience-lesbian",
    "group-sex-lesbian", "hairy-pussy-lesbian", "hentai-lesbian",
    "hentai-uncensored-lesbian", "indian-lesbian", "interracial-lesbian",
    "latina-lesbian", "lingerie-lesbian", "massage-lesbian", "milf-lesbian",
    "mommy-lesbian", "orgasm-lesbian", "passionate-lesbian",
    "pillow-princess-lesbian", "pissing-lesbian", "podcast-lesbian",
    "pov-lesbian", "pussy-licking-lesbian", "reaction-lesbian",
    "reality-lesbian", "role-play-lesbian", "romantic-lesbian",
    "scissoring-lesbian", "sfw-lesbian", "shaved-pussy-lesbian",
    "small-tits-lesbian", "solo-female-lesbian", "squirt-lesbian",
    "strap-on-lesbian", "stud-lesbian", "threesome-lesbian", "toys-lesbian",
    "tribbing-lesbian", "virtual-reality-lesbian", "webcam-lesbian",
    "wlw-women-love-women-lesbian",
]

def is_repeat_page(first_id, prev_first_id):
    """Search repeats the last page past its cap: same first video_id."""
    return first_id is not None and prev_first_id is not None and first_id == prev_first_id

class RateLimited(Exception):
    pass

def fetch(url, timeout=60, retries=4, expect_json=True):
    """GET with bounded retry on HTML interstitial / network errors. 429 -> RateLimited."""
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read(); ct = r.headers.get("content-type", "")
            if expect_json and "json" not in ct:
                last = f"HTML interstitial ({len(body)} bytes)"
                time.sleep(3 + attempt * 3); continue
            return body
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise RateLimited(f"429 at {url} retry-after={e.headers.get('Retry-After')}")
            last = f"HTTP {e.code}"
            if e.code in (403, 404):
                raise RuntimeError(f"{last} at {url}")
            time.sleep(3 + attempt * 3)
        except Exception as e:  # URLError, RemoteDisconnected, timeout, reset...
            last = f"{type(e).__name__}: {e}"
            time.sleep(3 + attempt * 3)
    raise RuntimeError(f"failed {url}: {last}")

def fetch_json(url, **kw):
    return json.loads(fetch(url, **kw).decode("utf-8", "replace"))

def load_state():
    p = os.path.join(DATA, "state.json")
    if os.path.exists(p):
        with open(p) as f: return json.load(f)
    return {"done_units": [], "counts": {}, "failed": [], "last_error": None}

def save_state(st):
    os.makedirs(DATA, exist_ok=True)
    tmp = os.path.join(DATA, "state.json.tmp")
    with open(tmp, "w") as f: json.dump(st, f)
    os.replace(tmp, os.path.join(DATA, "state.json"))

def append_jsonl(name, rows):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, name), "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def existing_ids(name, key):
    p = os.path.join(DATA, name); ids = set()
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            for line in f:
                try: ids.add(json.loads(line)[key])
                except Exception: pass
    return ids

class Harvester:
    def __init__(self, delay=DELAY):
        self.st = load_state(); self.delay = delay
        self.done = set(self.st["done_units"])

    def unit(self, name, fn):
        if name in self.done:
            return
        try:
            n = fn()
        except RateLimited as e:
            self.st["last_error"] = str(e); save_state(self.st); raise
        except Exception as e:
            self.st["failed"].append({"unit": name, "error": str(e), "at": int(time.time())})
            self.st["last_error"] = str(e); save_state(self.st)
            print(f"FAIL {name}: {e}", flush=True); return
        self.done.add(name); self.st["done_units"] = sorted(self.done)
        self.st["counts"][name] = n; save_state(self.st)
        print(f"OK {name}: {n}", flush=True)
        time.sleep(self.delay)

    # --- phases ---
    def ph_categories(self):
        def go():
            d = fetch_json(f"{BASE}/webmasters/categories")
            rows = d["categories"]
            with open(os.path.join(DATA, "categories.json"), "w") as f: json.dump(rows, f, ensure_ascii=False)
            return len(rows)
        self.unit("categories", go)

    def ph_tags(self):
        for ch in "abcdefghijklmnopqrstuvwxyz0123456789":
            def go(ch=ch):
                d = fetch_json(f"{BASE}/webmasters/tags?list={ch}", timeout=180)
                tags = d.get("tags", [])
                with gzip.open(os.path.join(DATA, f"tags_{ch}.json.gz"), "wt", encoding="utf-8") as f:
                    json.dump(tags, f, ensure_ascii=False)
                return len(tags)
            self.unit(f"tags:{ch}", go)

    def ph_stars(self):
        def go():
            d = fetch_json(f"{BASE}/webmasters/stars", timeout=120)
            rows = [s["star"] for s in d["stars"]]
            append_jsonl("stars.jsonl", rows); return len(rows)
        self.unit("stars", go)
        def go2():
            d = fetch_json(f"{BASE}/webmasters/stars_detailed", timeout=300)
            rows = [s["star"] for s in d["stars"]]
            append_jsonl("stars_detailed.jsonl", rows); return len(rows)
        self.unit("stars_detailed", go2)

    def _videos_page(self, params, seen):
        qs = urllib.parse.urlencode(params)
        d = fetch_json(f"{BASE}/webmasters/search?{qs}")
        vids = d.get("videos", [])
        rows = [v for v in vids if v["video_id"] not in seen]
        for v in rows: seen.add(v["video_id"])
        append_jsonl("videos.jsonl", rows)
        return len(rows), len(vids), (vids[0]["video_id"] if vids else None)

    def ph_videos(self):
        # Female-only focus: deep per-category harvest until unique pages
        # run out (short/empty page or repeated last page), cap MAX_PAGE.
        seen = existing_ids("videos.jsonl", "video_id")
        print(f"videos: {len(seen)} already on disk", flush=True)
        official = set()
        p = os.path.join(DATA, "categories.json")
        if os.path.exists(p):
            with open(p) as f: official = {c["category"] for c in json.load(f)}
        cats = [c for c in FEMALE_ONLY_CATEGORIES if not official or c in official]
        missing = [c for c in FEMALE_ONLY_CATEGORIES if official and c not in official]
        if missing:
            print(f"videos: WARNING categories not in official list, skipped: {missing}", flush=True)
        print(f"videos: {len(cats)} female-only categories, deep to page {MAX_PAGE}", flush=True)
        for cat in cats:
            prev_first = None
            for page in range(1, MAX_PAGE + 1):
                name = f"videos:cat:{cat}:{page}"
                if name in self.done: continue
                holder = {}
                def go(cat=cat, page=page, holder=holder):
                    n, total, first = self._videos_page({"category": cat, "page": page}, seen)
                    holder["total"] = total; holder["first"] = first; return n
                self.unit(name, go)
                if "total" not in holder: continue  # failed unit, recorded; try next page
                if is_repeat_page(holder["first"], prev_first):
                    print(f"videos: {cat} repeats last page at {page}, stopping", flush=True)
                    break
                prev_first = holder["first"]
                if holder["total"] < 30: break

    def ph_sitemaps(self):
        def go_index():
            body = fetch(f"{BASE}/sitemaps.xml", expect_json=False).decode("utf-8", "ignore")
            locs = re.findall(r"<loc>(.*?)</loc>", body)
            with open(os.path.join(DATA, "sitemap_index.json"), "w") as f: json.dump(locs, f)
            return len(locs)
        self.unit("sitemaps:index", go_index)
        with open(os.path.join(DATA, "sitemap_index.json")) as f: locs = json.load(f)
        for loc in locs:
            fname = loc.rsplit("/", 1)[-1].replace(".xml", "")
            def go(loc=loc, fname=fname):
                body = fetch(loc, timeout=180, expect_json=False).decode("utf-8", "ignore")
                urls = re.findall(r"<loc>(.*?)</loc>", body)
                with gzip.open(os.path.join(DATA, "sitemaps", fname + ".txt.gz"), "wt") as f:
                    f.write("\n".join(urls))
                return len(urls)
            os.makedirs(os.path.join(DATA, "sitemaps"), exist_ok=True)
            self.unit(f"sitemap:{fname}", go)

    def run(self, phases):
        os.makedirs(DATA, exist_ok=True)
        for ph in phases:
            print(f"=== phase {ph} ===", flush=True)
            getattr(self, f"ph_{ph}")()
            with open(os.path.join(DATA, f"{ph}.done"), "w") as f:
                f.write(str(int(time.time())))
        print("ALL DONE", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all",
                    choices=["all", "categories", "tags", "stars", "videos", "sitemaps"])
    ap.add_argument("--delay", type=float, default=DELAY)
    a = ap.parse_args()
    phases = ["categories", "tags", "stars", "videos", "sitemaps"] if a.phase == "all" else [a.phase]
    try:
        Harvester(a.delay).run(phases)
    except RateLimited as e:
        print(f"RATE LIMITED, stopping cleanly: {e}", flush=True); sys.exit(2)

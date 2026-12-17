#!/usr/bin/env python3
"""
Panen Reddit Indonesia menyeluruh lewat Arctic Shift API.

Fase A: enumerasi subreddit bertema Indonesia (subreddits/search, prefix).
Fase B: estimasi jumlah post & komentar per subreddit (aggregate tahunan).
Fase C: panen semua post & komentar per subreddit, per jendela bulan,
        resumable via marker data/.done/<sub>__<kind>__<YYYY-MM>.done

Hanya memakai stdlib. Aman dijalankan ulang kapan pun.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "https://arctic-shift.photon-reddit.com"
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
DONE_DIR = os.path.join(DATA, ".done")
POSTS_DIR = os.path.join(DATA, "posts")
COMMENTS_DIR = os.path.join(DATA, "comments")
SUBS_FILE = os.path.join(DATA, "subreddits_indonesia.jsonl")
PLAN_FILE = os.path.join(DATA, "harvest_plan.json")
UA = {"User-Agent": "reddit-scraper-harvest/1.0 (research archive)"}

PREFIXES = [
    "indonesia", "indo", "jakarta", "bandung", "surabaya", "bali", "jawa",
    "java", "sunda", "betawi", "minang", "batak", "aceh", "medan",
    "semarang", "jogja", "yogyakarta", "solo", "malang", "bogor", "depok",
    "bekasi", "tangerang", "makassar", "palembang", "pontianak",
    "banjarmasin", "balikpapan", "manado", "denpasar", "sumatra",
    "sumatera", "kalimantan", "sulawesi", "papua",
]

SLEEP = 1.0          # jeda antar request (detik)
REQ_TIMEOUT = 120    # timeout per request search (detik)
AGG_TIMEOUT = 75     # timeout per request aggregate (detik)


def log(msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"[{ts}] {msg}", flush=True)


class RateLimited(Exception):
    def __init__(self, wait):
        self.wait = wait


class Timeout422(Exception):
    pass


def fetch(path, params, timeout=REQ_TIMEOUT):
    """GET JSON dari Arctic Shift. Return dict respons.
    Raise RateLimited (429) / Timeout422 (422) / urllib errors."""
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            wait = 60
            try:
                reset = e.headers.get("X-RateLimit-Reset")
                if reset:
                    wait = max(5, min(300, int(float(reset))))
            except Exception:
                pass
            raise RateLimited(wait)
        if e.code == 422:
            raise Timeout422(f"422 on {path} {params}")
        raise


def fetch_retry(path, params, timeout=REQ_TIMEOUT, retries=4):
    """fetch dengan retry untuk 429 (tunggu) dan error jaringan/5xx."""
    attempt = 0
    while True:
        try:
            return fetch(path, params, timeout=timeout)
        except RateLimited as rl:
            log(f"  429 rate limit, tunggu {rl.wait}s")
            time.sleep(rl.wait)
            attempt += 1
            if attempt > retries + 4:
                raise
        except Timeout422:
            raise
        except Exception as e:
            attempt += 1
            if attempt > retries:
                raise
            log(f"  error {type(e).__name__}: {e}; retry {attempt}/{retries}")
            time.sleep(5 * attempt)


# ---------------------------------------------------------------- Fase A
def phase_a():
    if os.path.exists(SUBS_FILE) and os.path.getsize(SUBS_FILE) > 0:
        subs = [json.loads(l) for l in open(SUBS_FILE, encoding="utf-8")]
        log(f"Fase A: sudah ada {len(subs)} subreddit di {SUBS_FILE}, lewati.")
        return subs

    found = {}  # display_name.lower() -> record

    def add(records):
        for r in records:
            name = (r.get("display_name") or "").strip()
            if name:
                found.setdefault(name.lower(), r)

    for prefix in PREFIXES:
        before = None
        pages = 0
        page_limit = 1000
        while True:
            params = {"subreddit_prefix": prefix, "limit": page_limit,
                      "sort_type": "subscribers", "sort": "desc"}
            if before is not None:
                params["before"] = before
            try:
                resp = fetch_retry("/api/subreddits/search", params)
            except Timeout422:
                if page_limit <= 25:
                    log(f"Fase A: prefix '{prefix}' 422 pada limit minimum, "
                        f"halaman ini dilewati")
                    break
                page_limit = max(25, page_limit // 4)
                log(f"Fase A: prefix '{prefix}' 422, turunkan limit ke "
                    f"{page_limit} dan ulangi halaman")
                time.sleep(5)
                continue
            data = resp.get("data") or []
            add(data)
            pages += 1
            log(f"Fase A: prefix '{prefix}' halaman {pages}: "
                f"+{len(data)} (total unik {len(found)})")
            if len(data) < page_limit:
                break
            last = data[-1].get("created_utc")
            if not last or last == before:
                break
            before = last
            time.sleep(SLEEP)
        time.sleep(SLEEP)

    # Jaminan r/indonesia tercakup (nama persis)
    if "indonesia" not in found:
        resp = fetch_retry("/api/subreddits/search", {"subreddit": "indonesia"})
        add(resp.get("data") or [])
        log("Fase A: r/indonesia ditambahkan via pencarian nama persis.")

    subs = sorted(found.values(),
                  key=lambda r: -(r.get("subscribers") or 0))
    with open(SUBS_FILE, "w", encoding="utf-8") as f:
        for r in subs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    log(f"Fase A SELESAI: {len(subs)} subreddit Indonesia unik -> {SUBS_FILE}")
    return subs


# ---------------------------------------------------------------- Fase B
def aggregate_total(kind, sub):
    """Jumlah total via aggregate tahunan. Return (total|None, buckets)."""
    path = f"/api/{kind}/search/aggregate"
    params = {"subreddit": sub, "aggregate": "created_utc",
              "frequency": "year", "after": 1117584000,
              "before": int(time.time())}
    for attempt in range(2):
        try:
            resp = fetch(path, params, timeout=AGG_TIMEOUT)
            buckets = resp.get("data") or []
            total = 0
            for b in buckets:
                if isinstance(b, dict):
                    if "count" in b:
                        try:
                            total += int(b["count"] or 0)
                        except (TypeError, ValueError):
                            pass
                    else:
                        total += sum(v for k, v in b.items()
                                     if isinstance(v, (int, float))
                                     and k not in ("created_utc", "date", "year"))
            return total, buckets
        except RateLimited as rl:
            log(f"  aggregate {kind} r/{sub}: 429, tunggu {rl.wait}s")
            time.sleep(rl.wait)
        except Timeout422:
            log(f"  aggregate {kind} r/{sub}: 422 timeout (percobaan {attempt+1})")
            time.sleep(5)
        except Exception as e:
            log(f"  aggregate {kind} r/{sub}: {type(e).__name__} {e}")
            time.sleep(5)
    return None, []


def phase_b(subs):
    plan = {}
    if os.path.exists(PLAN_FILE):
        try:
            plan = json.load(open(PLAN_FILE, encoding="utf-8"))
        except Exception:
            plan = {}
    entries = plan.get("subreddits", {})

    todo = [s for s in subs
            if (s.get("display_name") or "").lower() not in entries]
    log(f"Fase B: {len(entries)} sudah terestimasi, {len(todo)} tersisa.")
    for s in todo:
        name = s.get("display_name")
        key = name.lower()
        p_total, p_buckets = aggregate_total("posts", name)
        time.sleep(0.7)
        c_total, c_buckets = aggregate_total("comments", name)
        entries[key] = {
            "subreddit": name,
            "subscribers": s.get("subscribers"),
            "created_utc": s.get("created_utc"),
            "posts_total_est": p_total,
            "comments_total_est": c_total,
            "posts_by_year": p_buckets,
            "comments_by_year": c_buckets,
            "status": "ok" if (p_total is not None and c_total is not None)
                      else "unknown",
        }
        plan["subreddits"] = entries
        plan["totals"] = {
            "posts_est": sum(e["posts_total_est"] or 0
                             for e in entries.values()),
            "comments_est": sum(e["comments_total_est"] or 0
                                for e in entries.values()),
            "unknown_subs": sum(1 for e in entries.values()
                                if e["status"] == "unknown"),
            "subreddits": len(entries),
        }
        with open(PLAN_FILE, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=1)
        log(f"Fase B: r/{name} posts={p_total} comments={c_total} "
            f"({len(entries)}/{len(subs)})")
        time.sleep(0.7)
    log(f"Fase B SELESAI: estimasi total posts={plan['totals']['posts_est']} "
        f"comments={plan['totals']['comments_est']} "
        f"unknown={plan['totals']['unknown_subs']}")
    return plan


# ---------------------------------------------------------------- Fase C
def month_windows(start_ts, end_ts):
    """Hasilkan (label 'YYYY-MM', after_epoch, before_epoch) per bulan."""
    d = datetime.fromtimestamp(start_ts, tz=timezone.utc)
    d = d.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    while True:
        after = int(d.timestamp())
        if after >= end_ts:
            break
        if d.month == 12:
            nxt = d.replace(year=d.year + 1, month=1)
        else:
            nxt = d.replace(month=d.month + 1)
        before = min(int(nxt.timestamp()), end_ts)
        yield d.strftime("%Y-%m"), after, before
        d = nxt


def fetch_window(kind, sub, after, before, seen):
    """Ambil semua item satu jendela (dengan paging). Return list item baru.
    Raise Timeout422 bila server timeout (pemanggil membagi jendela)."""
    items = []
    cur_after = after
    for _page in range(500):
        params = {"subreddit": sub, "after": cur_after, "before": before,
                  "limit": "auto", "sort": "asc"}
        resp = fetch_retry(f"/api/{kind}/search", params)
        data = resp.get("data") or []
        new = 0
        last_created = cur_after
        for it in data:
            iid = it.get("id")
            if iid and iid not in seen:
                seen.add(iid)
                items.append(it)
                new += 1
            cu = it.get("created_utc")
            if cu and cu > last_created:
                last_created = cu
        if not data or new == 0:
            break
        if len(data) < 100:
            break
        cur_after = last_created
        time.sleep(SLEEP)
    return items


def harvest_window(kind, sub, after, before, seen, depth=0):
    """Seperti fetch_window, tapi membagi jendela bila 422.
    Return None bila jendela gagal karena error jaringan setelah semua
    retry (pemanggil melewatinya TANPA menandai .done, jadi jendela itu
    akan dicoba lagi di run berikutnya) — worker tidak boleh mati karenanya."""
    try:
        return fetch_window(kind, sub, after, before, seen)
    except Timeout422:
        if before - after <= 86400 or depth > 6:
            log(f"  422 tak teratasi r/{sub} {kind} "
                f"{after}-{before}, jendela dilewati")
            return []
        mid = (after + before) // 2
        log(f"  422 r/{sub} {kind}: bagi jendela "
            f"{after}-{before} di {mid}")
        left = harvest_window(kind, sub, after, mid, seen, depth + 1)
        time.sleep(SLEEP)
        right = harvest_window(kind, sub, mid, before, seen, depth + 1)
        if left is None or right is None:
            return None
        return left + right
    except Exception as e:
        log(f"  JENDELA GAGAL r/{sub} {kind} {after}-{before}: "
            f"{type(e).__name__} {e} — dilewati, coba lagi di run berikut")
        time.sleep(30)
        return None


def count_lines(path):
    if not os.path.exists(path):
        return 0
    with open(path, "rb") as f:
        return sum(1 for _ in f)


def _bucket_year(b):
    v = b.get("created_utc")
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v, tz=timezone.utc).year
    if isinstance(v, str):
        try:
            return int(v[:4])
        except ValueError:
            try:
                return datetime.fromtimestamp(int(v), tz=timezone.utc).year
            except (ValueError, OSError):
                return None
    return None


def _active_years(entry, kind):
    """Set tahun yang bucket agregatnya > 0 untuk jenis ini; None bila
    estimasi tidak tersedia (status unknown) -> jangan lewati apa pun."""
    if not entry or entry.get("status") != "ok":
        return None
    years = set()
    for b in entry.get(f"{kind}_by_year") or []:
        if not isinstance(b, dict):
            continue
        try:
            c = int(b.get("count") or 0)
        except (TypeError, ValueError):
            c = 0
        if c > 0:
            y = _bucket_year(b)
            if y:
                years.add(y)
    return years


def phase_c(subs):
    os.makedirs(DONE_DIR, exist_ok=True)
    os.makedirs(POSTS_DIR, exist_ok=True)
    os.makedirs(COMMENTS_DIR, exist_ok=True)
    now = int(time.time())
    epoch0 = int(datetime(2005, 6, 1, tzinfo=timezone.utc).timestamp())
    plan_entries = {}
    if os.path.exists(PLAN_FILE):
        try:
            plan_entries = json.load(
                open(PLAN_FILE, encoding="utf-8")).get("subreddits", {})
        except Exception:
            plan_entries = {}

    for s in subs:
        name = s.get("display_name")
        if not name:
            continue
        try:
            _phase_c_one_sub(s, name, plan_entries, now, epoch0)
        except Exception as e:
            log(f"SUBREDDIT GAGAL r/{name}: {type(e).__name__} {e} — "
                f"lanjut ke subreddit berikutnya")
            time.sleep(30)


def _phase_c_one_sub(s, name, plan_entries, now, epoch0):
        start = int(s.get("created_utc") or epoch0)
        start = max(start - 86400, epoch0)  # buffer 1 hari pra-pembuatan
        entry = plan_entries.get(name.lower())
        for kind, outdir in (("posts", POSTS_DIR), ("comments", COMMENTS_DIR)):
            outpath = os.path.join(outdir, f"{name}.jsonl")
            cum = count_lines(outpath)
            active = _active_years(entry, kind)
            for label, after, before in month_windows(start, now):
                if active is not None:
                    y = int(label[:4])
                    # Lewati bulan yang tahunnya (dan tahun tetangga, untuk
                    # keamanan pergeseran bucket) nol semua menurut agregat.
                    if not any(yy in active for yy in (y - 1, y, y + 1)):
                        continue
                marker = os.path.join(
                    DONE_DIR, f"{name}__{kind}__{label}.done")
                if os.path.exists(marker):
                    continue
                seen = set()
                items = harvest_window(kind, name, after, before, seen)
                if items is None:
                    # Jendela gagal karena jaringan: JANGAN tandai .done,
                    # lanjut ke jendela berikutnya; run berikutnya mencoba lagi.
                    log(f"  LEWATI jendela r/{name} {kind} {label} "
                        f"(gagal jaringan, belum .done)")
                    time.sleep(SLEEP)
                    continue
                if items:
                    with open(outpath, "a", encoding="utf-8") as f:
                        for it in items:
                            f.write(json.dumps(it, ensure_ascii=False) + "\n")
                    cum += len(items)
                with open(marker, "w") as f:
                    f.write(f"{len(items)}\n")
                log(f"DONE {kind} r/{name} {label}: +{len(items)} "
                    f"(kumulatif file {cum})")
                time.sleep(SLEEP)
        log(f"SUBREDDIT SELESAI: r/{name}")


def main():
    os.makedirs(DATA, exist_ok=True)
    log("=== Panen Reddit Indonesia dimulai ===")
    subs = phase_a()
    phase_b(subs)
    phase_c(subs)
    log("=== SEMUA FASE SELESAI ===")


if __name__ == "__main__":
    main()

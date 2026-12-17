#!/usr/bin/env python3
"""Cosplaytele full-harvest scraper (metadata only, no media downloads).

Phases (separate, resumable, dedupe by id):
  posts      WP REST /wp-json/wp/v2/posts, full payload -> data/posts.jsonl
  taxonomies WP REST categories + tags, full payload
             -> data/categories.jsonl, data/tags.jsonl
  telegram   Public preview https://t.me/s/cosplaytele2, backward
             pagination ?before=<id> -> data/telegram_posts.jsonl
  media      WP REST /wp-json/wp/v2/media with trimmed _fields
             -> data/media.jsonl
  all        posts -> taxonomies -> telegram -> media

Hard rules:
  * HTTP 429 or a block (403) stops the whole run cleanly ("STOP 429" /
    "STOP BLOCKED" in the log) without corrupting state.
  * Realistic network errors (RemoteDisconnected, IncompleteRead,
    timeouts, resets) get a bounded retry, then the unit is recorded in
    data/failed_items.jsonl and the phase ends with its marker intact.
  * A page marker advances only after the page's items are written,
    flushed and fsynced.
"""

import argparse
import html as html_lib
import http.client
import json
import os
import re
import sys
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "https://cosplaytele.com"
WP = BASE + "/wp-json/wp/v2"
TG_BASE = "https://t.me/s/cosplaytele2"
CHANNEL = "cosplaytele2"

MEDIA_FIELDS = "id,date,slug,source_url,mime_type,alt_text,post,media_details"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Accept": "application/json, text/html;q=0.9, */*;q=0.5",
}

TIMEOUT = 45
RETRIES = 3
# Egress stalls (connection hangs until timeout) killed whole runs:
# a single FetchFailed used to break the phase, so each watchdog
# relaunch advanced only a few pages (2026-12-10). Retry the same
# unit patiently instead; StopHarvest (429/403) still stops at once.
STALL_RETRIES = 40
STALL_SLEEP = 20
DEFAULT_DELAY = 0.7

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
STATE_PATH = os.path.join(DATA_DIR, "harvest_state.json")
FAILED_PATH = os.path.join(DATA_DIR, "failed_items.jsonl")

POSTS_OUT = os.path.join(DATA_DIR, "posts.jsonl")
CATEGORIES_OUT = os.path.join(DATA_DIR, "categories.jsonl")
TAGS_OUT = os.path.join(DATA_DIR, "tags.jsonl")
TELEGRAM_OUT = os.path.join(DATA_DIR, "telegram_posts.jsonl")
MEDIA_OUT = os.path.join(DATA_DIR, "media.jsonl")


class StopHarvest(Exception):
    """Raised on HTTP 429 / block: stop everything, cleanly."""


class FetchFailed(Exception):
    """Raised when a unit fails after all retries."""


def log(msg):
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    print(f"[{ts}] {msg}", flush=True)


# ---------------------------------------------------------------- fetch

def fetch_bytes(url, retries=RETRIES, opener=None):
    """Return (body_bytes, headers). Raises StopHarvest on 429/403,
    FetchFailed after bounded retries on network/other errors."""
    open_fn = opener or urllib.request.urlopen
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with open_fn(req, timeout=TIMEOUT) as resp:
                return resp.read(), resp.headers
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                raise StopHarvest(f"STOP 429 at {url}")
            if exc.code == 403:
                raise StopHarvest(f"STOP BLOCKED 403 at {url}")
            last = exc
        except (urllib.error.URLError, http.client.HTTPException,
                ConnectionError, TimeoutError, OSError) as exc:
            last = exc
        if attempt < retries:
            time.sleep(2 * attempt)
    raise FetchFailed(f"{url} failed after {retries} tries: {last!r}")


def fetch_resilient(url):
    """fetch_bytes with patient retries on network stalls.

    Only FetchFailed (timeout/reset after bounded retries) is retried,
    up to STALL_RETRIES times with STALL_SLEEP between attempts.
    StopHarvest (429/403) propagates immediately."""
    for attempt in range(1, STALL_RETRIES + 1):
        try:
            return fetch_bytes(url)
        except FetchFailed as exc:
            if attempt >= STALL_RETRIES:
                raise
            log(f"[fetch] stall {attempt}/{STALL_RETRIES}: {exc}; "
                f"retrying in {STALL_SLEEP}s")
            time.sleep(STALL_SLEEP)


# ---------------------------------------------------------------- storage

def load_ids(path, key="id"):
    """Load the set of saved ids from a JSONL file (rebuilds the marker
    from disk when the state file and the disk disagree)."""
    ids = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    ids.add(json.loads(line)[key])
                except (json.JSONDecodeError, KeyError):
                    continue
    return ids


def count_lines(path):
    if not os.path.exists(path):
        return 0
    with open(path, "rb") as fh:
        return sum(1 for _ in fh)


def append_jsonl(path, obj, fh=None):
    line = json.dumps(obj, ensure_ascii=False) + "\n"
    if fh is not None:
        fh.write(line)
        return
    with open(path, "a", encoding="utf-8") as out:
        out.write(line)


def record_failed(phase, unit, reason):
    append_jsonl(FAILED_PATH, {
        "phase": phase,
        "unit": unit,
        "reason": str(reason),
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    log(f"[{phase}] FAILED unit {unit}: {reason}")


def load_state():
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, encoding="utf-8") as fh:
                return json.load(fh)
        except json.JSONDecodeError:
            log("state file corrupt; rebuilding from disk")
    return {"phases": {}}


def save_state(state):
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
    os.replace(tmp, STATE_PATH)


# ---------------------------------------------------------------- telegram parsing

_VIEWS_RE = re.compile(r"tgme_widget_message_views\">([^<]+)<")
_TIME_RE = re.compile(r"<time[^>]*datetime=\"([^\"]+)\"")
_TEXT_RE = re.compile(
    r"tgme_widget_message_text[^\"]*\"[^>]*>(.*?)</div>", re.S)
_REACTION_RE = re.compile(
    r"<span class=\"tgme_reaction\">(.*?)</span>", re.S)
_PHOTO_RE = re.compile(r"https://cdn\d*\.telesco\.pe/file/[^'\")\s]+")
_SITELINK_RE = re.compile(r"href=\"(https://cosplaytele\.com/[^\"]*)\"")
_POST_RE = re.compile(r"data-post=\"cosplaytele2/(\d+)\"")


def parse_views(text):
    """'30.9K' -> 30900, '1.2M' -> 1200000, '950' -> 950, '' -> None."""
    if not text:
        return None
    text = text.strip().replace(",", "")
    if not text:
        return None
    mult = 1
    if text[-1] in "Kk":
        mult, text = 1_000, text[:-1]
    elif text[-1] in "Mm":
        mult, text = 1_000_000, text[:-1]
    try:
        return int(float(text) * mult)
    except ValueError:
        return None


def _clean_text(raw_html):
    txt = re.sub(r"<br\s*/?>", "\n", raw_html)
    txt = re.sub(r"<[^>]+>", "", txt)
    return html_lib.unescape(txt).strip()


def parse_telegram_page(page_html):
    """Parse one t.me/s/<channel> preview page into post dicts."""
    matches = list(_POST_RE.finditer(page_html))
    posts = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(page_html)
        block = page_html[start:end]
        post = {"id": int(m.group(1)),
                "url": f"https://t.me/{CHANNEL}/{m.group(1)}"}

        tm = _TIME_RE.search(block)
        post["date"] = tm.group(1) if tm else None

        tx = _TEXT_RE.search(block)
        post["text"] = _clean_text(tx.group(1)) if tx else ""

        vm = _VIEWS_RE.search(block)
        post["views_display"] = vm.group(1).strip() if vm else None
        post["views"] = parse_views(post["views_display"])

        reactions = {}
        for rm in _REACTION_RE.finditer(block):
            inner = rm.group(1)
            em = re.search(r"<b>(.*?)</b>", inner, re.S)
            cm = re.search(r"</i>([^<]+)", inner)
            if em and cm:
                count = parse_views(cm.group(1).strip())
                reactions[html_lib.unescape(em.group(1))] = count
        post["reactions"] = reactions

        photos = []
        for url in _PHOTO_RE.findall(block):
            if url not in photos:
                photos.append(url)
        post["photos"] = photos

        links = []
        for url in _SITELINK_RE.findall(block):
            if url not in links:
                links.append(url)
        post["site_links"] = links

        posts.append(post)
    return posts


# ---------------------------------------------------------------- WP paged phases

def run_paged_phase(name, endpoint, out_path, extra_params="", delay=DEFAULT_DELAY):
    """Generic resumable WP REST list harvest with dedupe by id."""
    os.makedirs(DATA_DIR, exist_ok=True)
    state = load_state()
    ph = state.setdefault("phases", {}).setdefault(name, {})
    ids = load_ids(out_path)
    page = int(ph.get("next_page", 1))
    if ph.get("done"):
        log(f"[{name}] already done: {len(ids)} saved")
        return len(ids)
    if page == 1 and ids:
        log(f"[{name}] state marker absent; resuming from page 1 "
            f"with dedupe over {len(ids)} saved ids")
    total = ph.get("total")
    totalpages = ph.get("totalpages")
    log(f"[{name}] start: {len(ids)} saved, next page {page}, "
        f"claimed total {total}, pages {totalpages}")

    while True:
        url = f"{WP}/{endpoint}?per_page=100&page={page}{extra_params}"
        try:
            body, headers = fetch_resilient(url)
        except FetchFailed as exc:
            record_failed(name, f"page {page}", exc)
            break
        try:
            items = json.loads(body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            record_failed(name, f"page {page}", f"bad JSON: {exc}")
            break
        if headers is not None and headers.get("x-wp-total") is not None:
            total = int(headers["x-wp-total"])
            totalpages = int(headers["x-wp-totalpages"])
        if not items:
            if totalpages is not None and page < totalpages:
                # Sparse/empty pages exist mid-range (media page 1263
                # returned [] while neighbours returned 59/56 items,
                # 2026-12-10): items are filtered post-query. Record
                # and move on instead of ending the run.
                record_failed(name, f"page {page}", "empty page mid-range")
                ph.update({"next_page": page + 1, "total": total,
                           "totalpages": totalpages, "saved": len(ids)})
                save_state(state)
                log(f"[{name}] page {page}/{totalpages}: empty, skipping")
                page += 1
                time.sleep(delay)
                continue
            ph["done"] = True
            save_state(state)
            log(f"[{name}] empty page {page}: phase complete")
            break

        new = 0
        with open(out_path, "a", encoding="utf-8") as fh:
            for item in items:
                iid = item.get("id")
                if iid is not None and iid not in ids:
                    fh.write(json.dumps(item, ensure_ascii=False) + "\n")
                    ids.add(iid)
                    new += 1
            fh.flush()
            os.fsync(fh.fileno())

        # Marker advances only after the page is written and fsynced.
        ph.update({"next_page": page + 1, "total": total,
                   "totalpages": totalpages, "saved": len(ids)})
        if page % 25 == 0 or (totalpages and page >= totalpages):
            on_disk = count_lines(out_path)
            if on_disk != len(ids):
                log(f"[{name}] COUNT MISMATCH disk={on_disk} ids={len(ids)}; "
                    f"rebuilding id set from disk")
                ids = load_ids(out_path)
                ph["saved"] = len(ids)
        save_state(state)
        log(f"[{name}] page {page}/{totalpages}: +{new} new, "
            f"{len(ids)}/{total} saved")
        if totalpages is not None and page >= totalpages:
            ph["done"] = True
            save_state(state)
            log(f"[{name}] DONE: {len(ids)}/{total} saved")
            break
        page += 1
        time.sleep(delay)
    return len(ids)


def phase_posts(delay):
    return run_paged_phase("posts", "posts", POSTS_OUT, delay=delay)


def phase_media(delay):
    return run_paged_phase(
        "media", "media", MEDIA_OUT,
        extra_params=f"&_fields={MEDIA_FIELDS}", delay=delay)


def phase_taxonomies(delay):
    run_paged_phase("categories", "categories", CATEGORIES_OUT, delay=delay)
    run_paged_phase("tags", "tags", TAGS_OUT, delay=delay)


# ---------------------------------------------------------------- telegram phase

def next_before(ids):
    """Resume cursor for the telegram phase: the smallest saved post id."""
    return min(ids) if ids else None


def phase_telegram(delay):
    os.makedirs(DATA_DIR, exist_ok=True)
    state = load_state()
    ph = state.setdefault("phases", {}).setdefault("telegram", {})
    ids = load_ids(TELEGRAM_OUT)
    if ph.get("done"):
        log(f"[telegram] already done: {len(ids)} saved")
        return len(ids)
    before = next_before(ids)
    log(f"[telegram] start: {len(ids)} saved, resume before={before}")

    while True:
        url = TG_BASE if before is None else f"{TG_BASE}?before={before}"
        try:
            body, _headers = fetch_resilient(url)
        except FetchFailed as exc:
            record_failed("telegram", f"before={before}", exc)
            break
        posts = parse_telegram_page(body.decode("utf-8", "replace"))
        if not posts:
            ph["done"] = True
            ph["saved"] = len(ids)
            save_state(state)
            log(f"[telegram] empty page (before={before}): phase complete, "
                f"{len(ids)} saved")
            break
        page_min = min(p["id"] for p in posts)
        if before is not None and page_min >= before:
            log(f"[telegram] pagination not advancing "
                f"(page_min {page_min} >= before {before}); stopping")
            break
        new = 0
        with open(TELEGRAM_OUT, "a", encoding="utf-8") as fh:
            for post in posts:
                if post["id"] not in ids:
                    fh.write(json.dumps(post, ensure_ascii=False) + "\n")
                    ids.add(post["id"])
                    new += 1
            fh.flush()
            os.fsync(fh.fileno())
        before = page_min
        ph.update({"min_id": before, "saved": len(ids)})
        save_state(state)
        log(f"[telegram] page down to id {page_min}: +{new} new, "
            f"{len(ids)} saved")
        if page_min <= 1:
            ph["done"] = True
            save_state(state)
            log(f"[telegram] reached id 1: DONE, {len(ids)} saved")
            break
        time.sleep(delay)
    return len(ids)


# ---------------------------------------------------------------- main

PHASES = {
    "posts": phase_posts,
    "taxonomies": phase_taxonomies,
    "telegram": phase_telegram,
    "media": phase_media,
}
ALL_ORDER = ["posts", "taxonomies", "telegram", "media"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", required=True,
                        choices=list(PHASES) + ["all"])
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY,
                        help="seconds to sleep between requests")
    args = parser.parse_args(argv)

    os.makedirs(DATA_DIR, exist_ok=True)
    order = ALL_ORDER if args.phase == "all" else [args.phase]
    log(f"=== cosplaytele harvest start: phases {order}, delay {args.delay}s ===")
    for name in order:
        try:
            PHASES[name](args.delay)
        except StopHarvest as exc:
            log(str(exc))
            log("=== STOP: run halted by 429/block; state is clean ===")
            return 3
        except Exception:
            log(f"[{name}] unexpected error; continuing to next phase")
            traceback.print_exc()
    log("=== cosplaytele harvest run finished ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())

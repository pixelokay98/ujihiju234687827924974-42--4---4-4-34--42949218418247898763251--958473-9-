#!/usr/bin/env python3
"""Ambil data komunitas Shinigami yang ditemukan dari audit bundle SPA:
   V1  /posts (forum, cursor), /posts/category-counts, /achievements/ladders
   CV2 /rooms, /stickers, /users/leaderboard, /seasons/current/leaderboard
   + komentar tiap post (page_key post:{post_id}) dari CV2 /comments.
Output: data/community/. Publik, tanpa auth, tanpa proxy.
"""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "community"
OUT.mkdir(parents=True, exist_ok=True)
V1 = "https://api.shinigami.io/v1"
CV2 = "https://api.shinigami.io/comment/api/v2"
S = requests.Session(); S.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
LOCK = threading.Lock()

def get(base, path, params=None, tries=4):
    for i in range(tries):
        try:
            r = S.get(base + path, params=params, timeout=30)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 * (i + 1)); continue
            print(f"  ! {path} HTTP {r.status_code}: {r.text[:120]}", flush=True); return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def save_json(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name}: tersimpan", flush=True)

def fetch_posts():
    posts, cursor = [], None
    while True:
        p = {"limit": 20}
        if cursor: p["cursor"] = cursor
        d = get(V1, "/posts", p)
        if not d: break
        posts += d.get("data") or []
        meta = d.get("meta") or {}
        cursor = meta.get("next_cursor")
        if not meta.get("has_next") or not cursor: break
        time.sleep(0.15)
    with open(OUT / "posts.jsonl", "w", encoding="utf-8") as f:
        for post in posts:
            f.write(json.dumps(post, ensure_ascii=False) + "\n")
    print(f"posts: {len(posts)}", flush=True)
    return posts

def fetch_post_comments(posts, workers=8):
    todo = [p for p in posts if (p.get("comment_count") or 0) > 0]
    print(f"post comments: {len(todo)} post berkomentar", flush=True)
    fout = open(OUT / "post_comments.jsonl", "a", encoding="utf-8")
    n = {"com": 0}
    def work(post):
        pk = f"post:{post['post_id']}"
        comments, offset = [], 0
        while True:
            d = get(CV2, "/comments", {"page_key": pk, "offset": offset, "limit": 100})
            if d is None: break
            batch = d.get("comments") or []
            comments += batch
            if len(batch) < 100: break
            offset += 100; time.sleep(0.05)
        with LOCK:
            if comments:
                fout.write(json.dumps({"post_id": post["post_id"], "page_key": pk,
                                        "count": len(comments), "comments": comments},
                                       ensure_ascii=False) + "\n"); fout.flush()
                n["com"] += 1
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    print(f"post comments selesai: {n['com']} post", flush=True)

if __name__ == "__main__":
    d = get(V1, "/posts/category-counts")
    if d: save_json("post_categories.json", d.get("data", d))
    d = get(V1, "/achievements/ladders")
    if d: save_json("achievements_ladders.json", d.get("data", d))
    d = get(CV2, "/rooms")
    if d: save_json("rooms.json", d)
    d = get(CV2, "/stickers")
    if d: save_json("stickers.json", d)
    d = get(CV2, "/users/leaderboard")
    if d: save_json("users_leaderboard.json", d)
    d = get(CV2, "/seasons/current/leaderboard")
    if d: save_json("season_leaderboard.json", d)
    posts = fetch_posts()
    fetch_post_comments(posts)
    print("DONE", flush=True)

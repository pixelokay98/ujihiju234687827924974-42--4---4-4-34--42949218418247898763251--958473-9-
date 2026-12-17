#!/usr/bin/env python3
"""Penyegaran harian data Shinigami untuk dashboard analisis.

PENTING (pelajaran 3 Des 2026): /v1/manga/list adalah jendela bergulir 1.000 series
terbaru — komposisinya berubah ratusan per hari. Karena itu script ini TIDAK PERNAH
membuang series yang sudah dikenal: semesta kerja = gabungan semua id yang pernah
terlihat (katalog lama + hidden + katalog hari ini + daftar top hari ini).

Yang diperbarui:
  - detail SEMUA series dalam semesta (views/bookmark/rating segar; gagal fetch -> catatan lama dipertahankan)
  - daftar top (all_time + daily/weekly/trending)
  - chapter BARU saja yang diambil penuh: daftar chapter, URL gambar, payload detail, komentar, reaksi
  - komentar level series, top_posters, reaksi level series (semua series)
Hasil akhir: data/refresh_summary.json + baris SUMMARY di stdout.
"""
import json, os, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BASE = "https://api.shinigami.io"
CV2 = BASE + "/comment/api/v2"
S = requests.Session(); S.headers.update({"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
LOCK = threading.Lock()
SUMMARY = {"new_series": 0, "new_chapters": 0, "details_refreshed": 0, "errors": 0}

def get(url, params=None, tries=4):
    for i in range(tries):
        try:
            r = S.get(url, params=params, timeout=30)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 * (i + 1)); continue
            return None
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None

def v1(path, params=None): return get(BASE + path, params)
def cv2(path, params=None): return get(CV2 + path, params)

def read_jsonl(p):
    if not p.exists(): return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

def write_jsonl(p, rows):
    tmp = p.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, p)

def fetch_all_comments(page_key):
    comments, offset, total = [], 0, None
    while True:
        d = cv2("/comments", {"page_key": page_key, "offset": offset, "limit": 100})
        if d is None: return None, 0
        if total is None: total = d.get("count", 0)
        batch = d.get("comments") or []
        comments += batch
        if len(batch) < 100: break
        offset += 100; time.sleep(0.05)
    return comments, total or len(comments)

def chapter_list(mid):
    out, cursor = [], None
    while True:
        p = {"limit": 100}
        if cursor: p["cursor"] = cursor
        d = v1(f"/v1/chapter/{mid}/list", p)
        if not d: return None
        out += d.get("data") or []
        meta = d.get("meta") or {}
        cursor = meta.get("next_cursor")
        if not meta.get("has_next") or not cursor: break
    return out

def top_list(filt):
    out, cursor = [], None
    while True:
        p = {"limit": 100}
        if filt: p["filter"] = filt
        if cursor: p["cursor"] = cursor
        d = v1("/v1/manga/top", p)
        if not d: break
        out += d.get("data") or []
        meta = d.get("meta") or {}
        cursor = meta.get("next_cursor")
        if not meta.get("has_next") or not cursor: break
    return out

def main(workers=8):
    hidden_set = set(json.loads((DATA / "hidden" / "hidden_ids.json").read_text())) if (DATA / "hidden" / "hidden_ids.json").exists() else set()
    old_main = {d["manga_id"]: d for d in read_jsonl(DATA / "series_detail.jsonl")}
    old_hidden = {d["manga_id"]: d for d in read_jsonl(DATA / "hidden" / "series_detail.jsonl")}
    old_list = {d["manga_id"]: d for d in read_jsonl(DATA / "series.jsonl")}
    known = set(old_main) | set(old_hidden)

    # 1) katalog hari ini (jendela bergulir — hanya SUMBER id baru, bukan kebenaran tunggal)
    catalog, offset = [], 0
    while True:
        d = v1("/v1/manga/list", {"offset": offset, "limit": 100, "sort": "latest"})
        if not d or not (d.get("data") or []): break
        catalog += d["data"]; offset += 100
        if not (d.get("meta") or {}).get("has_next"): break
    cat_ids = list(dict.fromkeys(c["manga_id"] for c in catalog))
    print(f"katalog hari ini: {len(cat_ids)} series", flush=True)

    # 2) daftar top hari ini (sumber penemuan series di luar jendela katalog)
    allt = top_list(None)
    if allt: (DATA / "manga_top.json").write_text(json.dumps({"count": len(allt), "data": allt}, ensure_ascii=False, indent=1))
    for filt, fn in [("daily", "manga_top_daily.json"), ("weekly", "manga_top_weekly.json"), ("trending", "manga_top_trending.json")]:
        rows = top_list(filt)
        if rows: (DATA / fn).write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    top_ids = list(dict.fromkeys(t["manga_id"] for t in allt))
    print(f"top: {len(top_ids)} series", flush=True)

    # 3) semesta = semua yang pernah dikenal + temuan hari ini
    universe = list(dict.fromkeys(list(known) + cat_ids + top_ids))
    new_series_ids = [m for m in universe if m not in known]
    SUMMARY["new_series"] = len(new_series_ids)
    # series BARU yang hanya muncul di top (bukan katalog) -> masuk kelompok hidden
    for m in new_series_ids:
        if m not in cat_ids: hidden_set.add(m)
    if new_series_ids:
        (DATA / "hidden" / "hidden_ids.json").write_text(json.dumps(sorted(hidden_set)))
    print(f"semesta: {len(universe)} series ({len(new_series_ids)} benar-benar baru)", flush=True)

    # series.jsonl: gabungan (catatan hari ini menang, sisanya dipertahankan)
    merged_list = dict(old_list)
    for c in catalog: merged_list[c["manga_id"]] = c
    write_jsonl(DATA / "series.jsonl", [merged_list[m] for m in universe if m in merged_list])

    # 4) detail semua series dalam semesta; gagal -> pakai catatan lama
    def fetch_detail(mid):
        d = v1(f"/v1/manga/detail/{mid}")
        return mid, (d or {}).get("data") if d else None
    fresh = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for mid, det in ex.map(fetch_detail, universe):
            if det: fresh[mid] = det
            else:
                with LOCK: SUMMARY["errors"] += 1
    SUMMARY["details_refreshed"] = len(fresh)
    merged_main, merged_hidden = {}, {}
    for m in universe:
        rec = fresh.get(m) or old_main.get(m) or old_hidden.get(m)
        if not rec: continue
        (merged_hidden if m in hidden_set else merged_main)[m] = rec
    write_jsonl(DATA / "series_detail.jsonl", list(merged_main.values()))
    write_jsonl(DATA / "hidden" / "series_detail.jsonl", list(merged_hidden.values()))
    print(f"detail segar: {len(fresh)} | total tersimpan: {len(merged_main) + len(merged_hidden)}", flush=True)

    # 5) chapter baru (scan seluruh semesta)
    old_ch = {}
    for p, is_hidden in [(DATA / "chapters.jsonl", False), (DATA / "hidden" / "chapters.jsonl", True)]:
        for c in read_jsonl(p): old_ch[c["chapter_id"]] = is_hidden
    new_chapters = []
    def scan(mid):
        return mid, chapter_list(mid)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for mid, lst in ex.map(scan, universe):
            if lst is None:
                with LOCK: SUMMARY["errors"] += 1
                continue
            for c in lst:
                if c["chapter_id"] not in old_ch:
                    new_chapters.append((c, mid in hidden_set))
    SUMMARY["new_chapters"] = len(new_chapters)
    print(f"chapter baru: {len(new_chapters)}", flush=True)
    new_reactions = {}
    if new_chapters:
        by_hidden = {False: [], True: []}
        for c, h in new_chapters: by_hidden[h].append(c)
        for h, rows in by_hidden.items():
            if not rows: continue
            base = DATA / "hidden" if h else DATA
            with open(base / "chapters.jsonl", "a", encoding="utf-8") as f:
                for c in rows: f.write(json.dumps(c, ensure_ascii=False) + "\n")
        fout_pages = {False: open(DATA / "chapter_pages.jsonl", "a", encoding="utf-8"),
                      True: open(DATA / "hidden" / "chapter_pages.jsonl", "a", encoding="utf-8")}
        fout_full = {False: open(DATA / "chapter_details_full.jsonl", "a", encoding="utf-8"),
                     True: open(DATA / "hidden" / "chapter_details_full.jsonl", "a", encoding="utf-8")}
        fdone_pages = {False: open(DATA / "pages.done", "a"), True: open(DATA / "hidden" / "pages.done", "a")}
        fdone_full = {False: open(DATA / "chapter_details_full.done", "a"), True: open(DATA / "hidden" / "chapter_details_full.done", "a")}
        fout_comments = {False: open(DATA / "comments" / "comments.jsonl", "a", encoding="utf-8"),
                         True: open(DATA / "hidden" / "comments.jsonl", "a", encoding="utf-8")}
        def intake(t):
            c, h = t
            cid, mid = c["chapter_id"], c["manga_id"]
            d = v1(f"/v1/chapter/detail/{cid}")
            if d and d.get("data"):
                dd = d["data"]; ch = dd.get("chapter") or {}
                pages = [dd.get("base_url", "") + ch.get("path", "") + fn for fn in ch.get("data") or []]
                rec = {"chapter_id": dd.get("chapter_id"), "manga_id": dd.get("manga_id"),
                       "chapter_number": dd.get("chapter_number"), "chapter_title": dd.get("chapter_title"),
                       "page_count": len(pages), "pages": pages}
                with LOCK:
                    fout_pages[h].write(json.dumps(rec, ensure_ascii=False) + "\n"); fout_pages[h].flush()
                    fout_full[h].write(json.dumps(dd, ensure_ascii=False) + "\n"); fout_full[h].flush()
                    fdone_pages[h].write(cid + "\n"); fdone_pages[h].flush()
                    fdone_full[h].write(cid + "\n"); fdone_full[h].flush()
            comments, total = fetch_all_comments(f"manga:{mid}:chapter:{cid}")
            if comments:
                with LOCK:
                    fout_comments[h].write(json.dumps({"manga_id": mid, "chapter_id": cid, "count": total, "comments": comments}, ensure_ascii=False) + "\n"); fout_comments[h].flush()
            r = cv2("/pages/reactions", {"page_key": f"manga:{mid}:chapter:{cid}"})
            if r:
                with LOCK: new_reactions[f"manga:{mid}:chapter:{cid}"] = r
        with ThreadPoolExecutor(max_workers=workers) as ex:
            list(ex.map(intake, new_chapters))
        for f in list(fout_pages.values()) + list(fout_full.values()) + list(fdone_pages.values()) + list(fdone_full.values()) + list(fout_comments.values()):
            f.close()

    # 6) komentar series + top_posters + reaksi series (seluruh semesta)
    sc_rows, tp_rows, rx_update = [], [], {}
    def series_pack(mid):
        comments, total = fetch_all_comments(f"manga:{mid}")
        tp = cv2("/stats/top_posters", {"scope": f"manga:{mid}", "limit": 100})
        rx = cv2("/pages/reactions", {"page_key": f"manga:{mid}"})
        with LOCK:
            if comments: sc_rows.append({"manga_id": mid, "count": total, "comments": comments})
            if tp: tp_rows.append({"manga_id": mid, "data": tp})
            if rx: rx_update[f"manga:{mid}"] = rx
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(series_pack, universe))
    if sc_rows: write_jsonl(DATA / "comments" / "series_comments.jsonl", sc_rows)
    if tp_rows: write_jsonl(DATA / "top_posters.jsonl", tp_rows)
    print(f"komentar series: {len(sc_rows)} | top_posters: {len(tp_rows)}", flush=True)

    # 7) gabung reaksi
    rx_all = {}
    for rec in read_jsonl(DATA / "reactions.jsonl"): rx_all[rec["page_key"]] = rec["data"]
    rx_all.update(rx_update); rx_all.update(new_reactions)
    write_jsonl(DATA / "reactions.jsonl", [{"page_key": k, "data": v} for k, v in rx_all.items()])
    print(f"reaksi total: {len(rx_all)} page", flush=True)

    SUMMARY["series_total"] = len(merged_main) + len(merged_hidden)
    (DATA / "refresh_summary.json").write_text(json.dumps(SUMMARY, indent=1))
    print("SUMMARY " + json.dumps(SUMMARY), flush=True)

if __name__ == "__main__":
    main()

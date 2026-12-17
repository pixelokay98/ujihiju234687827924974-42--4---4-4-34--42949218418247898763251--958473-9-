#!/usr/bin/env python3
"""Agregasi data Shinigami -> dashboard_data.json untuk dashboard analisis."""
import json, collections, re
from pathlib import Path
D = Path("data")
out = {}

def load_jsonl(p):
    if not p.exists(): return
    for l in open(p, encoding="utf-8"):
        if l.strip(): yield json.loads(l)

# ---------- series ----------
series = {}
for p, hidden in [(D/"series_detail.jsonl", False), (D/"hidden/series_detail.jsonl", True)]:
    for d in load_jsonl(p):
        d["_hidden"] = hidden
        series[d["manga_id"]] = d
out["kpi_series"] = len(series)
out["kpi_series_hidden"] = sum(1 for s in series.values() if s["_hidden"])
out["kpi_views_series"] = sum(s.get("view_count") or 0 for s in series.values())
out["kpi_bookmarks"] = sum(s.get("bookmark_count") or 0 for s in series.values())

genres, gviews = collections.Counter(), collections.Counter()
authors, aviews = collections.Counter(), collections.Counter()
formats, statuses, years = collections.Counter(), collections.Counter(), collections.Counter()
for s in series.values():
    tax = s.get("taxonomy") or {}
    for t in tax.get("Genre") or []:
        genres[t["name"]] += 1; gviews[t["name"]] += s.get("view_count") or 0
    for t in tax.get("Author") or []:
        authors[t["name"]] += 1; aviews[t["name"]] += s.get("view_count") or 0
    for t in (tax.get("Format") or tax.get("Types") or []):
        formats[t["name"]] += 1
    statuses[str(s.get("status"))] += 1
    if s.get("release_year"): years[str(s["release_year"])] += 1
out["genres"] = [{"name": n, "series": c, "views": gviews[n]} for n, c in genres.most_common(12)]
out["authors_by_series"] = [{"name": n, "series": c, "views": aviews[n]} for n, c in authors.most_common(10)]
out["authors_by_views"] = [{"name": n, "series": authors[n], "views": v} for n, v in aviews.most_common(10)]
out["formats"] = [{"name": n, "count": c} for n, c in formats.most_common(8)]
out["statuses"] = [{"name": n, "count": c} for n, c in statuses.most_common()]
out["years"] = [{"year": y, "series": years[y]} for y in sorted(years) if y.isdigit() and int(y) >= 2015]
out["kpi_authors"] = len(authors)

top = sorted(series.values(), key=lambda s: s.get("view_count") or 0, reverse=True)[:15]
out["top_series"] = [{"title": s["title"], "views": s.get("view_count") or 0,
                      "bookmarks": s.get("bookmark_count") or 0,
                      "rate": s.get("user_rate"), "chapters": s.get("total_chapters") or 0,
                      "genres": [t["name"] for t in (s.get("taxonomy") or {}).get("Genre") or []][:3],
                      "hidden": s["_hidden"]} for s in top]

# ---------- chapters ----------
chap_meta = {}
nchap = 0
for p in [D/"chapters.jsonl", D/"hidden/chapters.jsonl"]:
    for c in load_jsonl(p):
        chap_meta[c["chapter_id"]] = (c["manga_id"], c.get("chapter_number"), c.get("title"))
        nchap += 1
out["kpi_chapters"] = nchap
per_series = collections.Counter(m for m, _, _ in chap_meta.values())
buckets = collections.Counter()
for mid, n in per_series.items():
    b = "1–10" if n <= 10 else "11–50" if n <= 50 else "51–100" if n <= 100 else "101–200" if n <= 200 else "201–500" if n <= 500 else "500+"
    buckets[b] += 1
out["chapter_buckets"] = [{"bucket": b, "series": buckets[b]} for b in ["1–10", "11–50", "51–100", "101–200", "201–500", "500+"]]

chap_views, monthly = [], collections.Counter()
tot_ch_views = 0
for p in [D/"chapter_details_full.jsonl", D/"hidden/chapter_details_full.jsonl"]:
    for rec in load_jsonl(p):
        ch = rec  # record datar: chapter_id, manga_id, chapter_number, view_count, release_date
        v = ch.get("view_count") or 0
        tot_ch_views += v
        rd = ch.get("release_date") or ""
        if rd[:7]: monthly[rd[:7]] += 1
        if v: chap_views.append((v, "", ch.get("chapter_id")))
out["kpi_views_chapters"] = tot_ch_views
def chap_label(cid, path):
    m, num, title = chap_meta.get(cid, (None, None, None))
    st = series.get(m, {}).get("title", "?") if m else "?"
    return {"series": st, "chapter": num, "title": title}
chap_views.sort(reverse=True)
out["top_chapters_views"] = [{**chap_label(cid, p), "views": v} for v, p, cid in chap_views[:10]]
months = sorted(m for m in monthly if m >= "2021-01")
out["releases_monthly"] = [{"month": m, "chapters": monthly[m]} for m in months]

# ---------- comments ----------
tot_comments, commented_pages, per_chapter_comments = 0, 0, []
for p in [D/"comments/comments.jsonl", D/"hidden/comments.jsonl"]:
    for rec in load_jsonl(p):
        n = rec.get("count") or len(rec.get("comments") or [])
        tot_comments += n
        if n: commented_pages += 1
        if rec.get("chapter_id"):
            per_chapter_comments.append((n, rec["chapter_id"]))
tot_series_comments = 0
for rec in load_jsonl(D/"comments/series_comments.jsonl"):
    tot_series_comments += rec.get("count") or len(rec.get("comments") or [])
out["kpi_comments"] = tot_comments + tot_series_comments
out["kpi_commented_pages"] = commented_pages
per_chapter_comments.sort(reverse=True)
out["top_commented_chapters"] = []
seen = set()
for n, cid in per_chapter_comments:
    if cid in seen: continue
    seen.add(cid)
    out["top_commented_chapters"].append({**chap_label(cid, ""), "comments": n})
    if len(out["top_commented_chapters"]) >= 10: break

# ---------- reactions ----------
rtype, per_page = collections.Counter(), []
for rec in load_jsonl(D/"reactions.jsonl"):
    d = rec.get("data") or {}
    cnt = d.get("reactions") or {}
    tot = 0
    for k, v in cnt.items():
        if isinstance(v, int): rtype[str(k)] += v; tot += v
    if tot: per_page.append((tot, rec["page_key"]))
out["reactions_by_type"] = [{"type": k, "count": rtype[k]} for k in sorted(rtype)]
out["kpi_reactions"] = sum(rtype.values())
per_page.sort(reverse=True)
out["top_reacted"] = []
for tot, pk in per_page[:10]:
    m = re.match(r"manga:([^:]+)(?::chapter:(.+))?", pk)
    if not m: continue
    st = series.get(m.group(1), {}).get("title", "?")
    num = None
    if m.group(2):
        num = chap_meta.get(m.group(2), (None, None, None))[1]
    out["top_reacted"].append({"series": st, "chapter": num, "reactions": tot})

# ---------- reviews ----------
scores, nrev, text_reviews = collections.Counter(), 0, 0
for rec in load_jsonl(D/"reviews.jsonl"):
    for r in rec.get("reviews") or []:
        nrev += 1
        if r.get("score"): scores[int(r["score"])] += 1
        if (r.get("review_text") or "").strip(): text_reviews += 1
out["kpi_reviews"] = nrev
out["review_scores"] = [{"score": s, "count": scores[s]} for s in sorted(scores)]
out["review_avg"] = round(sum(s * c for s, c in scores.items()) / max(sum(scores.values()), 1), 2)

# ---------- top posters ----------
users = collections.Counter(); utot = collections.Counter()
for rec in load_jsonl(D/"top_posters.jsonl"):
    for e in (rec.get("data") or {}).get("data") or []:
        u = e.get("user") or {}
        name = u.get("name") or u.get("username") or "?"
        users[name] += 1
        utot[name] += e.get("total") or e.get("count") or e.get("comment_count") or 0
out["top_posters"] = [{"name": n, "series_top": users[n], "comments": utot[n]} for n, _ in users.most_common(10)]

# ---------- hidden vs katalog ----------
def agg(sub):
    ss = [s for s in series.values() if s["_hidden"] == sub]
    return {"series": len(ss), "avg_views": round(sum(s.get("view_count") or 0 for s in ss) / max(len(ss), 1)),
            "avg_chapters": round(sum(per_series.get(s["manga_id"], 0) for s in ss) / max(len(ss), 1), 1),
            "avg_rate": round(sum(s.get("user_rate") or 0 for s in ss) / max(len(ss), 1), 2)}
out["hidden_vs_catalog"] = {"katalog": agg(False), "tersembunyi": agg(True)}

Path("dashboard_data.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps({k: out[k] for k in ["kpi_series", "kpi_chapters", "kpi_views_series", "kpi_views_chapters", "kpi_comments", "kpi_reactions", "kpi_reviews", "review_avg", "kpi_authors", "kpi_commented_pages"]}, indent=1))
print("ukuran dashboard_data.json:", Path("dashboard_data.json").stat().st_size // 1024, "KB")

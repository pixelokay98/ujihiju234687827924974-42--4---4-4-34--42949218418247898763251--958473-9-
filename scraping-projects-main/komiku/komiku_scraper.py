#!/usr/bin/env python3
"""
Scraper komiku.org — ambil SEMUA data publik yang bisa didapatkan.

Sumber URL (dari robots.txt):
  - Sitemap series : https://komiku.org/sitemapL5yutt5/series/   (8.204 URL saat dicek 2026-12-03)
  - Sitemap chapter: https://komiku.org/sitemapL5yutt5/chapter/  (15.000 URL terbaru di file itu)
  -> Daftar chapter LENGKAP didapat dari tiap halaman series, jadi total chapter
     tidak terbatas 15.000 sitemap.

Data per series:
  judul, judul_alternatif, tipe (Manga/Manhwa/Manhua), tema, genre[], status,
  rating, cara_baca, sinopsis, cover, series_id, url, lastmod (sitemap),
  chapter[] {nomor/judul, tanggal_rilis, url}

Data per chapter:
  judul, series_url (link "Semua Chapter"), prev/next, jumlah_gambar, gambar[] (URL img.komiku.org)

Mode:
  python komiku_scraper.py urls                 # hanya daftar URL dari sitemap -> data/urls_*.txt
  python komiku_scraper.py series               # semua series + chapter list -> data/series.jsonl, data/chapters.csv
  python komiku_scraper.py series --limit 10    # contoh 10 series pertama
  python komiku_scraper.py chapters             # semua chapter dari chapters.csv -> data/chapter_images.jsonl
  python komiku_scraper.py chapters --limit 20 --download   # + download gambar ke data/images/<slug>/<chapter>/
  python komiku_scraper.py all                  # urls + series + chapters (gambar hanya URL, tanpa download)
  python komiku_scraper.py all --download-images

Fitur: resumable (file .done berisi URL yang sudah selesai, aman di-stop & dilanjut),
retry 3x, delay antar request (default 0.7 dtk) supaya tidak membebani server.

Output di folder data/ : series.jsonl, series.csv, chapters.csv, chapter_images.jsonl, urls_series.txt, urls_chapters_sitemap.txt
"""
import argparse, csv, json, re, sys, time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://komiku.org"
SITEMAP_SERIES = f"{BASE}/sitemapL5yutt5/series/"
SITEMAP_CHAPTER = f"{BASE}/sitemapL5yutt5/chapter/"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
DATA = Path(__file__).parent / "data"

session = requests.Session()
session.headers.update(HEADERS)

def get(url, delay=0.7, retries=3):
    for i in range(retries):
        try:
            r = session.get(url, timeout=30)
            if r.status_code == 200:
                time.sleep(delay)
                return r
            if r.status_code in (429, 503):
                time.sleep(5 * (i + 1))
                continue
            print(f"  ! {r.status_code} {url}", file=sys.stderr)
            return None
        except requests.RequestException as e:
            print(f"  ! {e} {url}", file=sys.stderr)
            time.sleep(3 * (i + 1))
    return None

def parse_sitemap(url):
    r = get(url, delay=0)
    if not r:
        return []
    soup = BeautifulSoup(r.content, "xml")
    out = []
    for u in soup.find_all("url"):
        loc = u.find("loc")
        if loc:
            out.append({"url": loc.get_text(strip=True),
                        "lastmod": (u.find("lastmod").get_text(strip=True) if u.find("lastmod") else "")})
    return out

def done_set(path):
    return set(path.read_text().splitlines()) if path.exists() else set()

def mark_done(path, url):
    with path.open("a") as f:
        f.write(url + "\n")

# ---------- SERIES ----------
def parse_series(url, lastmod=""):
    r = get(url)
    if not r:
        return None
    s = BeautifulSoup(r.text, "lxml")
    info = {}
    table = s.select_one("table.inftable")
    if table:
        for row in table.select("tr"):
            tds = row.find_all("td")
            if len(tds) == 2:
                key = tds[0].get_text(strip=True).rstrip(":").lower().replace(" ", "_")
                if key == "genre":
                    info["genre"] = [a.get_text(strip=True) for a in tds[1].select("a")]
                else:
                    info[key] = tds[1].get_text(" ", strip=True)
    desc = s.select_one("p.desc")
    cover = s.select_one("#Informasi img[itemprop=image]") or s.select_one(".ims img")
    btn = s.select_one("[data-series-id]")
    chapters = []
    for row in s.select("#Daftar_Chapter tr[itemprop=itemListElement]"):
        a = row.select_one("a[itemprop=url]")
        if not a:
            continue
        date_td = row.select_one("td.tanggalseries")
        chapters.append({
            "judul": a.get_text(" ", strip=True),
            "tanggal_rilis": date_td.get_text(strip=True) if date_td else "",
            "url": urljoin(BASE, a.get("href", "")),
        })
    h1 = s.find("h1")
    return {
        "series_id": btn.get("data-series-id", "") if btn else "",
        "judul": info.get("judul") or (h1.get_text(strip=True).replace("Komik ", "") if h1 else ""),
        "judul_alternatif": info.get("judul_alternatif", ""),
        "tipe": info.get("tipe", ""),
        "tema": info.get("tema", ""),
        "genre": info.get("genre", []),
        "status": info.get("status", ""),
        "rating": info.get("rating", ""),
        "cara_baca": info.get("cara_baca", ""),
        "sinopsis": desc.get_text(" ", strip=True) if desc else "",
        "cover": cover.get("src", "") if cover else "",
        "url": url,
        "lastmod_sitemap": lastmod,
        "jumlah_chapter_terdaftar": len(chapters),
        "chapters": chapters,
    }

def cmd_series(limit=0, delay=0.7):
    DATA.mkdir(exist_ok=True)
    urls = parse_sitemap(SITEMAP_SERIES)
    print(f"Sitemap series: {len(urls)} URL")
    (DATA / "urls_series.txt").write_text("\n".join(u["url"] for u in urls))
    done_path = DATA / "series.done"
    done = done_set(done_path)
    todo = [u for u in urls if u["url"] not in done]
    if limit:
        todo = todo[:limit]
    print(f"Sudah selesai: {len(done)} | Akan diproses: {len(todo)}")
    with (DATA / "series.jsonl").open("a") as jf, (DATA / "chapters.csv").open("a", newline="") as cf:
        w = csv.writer(cf)
        if cf.tell() == 0:
            w.writerow(["series_judul", "series_url", "chapter_judul", "tanggal_rilis", "chapter_url"])
        for i, u in enumerate(todo, 1):
            d = parse_series(u["url"])
            if not d:
                continue
            # delay kustom diterapkan lewat get() default; parse_series pakai default session
            jf.write(json.dumps(d, ensure_ascii=False) + "\n"); jf.flush()
            for c in d["chapters"]:
                w.writerow([d["judul"], d["url"], c["judul"], c["tanggal_rilis"], c["url"]])
            cf.flush()
            mark_done(done_path, u["url"])
            print(f"[{i}/{len(todo)}] {d['judul']} — {d['jumlah_chapter_terdaftar']} chapter")
    # series.csv ringkas (tanpa daftar chapter)
    rows = [json.loads(l) for l in (DATA / "series.jsonl").read_text().splitlines() if l.strip()]
    with (DATA / "series.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["series_id","judul","judul_alternatif","tipe","tema","genre","status","rating","cara_baca","sinopsis","cover","url","jumlah_chapter"])
        for d in rows:
            w.writerow([d["series_id"], d["judul"], d["judul_alternatif"], d["tipe"], d["tema"], "; ".join(d["genre"]),
                        d["status"], d["rating"], d["cara_baca"], d["sinopsis"], d["cover"], d["url"], d["jumlah_chapter_terdaftar"]])
    print(f"Selesai. Total series tersimpan: {len(rows)}")

# ---------- CHAPTER ----------
def parse_chapter(url):
    r = get(url)
    if not r:
        return None
    s = BeautifulSoup(r.text, "lxml")
    box = s.select_one("#Baca_Komik")
    images = []
    if box:
        for img in box.select("img"):
            src = img.get("data-src") or img.get("src") or ""
            if "img.komiku.org" in src:  # hanya gambar isi komik, buang banner/opening
                images.append(src)
    title = s.find("title")
    series_link = ""
    for a in s.select("a"):
        if a.get_text(strip=True) == "Semua Chapter" and a.get("href"):
            series_link = urljoin(BASE, a["href"]); break
    return {"judul": title.get_text(strip=True).replace(" - Komiku", "") if title else "",
            "url": url, "series_url": series_link,
            "jumlah_gambar": len(images), "gambar": images}

def cmd_chapters(limit=0, download=False):
    DATA.mkdir(exist_ok=True)
    chap_file = DATA / "chapters.csv"
    if not chap_file.exists():
        print("data/chapters.csv belum ada — jalankan mode 'series' dulu."); return
    urls = []
    with chap_file.open() as f:
        for row in csv.DictReader(f):
            urls.append(row["chapter_url"])
    # gabung sumber lain bila ada: API (terlengkap) + sitemap chapter
    api_file = DATA / "chapters_api.jsonl"
    if api_file.exists():
        for line in api_file.read_text().splitlines():
            if line.strip():
                urls.append(json.loads(line)["url"])
    sm_file = DATA / "urls_chapters_sitemap.txt"
    if sm_file.exists():
        urls += [l.strip() for l in sm_file.read_text().splitlines() if l.strip()]
    # unik, jaga urutan
    urls = list(dict.fromkeys(urls))
    print(f"Total chapter unik dari series: {len(urls)}")
    done_path = DATA / "chapters.done"
    done = done_set(done_path)
    todo = [u for u in urls if u not in done]
    if limit:
        todo = todo[:limit]
    print(f"Sudah selesai: {len(done)} | Akan diproses: {len(todo)}")
    with (DATA / "chapter_images.jsonl").open("a") as jf:
        for i, u in enumerate(todo, 1):
            d = parse_chapter(u)
            if not d:
                continue
            jf.write(json.dumps(d, ensure_ascii=False) + "\n"); jf.flush()
            if download:
                slug = re.sub(r"[^a-z0-9-]+", "-", u.replace(BASE, "").strip("/").lower())
                folder = DATA / "images" / slug
                folder.mkdir(parents=True, exist_ok=True)
                for n, img_url in enumerate(d["gambar"], 1):
                    ext = Path(img_url.split("?")[0]).suffix or ".webp"
                    dest = folder / f"{n:03d}{ext}"
                    if not dest.exists():
                        ir = get(img_url, delay=0.1)
                        if ir:
                            dest.write_bytes(ir.content)
            mark_done(done_path, u)
            print(f"[{i}/{len(todo)}] {d['judul']} — {d['jumlah_gambar']} gambar")

# ---------- WP REST API (sumber terlengkap untuk chapter) ----------
API = f"{BASE}/wp-json/wp/v2"

def api_get(path, params, retries=4):
    last = None
    for i in range(retries):
        try:
            r = session.get(f"{API}/{path}", params=params, timeout=30, headers=HEADERS)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.RequestException(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            last = e
            print(f"  ! api_get {path} percobaan {i+1}: {e}", file=sys.stderr)
            time.sleep(5 * (i + 1))
    raise last

def dump_taxonomy(name):
    """Ambil semua term sebuah taksonomi (genre, tipe, dll) -> data/tax_<name>.json"""
    out, page = [], 1
    while True:
        r = api_get(name, {"per_page": 100, "page": page, "_fields": "id,name,slug,count,link"})
        out += r.json()
        if page >= int(r.headers.get("X-WP-TotalPages", 1)):
            break
        page += 1
    (DATA / f"tax_{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"tax {name}: {len(out)} term")
    return out

def cmd_api(limit_pages=0):
    """Chapter = post WordPress. Total saat dicek: 439.696 post / 4.397 halaman @100.
    Memberi: id, tanggal, slug, judul, url, tag_id (tag = series-nya).
    Gambar TIDAK ada di API (content kosong) -> tetap diambil dari HTML chapter (mode chapters)."""
    DATA.mkdir(exist_ok=True)
    for tax in ["genre", "genreutama", "tipe", "statusmanga", "ratemanga", "series"]:
        try:
            dump_taxonomy(tax)
        except Exception as e:
            print(f"tax {tax} gagal: {e}")
    # tags (12.369) — pemetaan tag_id -> series
    try:
        dump_taxonomy("tags")
    except Exception as e:
        print(f"tax tags gagal (file lama dipakai bila ada): {e}")
    done_path = DATA / "api_pages.done"
    done = done_set(done_path)
    try:
        r0 = api_get("posts", {"per_page": 100, "page": 1, "_fields": "id,date,slug,link,title,tags"})
    except Exception as e:
        print(f"API tidak bisa dihubungi setelah retry: {e}. Jalankan ulang nanti.")
        return
    total_pages = int(r0.headers.get("X-WP-TotalPages", 0))
    total = r0.headers.get("X-WP-Total", "?")
    print(f"API posts: total {total} chapter, {total_pages} halaman")
    pages = range(1, total_pages + 1)
    if limit_pages:
        pages = range(1, limit_pages + 1)
    with (DATA / "chapters_api.jsonl").open("a") as jf:
        for page in pages:
            if str(page) in done:
                continue
            try:
                r = r0 if page == 1 else api_get("posts", {"per_page": 100, "page": page, "_fields": "id,date,slug,link,title,tags"})
            except Exception as e:
                print(f"Berhenti di halaman {page} setelah retry: {e}. Jalankan ulang untuk melanjutkan (resumable).")
                return
            for p in r.json():
                jf.write(json.dumps({
                    "id": p["id"], "date": p["date"], "slug": p["slug"],
                    "judul": BeautifulSoup(p["title"]["rendered"], "lxml").get_text(),
                    "url": p["link"].replace("https://secure.komikid.org", BASE),
                    "tag_ids": p.get("tags", []),
                }, ensure_ascii=False) + "\n")
            jf.flush()
            mark_done(done_path, str(page))
            print(f"  halaman {page}/{total_pages}")
            time.sleep(0.3)

def cmd_urls():
    DATA.mkdir(exist_ok=True)
    for name, sm in [("series", SITEMAP_SERIES), ("chapters_sitemap", SITEMAP_CHAPTER)]:
        items = parse_sitemap(sm)
        (DATA / f"urls_{name}.txt").write_text("\n".join(x["url"] for x in items))
        print(f"{name}: {len(items)} URL -> data/urls_{name}.txt")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Scraper komiku.org")
    ap.add_argument("mode", choices=["urls", "series", "chapters", "api", "all"])
    ap.add_argument("--limit", type=int, default=0, help="batasi jumlah (0 = semua)")
    ap.add_argument("--download-images", action="store_true", help="download gambar chapter (besar!)")
    ap.add_argument("--delay", type=float, default=0.7)
    a = ap.parse_args()
    if a.mode in ("urls", "all"):
        cmd_urls()
    if a.mode in ("api", "all"):
        cmd_api(limit_pages=a.limit)  # --limit = jumlah halaman API (100 chapter/halaman)
    if a.mode in ("series", "all"):
        cmd_series(limit=a.limit if a.mode != "all" else 0)
    if a.mode in ("chapters", "all"):
        cmd_chapters(limit=a.limit if a.mode != "all" else 0, download=a.download_images)

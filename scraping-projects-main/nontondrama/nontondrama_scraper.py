#!/usr/bin/env python3
"""
Scraper metadata publik tv1.nontondrama.vip (stdlib saja, tanpa pip install).

Yang diambil:
  - Katalog per tahun (/year/<tahun>): judul, URL, rating, tahun,
    jumlah episode / durasi, season, genre, URL poster
    -> data/catalog.csv + data/catalog.jsonl
  - Detail per judul: tanggal rilis, kategori, status, rating,
    jumlah pengguna, episode terbaru, sinopsis, genre, pemeran
    (dari deskripsi halaman), trailer YouTube, URL poster,
    judul terkait -> data/detail.jsonl

Yang TIDAK diambil:
  - File video, link streaming, atau link download (berhak cipta)
  - Halaman di balik login, CAPTCHA, atau paywall

Etika & keamanan:
  - Mengecek robots.txt dulu; berhenti jika path dilarang untuk user-agent ini.
  - Jeda antar-request default 2 detik (bisa diubah, jangan dibuat 0).
  - Berhenti total jika server membalas 403/429 (tanda dibatasi).
  - Retry terbatas dengan backoff hanya untuk error 5xx / jaringan.
  - Bisa dilanjutkan (resume): detail yang sudah diambil dilewati.
  - Pola URL halaman berikutnya ditemukan otomatis dari halaman katalog
    (mencoba ?page=N lalu /page/N dan memvalidasi hasilnya berisi judul baru).

Contoh pakai:
  python3 nontondrama_scraper.py --self-test
  python3 nontondrama_scraper.py --mode catalog --years 2025 --limit-pages 2
  python3 nontondrama_scraper.py --mode catalog --years 2024 2025 2026
  python3 nontondrama_scraper.py --mode detail --limit-detail 5
  python3 nontondrama_scraper.py --mode all --years 2025 2026 --delay 2.5

Catatan skala (dicek 11 Des 2026): katalog tahun 2025 saja 34 halaman,
sekitar 24 judul per halaman. Detail = 1 request per judul, jadi jalankan
bertahap dengan --limit-detail.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://tv1.nontondrama.vip"
USER_AGENT = "NontonDramaMetadataScraper/1.0 (riset pribadi; metadata publik saja)"
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input",
             "link", "meta", "param", "source", "track", "wbr"}


# ---------------------------------------------------------------- DOM ringan
class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "text_parts")

    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []
        self.parent = parent
        self.text_parts = []

    def text(self) -> str:
        parts = list(self.text_parts)
        for child in self.children:
            parts.append(child.text())
        return " ".join(" ".join(parts).split())

    def iter(self, tag=None):
        for child in self.children:
            if tag is None or child.tag == tag:
                yield child
            yield from child.iter(tag)

    def ancestors(self, max_levels=5):
        node, level = self.parent, 0
        while node is not None and level < max_levels:
            yield node
            node, level = node.parent, level + 1


class DOMParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs, self.stack[-1]))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].text_parts.append(data.strip())


def parse_html(html: str) -> Node:
    parser = DOMParser()
    parser.feed(html)
    return parser.root


# ------------------------------------------------------------------- parsing
# Halaman detail berbentuk /<slug>-<tahun>, mis. /the-judge-from-hell-2024
DETAIL_HREF = re.compile(
    r"^(?:https?://tv1\.nontondrama\.vip)?/([a-z0-9][a-z0-9-]*-(\d{4}))/?$")
RATING_YEAR = re.compile(r"\b(\d+(?:\.\d+)?)\s+((?:19|20)\d{2})\b")
EPISODES = re.compile(r"\bEPS\s*(\d+)\b", re.IGNORECASE)
SEASON = re.compile(r"\bS\.(\d+)\b")
DURATION = re.compile(r"\bHD\s+(\d{2}:\d{2}(?::\d{2})?)\b")
TOTAL_PAGES = re.compile(r"Halaman\s+\d+\s+dari\s+(\d+)")


def absolute(url: str) -> str:
    return urllib.parse.urljoin(BASE + "/", url)


def parse_catalog(html: str) -> tuple[list[dict], int | None]:
    """Ambil daftar judul dari satu halaman katalog + total halaman bila ada."""
    root = parse_html(html)
    items: dict[str, dict] = {}

    for link in root.iter("a"):
        href = link.attrs.get("href", "").strip()
        match = DETAIL_HREF.match(href)
        if not match:
            continue
        url = absolute("/" + match.group(1))
        entry = items.setdefault(url, {
            "judul": "", "url": url, "rating": "", "tahun": match.group(2),
            "episode": "", "season": "", "durasi": "", "genre": "",
            "poster_url": "",
        })

        img = next(link.iter("img"), None)
        if img is not None:
            entry["poster_url"] = entry["poster_url"] or absolute(
                img.attrs.get("src") or img.attrs.get("data-src", ""))
        title = link.attrs.get("title", "").strip() or link.text()
        if img is not None and not title:
            title = img.attrs.get("alt", "").strip()
        # Buang teks kartu yang ikut terbawa, sisakan judul terpanjang yang wajar.
        if title and len(title) > len(entry["judul"]) and not RATING_YEAR.search(title):
            entry["judul"] = title

        for ancestor in link.ancestors(4):
            context = ancestor.text()
            rating_match = RATING_YEAR.search(context)
            if rating_match and not entry["rating"]:
                entry["rating"] = rating_match.group(1)
                entry["tahun"] = rating_match.group(2)
            episode_match = EPISODES.search(context)
            if episode_match and not entry["episode"]:
                entry["episode"] = episode_match.group(1)
            season_match = SEASON.search(context)
            if season_match and not entry["season"]:
                entry["season"] = season_match.group(1)
            duration_match = DURATION.search(context)
            if duration_match and not entry["durasi"]:
                entry["durasi"] = duration_match.group(1)
            if not entry["poster_url"]:
                nearby_img = next(ancestor.iter("img"), None)
                if nearby_img is not None:
                    entry["poster_url"] = absolute(
                        nearby_img.attrs.get("src") or nearby_img.attrs.get("data-src", ""))
            # Genre: teks pendek berisi koma di blok yang sama, mis. "Drama, Romance".
            if not entry["genre"]:
                for node in ancestor.iter():
                    text = node.text()
                    if re.fullmatch(r"[A-Za-z][A-Za-z -]+(?:,\s*[A-Za-z][A-Za-z -]+)+", text) \
                            and len(text) < 60:
                        entry["genre"] = text
                        break
            if entry["rating"] and entry["poster_url"] and (entry["episode"] or entry["durasi"]):
                break

    total_pages = None
    page_match = TOTAL_PAGES.search(root.text())
    if page_match:
        total_pages = int(page_match.group(1))

    return [i for i in items.values() if i["judul"]], total_pages


def parse_detail(html: str, url: str) -> dict:
    """Ambil metadata dari halaman detail satu judul (tanpa link video)."""
    root = parse_html(html)
    text = root.text()
    detail = {"url": url, "judul": "", "tahun": "", "tanggal_rilis": "",
              "kategori": "", "status": "", "rating": "", "pengguna": "",
              "episode_terbaru": "", "genre": [], "sinopsis": "",
              "pemeran": "", "trailer_youtube": "", "poster_url": "",
              "terkait": []}

    slug_match = DETAIL_HREF.match(urllib.parse.urlparse(url).path)
    if slug_match:
        detail["tahun"] = slug_match.group(2)

    for meta in root.iter("meta"):
        prop = meta.attrs.get("property", "")
        content = meta.attrs.get("content", "")
        if prop == "og:image" and content:
            detail["poster_url"] = absolute(content)
        if prop == "og:title" and content and not detail["judul"]:
            detail["judul"] = re.sub(r"\s*\(?\d{4}\)?\s*$", "",
                                     re.sub(r"^.*?Nonton\s+", "", content)).strip()

    if not detail["judul"]:
        heading = next(root.iter("h1"), None)
        if heading is not None:
            detail["judul"] = heading.text()

    # Baris info, mis. "21.9.2024, Asian, Ongoing, 8.2, 1.386 pengguna"
    info = re.search(
        r"(\d{1,2}\.\d{1,2}\.\d{4})\s*,\s*([^,]+?)\s*,\s*([^,]+?)\s*,\s*"
        r"(\d+(?:\.\d+)?)\s*,\s*([\d.]+)\s*pengguna", text)
    if info:
        detail["tanggal_rilis"] = info.group(1)
        detail["kategori"] = info.group(2).strip()
        detail["status"] = info.group(3).strip()
        detail["rating"] = info.group(4)
        detail["pengguna"] = info.group(5)

    latest = re.search(r"Terbaru:\s*(Season\s+\d+\s+Episode\s+\d+)", text, re.IGNORECASE)
    if latest:
        detail["episode_terbaru"] = latest.group(1)

    # Sinopsis + genre, mis. "Judul (2024) - Crime, Drama, Fantasy: <sinopsis>"
    synopsis = re.search(r"\(\d{4}\)\s*-\s*([^:]{2,60}):\s*(.+?)\s*Cuplikan",
                         text, re.IGNORECASE)
    if synopsis:
        detail["genre"] = [g.strip() for g in synopsis.group(1).split(",")]
        detail["sinopsis"] = synopsis.group(2).strip()

    trailer = re.search(r"youtube\.com/embed/[\w-]+", html)
    if trailer:
        detail["trailer_youtube"] = "https://www." + trailer.group(0)

    # Pemeran biasanya disebut di deskripsi meta: "... aksi seru A, B, C"
    description = re.search(r"Description:\s*(.+?)(?:Published:|$)", text)
    if description:
        cast = re.search(r"aksi seru\s+(.+)$", description.group(1).strip())
        if cast:
            detail["pemeran"] = cast.group(1).strip()

    # Judul terkait: link detail lain di halaman ini (selain dirinya).
    related = []
    for link in root.iter("a"):
        href = link.attrs.get("href", "").strip()
        if DETAIL_HREF.match(href):
            related_url = absolute(href)
            title = link.attrs.get("title", "").strip() or link.text()
            if related_url != url and title and title not in related:
                related.append(title)
    detail["terkait"] = related[:20]

    return detail


# ------------------------------------------------------------------ jaringan
class BlockedError(RuntimeError):
    pass


class Fetcher:
    def __init__(self, delay: float):
        self.delay = max(delay, 0.5)
        self.robots = urllib.robotparser.RobotFileParser()
        self.robots.set_url(BASE + "/robots.txt")
        try:
            self.robots.read()
        except Exception as exc:
            print(f"Peringatan: robots.txt tidak bisa dibaca ({exc}). "
                  "Lanjut dengan jeda dan berhenti bila dibatasi server.",
                  file=sys.stderr)
            self.robots = None

    def check_robots(self, url: str) -> None:
        if self.robots is not None and not self.robots.can_fetch(USER_AGENT, url):
            raise BlockedError(
                f"robots.txt melarang pengambilan {url} untuk user-agent ini. Berhenti.")

    def get(self, url: str) -> str:
        self.check_robots(url)
        last_error = None
        for attempt in range(3):
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    html = response.read().decode("utf-8", errors="replace")
                time.sleep(self.delay + random.uniform(0, 0.5))
                return html
            except urllib.error.HTTPError as exc:
                if exc.code in (401, 403, 429):
                    raise BlockedError(
                        f"Server membalas {exc.code} untuk {url}. "
                        "Ini tanda dibatasi/dilarang, berhenti tanpa memaksa.") from exc
                last_error = exc
            except urllib.error.URLError as exc:
                last_error = exc
            wait = (2 ** attempt) * 5
            print(f"Gagal mengambil {url} ({last_error}); coba lagi dalam {wait} dtk...",
                  file=sys.stderr)
            time.sleep(wait)
        raise RuntimeError(f"Gagal mengambil {url} setelah 3 percobaan: {last_error}")


# -------------------------------------------------------------------- output
CATALOG_FIELDS = ["judul", "url", "rating", "tahun", "episode", "season",
                  "durasi", "genre", "poster_url"]


def write_catalog(items: list[dict], out_dir: Path) -> None:
    with (out_dir / "catalog.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CATALOG_FIELDS)
        writer.writeheader()
        writer.writerows({k: i.get(k, "") for k in CATALOG_FIELDS} for i in items)
    with (out_dir / "catalog.jsonl").open("w", encoding="utf-8") as fh:
        for item in items:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")


def load_done_urls(out_dir: Path) -> set[str]:
    done = set()
    detail_file = out_dir / "detail.jsonl"
    if detail_file.exists():
        for line in detail_file.read_text(encoding="utf-8").splitlines():
            try:
                done.add(json.loads(line)["url"])
            except (json.JSONDecodeError, KeyError):
                continue
    return done


def load_catalog_urls(out_dir: Path) -> list[str]:
    catalog_file = out_dir / "catalog.jsonl"
    if not catalog_file.exists():
        raise SystemExit("catalog.jsonl belum ada. Jalankan --mode catalog dulu, "
                         "atau pakai --mode all.")
    return [json.loads(line)["url"]
            for line in catalog_file.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------------- main
PAGE_TEMPLATES = ["{base}?page={page}", "{base}/page/{page}",
                  "{base}?halaman={page}"]


def run_catalog(fetcher: Fetcher, out_dir: Path, years: list[int],
                limit_pages: int | None) -> list[dict]:
    items: dict[str, dict] = {}
    for year in years:
        base_url = f"{BASE}/year/{year}"
        print(f"Katalog tahun {year} halaman 1...")
        found, total_pages = parse_catalog(fetcher.get(base_url))
        for item in found:
            items[item["url"]] = item
        print(f"  {len(found)} judul, total halaman: {total_pages or 'tidak diketahui'}, "
              f"terkumpul {len(items)}.")

        max_page = total_pages or 1
        if limit_pages:
            max_page = min(max_page, limit_pages)
        if max_page < 2:
            continue

        # Temukan pola URL halaman berikutnya yang benar-benar memberi judul baru.
        template = None
        page = 2
        while page <= max_page:
            if template is None:
                for candidate in PAGE_TEMPLATES:
                    url = candidate.format(base=base_url, page=page)
                    found, _ = parse_catalog(fetcher.get(url))
                    new = [i for i in found if i["url"] not in items]
                    if new:
                        template = candidate
                        for item in new:
                            items[item["url"]] = item
                        print(f"  Halaman {page}: {len(new)} judul baru "
                              f"(pola URL: {candidate}), terkumpul {len(items)}.")
                        break
                if template is None:
                    print(f"  Halaman {page}: tidak ada pola URL yang memberi judul "
                          "baru, berhenti untuk tahun ini.")
                    break
            else:
                url = template.format(base=base_url, page=page)
                found, _ = parse_catalog(fetcher.get(url))
                new = [i for i in found if i["url"] not in items]
                for item in new:
                    items[item["url"]] = item
                print(f"  Halaman {page}: {len(new)} judul baru, terkumpul {len(items)}.")
                if not new:
                    break
            page += 1

    result = sorted(items.values(), key=lambda i: (i["tahun"], i["judul"].lower()))
    write_catalog(result, out_dir)
    (out_dir / "catalog.done").write_text(
        f"{len(result)} judul, tahun {sorted(set(years))}\n", encoding="utf-8")
    print(f"Selesai katalog: {len(result)} judul -> catalog.csv / catalog.jsonl")
    return result


def run_detail(fetcher: Fetcher, out_dir: Path, urls: list[str],
               limit_detail: int | None) -> None:
    done = load_done_urls(out_dir)
    todo = [u for u in urls if u not in done]
    if limit_detail:
        todo = todo[:limit_detail]
    print(f"Detail: {len(todo)} judul akan diambil ({len(done)} sudah ada dan dilewati).")
    for i, url in enumerate(todo, 1):
        detail = parse_detail(fetcher.get(url), url)
        with (out_dir / "detail.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(detail, ensure_ascii=False) + "\n")
        print(f"  [{i}/{len(todo)}] {detail['judul'] or url} "
              f"({detail['episode_terbaru'] or 'episode terbaru tidak tercantum'})")
    print("Selesai detail -> detail.jsonl (resume: judul yang sudah ada dilewati)")


def self_test() -> None:
    catalog_html = """
    <div><a href="/contoh-drama-2025" title="Contoh Drama">
      <img src="/poster.jpg" alt="Contoh Drama"></a>
      <span>8.4 2025 EPS 6 S.2</span><span>Drama, Crime</span>
      <h3><a href="/contoh-drama-2025">Contoh Drama</a></h3></div>
    <h2>Halaman 1 dari 34 total halaman</h2>"""
    items, total = parse_catalog(catalog_html)
    assert total == 34 and len(items) == 1, items
    assert items[0]["judul"] == "Contoh Drama"
    assert items[0]["rating"] == "8.4" and items[0]["tahun"] == "2025"
    assert items[0]["episode"] == "6" and items[0]["season"] == "2"
    assert items[0]["genre"] == "Drama, Crime"
    assert items[0]["poster_url"].endswith("/poster.jpg")

    detail_html = """
    <meta property="og:image" content="/poster-besar.jpg">
    <meta property="og:title" content="Nonton Contoh Drama (2025)">
    <p>21.9.2025, Asian, Ongoing, 8.4, 1.386 pengguna</p>
    <p>Terbaru: Season 1 Episode 14</p>
    <p>Contoh Drama (2025) - Crime, Drama, Fantasy: Sinopsis contoh di sini.</p>
    <h2>Cuplikan Series</h2>
    <iframe src="https://www.youtube.com/embed/abc123"></iframe>
    <p>Description: Streaming Contoh Drama gratis. Saksikan di Lk21 aksi seru
       Park Shin-Hye, Kim Jae-young Published: 2025-09-21</p>"""
    detail = parse_detail(detail_html, BASE + "/contoh-drama-2025")
    assert detail["tanggal_rilis"] == "21.9.2025"
    assert detail["kategori"] == "Asian" and detail["status"] == "Ongoing"
    assert detail["rating"] == "8.4" and detail["pengguna"] == "1.386"
    assert detail["episode_terbaru"] == "Season 1 Episode 14"
    assert detail["genre"] == ["Crime", "Drama", "Fantasy"]
    assert detail["sinopsis"] == "Sinopsis contoh di sini."
    assert detail["trailer_youtube"].endswith("/embed/abc123")
    assert "Park Shin-Hye" in detail["pemeran"]
    print("Self-test lulus: parser katalog dan detail bekerja (tanpa jaringan).")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--mode", choices=["catalog", "detail", "all"], default="catalog")
    parser.add_argument("--years", type=int, nargs="+", default=[2026, 2025],
                        help="tahun katalog yang diambil (default: 2026 2025)")
    parser.add_argument("--limit-pages", type=int, default=None,
                        help="batasi halaman katalog per tahun (untuk uji coba)")
    parser.add_argument("--limit-detail", type=int, default=None,
                        help="batasi jumlah detail (untuk uji coba/bertahap)")
    parser.add_argument("--delay", type=float, default=2.0,
                        help="jeda antar-request dalam detik (default 2, minimum 0.5)")
    parser.add_argument("--output", default="data",
                        help="folder output (default: data)")
    parser.add_argument("--self-test", action="store_true",
                        help="uji parser secara offline, tanpa mengambil web")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    fetcher = Fetcher(args.delay)
    try:
        if args.mode in ("catalog", "all"):
            items = run_catalog(fetcher, out_dir, args.years, args.limit_pages)
            urls = [i["url"] for i in items]
        else:
            urls = load_catalog_urls(out_dir)
        if args.mode in ("detail", "all"):
            run_detail(fetcher, out_dir, urls, args.limit_detail)
    except BlockedError as exc:
        print(f"Berhenti: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Uji scraper MusicBrainz melawan server WS/2 tiruan (tanpa jaringan luar).

Jalankan: python3 -m unittest test_musicbrainz_scraper -v
"""

import json
import sys
import tempfile
import threading
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import musicbrainz_scraper as scraper  # noqa: E402

ARTISTS = [{"id": f"mbid-{i}", "name": f"A{i}"} for i in (1, 2, 3)]
GENRES = [{"id": f"genre-{i}", "name": f"G{i}"} for i in (1, 2)]


class FakeMusicBrainz(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        limit = int(params["limit"][0])
        offset = int(params["offset"][0])
        if parsed.path.endswith("/genre/all"):
            body = {
                "genre-count": len(GENRES),
                "genre-offset": offset,
                "genres": GENRES[offset:offset + limit],
            }
        else:
            body = {
                "count": len(ARTISTS),
                "offset": offset,
                "artists": ARTISTS[offset:offset + limit],
            }
        raw = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


class ScraperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeMusicBrainz)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/ws/2"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_pagination_dedupe_and_done_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            summary = scraper.scrape_entity(
                "artist", data, self.url, query="*", limit=2, delay=0,
                max_pages=None, start_offset=None)
            self.assertTrue(summary["done"])
            self.assertEqual(summary["written"], 3)
            lines = (data / "artist.jsonl").read_text().strip().splitlines()
            self.assertEqual([json.loads(l)["id"] for l in lines],
                             ["mbid-1", "mbid-2", "mbid-3"])
            self.assertTrue((data / "artist.done").exists())

            again = scraper.scrape_entity(
                "artist", data, self.url, query="*", limit=2, delay=0,
                max_pages=None, start_offset=None)
            self.assertEqual(again["written"], 0)

    def test_resume_and_genre_all(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            first = scraper.scrape_entity(
                "artist", data, self.url, query="*", limit=2, delay=0,
                max_pages=1, start_offset=None)
            self.assertFalse(first["done"])
            self.assertEqual(first["written"], 2)

            second = scraper.scrape_entity(
                "artist", data, self.url, query="*", limit=2, delay=0,
                max_pages=None, start_offset=None)
            self.assertTrue(second["done"])
            self.assertEqual(second["written"], 1)

            genre = scraper.scrape_entity(
                "genre", data, self.url, query="*", limit=100, delay=0,
                max_pages=None, start_offset=None)
            self.assertTrue(genre["done"])
            self.assertEqual(genre["written"], 2)


if __name__ == "__main__":
    unittest.main()

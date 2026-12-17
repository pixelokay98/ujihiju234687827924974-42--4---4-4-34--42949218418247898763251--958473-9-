#!/usr/bin/env python3
"""Uji scraper AniList melawan server GraphQL tiruan (tanpa jaringan luar).

Jalankan: python3 -m unittest test_anilist_scraper -v
"""

import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anilist_scraper as scraper  # noqa: E402

ENTRIES = {
    "ANIME": [{"id": i, "title": {"romaji": f"A{i}"}} for i in (1, 2, 3)],
    "MANGA": [{"id": 10, "title": {"romaji": "M"}}],
}


class FakeAniList(BaseHTTPRequestHandler):
    def do_POST(self):  # noqa: N802
        length = int(self.headers["Content-Length"])
        payload = json.loads(self.rfile.read(length))
        variables = payload["variables"]
        entries = ENTRIES[variables["type"]]
        if "ID_DESC" in payload["query"]:
            media = [max(entries, key=lambda e: e["id"])]
            page_info = {"currentPage": 1, "hasNextPage": False}
        else:
            wanted = set(variables["idIn"])
            matched = [e for e in entries if e["id"] in wanted]
            per_page = variables["perPage"]
            start = (variables["page"] - 1) * per_page
            media = matched[start:start + per_page]
            page_info = {
                "currentPage": variables["page"],
                "hasNextPage": start + per_page < len(matched),
            }
        body = json.dumps({"data": {"Page": {
            "pageInfo": page_info, "media": media,
        }}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class ScraperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeAniList)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_pagination_dedupe_and_done_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            summary = scraper.scrape_type(
                "ANIME", data, self.url, per_page=2, delay=0,
                max_pages=None, start_id=None)
            self.assertTrue(summary["done"])
            self.assertEqual(summary["written"], 3)
            lines = (data / "anime.jsonl").read_text().strip().splitlines()
            self.assertEqual([json.loads(l)["id"] for l in lines], [1, 2, 3])
            self.assertTrue((data / "anime.done").exists())
            state = json.loads((data / "state.json").read_text())
            self.assertEqual(state["anime"]["max_id"], 3)
            self.assertEqual(state["anime"]["total_written"], 3)

            # Jalan kedua: sudah .done, tidak menulis apa-apa lagi.
            again = scraper.scrape_type(
                "ANIME", data, self.url, per_page=2, delay=0,
                max_pages=None, start_id=None)
            self.assertEqual(again["written"], 0)

    def test_resume_from_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            first = scraper.scrape_type(
                "ANIME", data, self.url, per_page=2, delay=0,
                max_pages=1, start_id=None)
            self.assertFalse(first["done"])
            self.assertEqual(first["written"], 2)

            second = scraper.scrape_type(
                "ANIME", data, self.url, per_page=2, delay=0,
                max_pages=None, start_id=None)
            self.assertTrue(second["done"])
            self.assertEqual(second["written"], 1)  # hanya id 3 yang baru


if __name__ == "__main__":
    unittest.main()

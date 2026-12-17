#!/usr/bin/env python3
"""Uji scraper Wibuku melawan listing tiruan (tanpa jaringan luar).

Jalankan: python3 -m unittest test_wibuku_scraper -v
"""

import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wibuku_scraper as scraper  # noqa: E402

SAMPLE_HTML = """<html><head>
<title>Wibuku - Nonton Anime - Apps on Google Play</title>
<meta property="og:description" content="Nonton anime subtitle Indonesia">
<script type="application/ld+json">
{"aggregateRating": {"ratingValue": "4.3333", "ratingCount": "353114"}}
</script></head><body>
<div>Updated on</div><div>Nov 10, 2026</div>
</body></html>"""


class FakePlay(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        raw = SAMPLE_HTML.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


class ScraperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakePlay)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_parse_listing(self):
        snapshot = scraper.parse_listing(SAMPLE_HTML)
        self.assertEqual(snapshot["package_id"], "wibuku.app.wibuku")
        self.assertEqual(snapshot["title"], "Wibuku - Nonton Anime")
        self.assertAlmostEqual(snapshot["rating"], 4.3333)
        self.assertEqual(snapshot["ratings_count"], 353114)
        self.assertEqual(snapshot["updated_on"], "Nov 10, 2026")

    def test_scrape_writes_snapshot_and_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            snapshot = scraper.scrape(data, self.url)
            self.assertEqual(snapshot["title"], "Wibuku - Nonton Anime")
            lines = (data / "app.jsonl").read_text().strip().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["package_id"],
                             "wibuku.app.wibuku")
            self.assertTrue((data / "app.done").exists())


if __name__ == "__main__":
    unittest.main()

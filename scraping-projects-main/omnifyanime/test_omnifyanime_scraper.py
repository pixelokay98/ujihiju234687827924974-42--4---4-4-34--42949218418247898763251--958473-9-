import json, os, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import omnifyanime_scraper as scraper

PAGES = {1: [{"id": "a", "judul": "A"}, {"id": "b", "judul": "B"}],
         2: [{"id": "b", "judul": "B"}, {"id": "c", "judul": "C"}],
         3: []}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.headers.get("X-API-Key") != "test-key":
            body = json.dumps({"success": False, "error": {"code": "UNAUTHORIZED"}}).encode()
            self.send_response(401); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        page = int(parse_qs(urlparse(self.path).query).get("page", ["1"])[0])
        body = json.dumps({"success": True, "data": PAGES.get(page, [])}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

class ScraperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.server.shutdown()

    def test_pagination_dedupe_done(self):
        with tempfile.TemporaryDirectory() as d:
            written = scraper.harvest(self.base, "test-key", d, per_page=2, delay=0)
            lines = Path(d, "anime.jsonl").read_text().strip().splitlines()
            self.assertEqual(written, 3); self.assertEqual(len(lines), 3)
            self.assertTrue(Path(d, "anime.done").exists())

    def test_resume_and_auth(self):
        with tempfile.TemporaryDirectory() as d:
            scraper.harvest(self.base, "test-key", d, per_page=2, delay=0, max_pages=1)
            written = scraper.harvest(self.base, "test-key", d, per_page=2, delay=0)
            self.assertEqual(written, 1)
            with self.assertRaises(scraper.AuthError):
                scraper.fetch_page(self.base, "salah", 1, 2)
        os.environ.pop("OMNIFYANIME_API_KEY", None)
        self.assertEqual(scraper.main([]), 2)

if __name__ == "__main__":
    unittest.main()

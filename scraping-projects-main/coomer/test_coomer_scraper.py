import gzip
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

import coomer_scraper

CREATORS = [
    {"id": "a1", "name": "Alice", "service": "onlyfans", "favorited": 10,
     "updated": "2026-01-01T00:00:00", "indexed": "2025-01-01T00:00:00"},
    {"id": "b2", "name": "Bob", "service": "fansly", "favorited": 5,
     "updated": "2026-01-02T00:00:00", "indexed": "2025-01-02T00:00:00"},
    {"id": "a1", "name": "Alice", "service": "onlyfans", "favorited": 11,
     "updated": "2026-01-03T00:00:00", "indexed": "2025-01-01T00:00:00"},
]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/creators":
            self.send_response(404); self.end_headers(); return
        assert self.headers.get("Accept") == "text/css"
        body = gzip.compress(json.dumps(CREATORS).encode())
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class HarvestTest(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.api = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()

    def test_dedupe_and_done_marker(self):
        with TemporaryDirectory() as tmp:
            state = coomer_scraper.harvest(tmp, self.api)
            rows = [json.loads(x) for x in Path(tmp, "creators.jsonl").read_text().splitlines()]
            self.assertEqual(state["source_total"], 3)
            self.assertEqual(len(rows), 2)
            self.assertTrue(Path(tmp, "creators.done").exists())
            self.assertEqual(set(rows[0]), set(coomer_scraper.FIELDS))

    def test_resume_and_service_filter(self):
        with TemporaryDirectory() as tmp:
            coomer_scraper.harvest(tmp, self.api, service="onlyfans")
            state = coomer_scraper.harvest(tmp, self.api)
            rows = [json.loads(x) for x in Path(tmp, "creators.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 2)
            self.assertEqual(state["written_this_run"], 1)


if __name__ == "__main__":
    unittest.main()

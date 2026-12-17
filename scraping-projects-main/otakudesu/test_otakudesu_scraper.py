import json, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
sys.path.insert(0, os.path.dirname(__file__))
import otakudesu_scraper as s

def card(slug, title):
    return (f'<article class="anime-card" data-anime="{slug}">'
            f'<span class="total-count">12</span><span class="anime-type">TV</span>'
            f'<a class="anime-name" title="{title}" href="/anime/{slug}">{title}</a>'
            f'<a href="/tahun/2020">2020</a><a href="/genre/action">Action</a></article>')

PAGES = {"/all": card("a-sub-indo", "A") + card("b-sub-indo", "B") + '<a href="/all?page=2">2</a>',
         "/all?page=2": card("b-sub-indo", "B") + card("c-sub-indo", "C")}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGES.get(self.path)
        self.send_response(200 if body else 404); self.end_headers()
        self.wfile.write((body or "").encode())
    def log_message(self, *a): pass

class Test(unittest.TestCase):
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_port}"
        self.dir = tempfile.mkdtemp()
    def tearDown(self): self.srv.shutdown()
    def test_pagination_dedupe_done(self):
        w, total, state = s.harvest(self.base, self.dir, delay=0)
        self.assertEqual((w, total), (3, 3))
        self.assertTrue(os.path.exists(os.path.join(self.dir, "catalog.done")))
        rows = [json.loads(l) for l in open(os.path.join(self.dir, "catalog.jsonl"))]
        self.assertEqual(rows[0]["genres"], ["Action"]); self.assertEqual(rows[0]["year"], 2020)
    def test_resume_no_duplicates(self):
        s.harvest(self.base, self.dir, delay=0, max_pages=1)
        w, total, _ = s.harvest(self.base, self.dir, delay=0)
        self.assertEqual(total, 3)

if __name__ == "__main__":
    unittest.main()

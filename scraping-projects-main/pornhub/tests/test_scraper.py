import json, os, sys, unittest
from unittest.mock import patch, MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pornhub_scraper as ph
import urllib.error

def fake_resp(body, ct="application/json"):
    r = MagicMock(); r.read.return_value = body
    r.headers.get.return_value = ct
    r.__enter__ = lambda s: r; r.__exit__ = lambda s, *a: False
    return r

class TestFetch(unittest.TestCase):
    def test_json_ok(self):
        with patch("urllib.request.urlopen", return_value=fake_resp(b'{"a":1}')):
            self.assertEqual(ph.fetch_json("https://x"), {"a": 1})
    def test_html_interstitial_retries_then_ok(self):
        seq = [fake_resp(b"<html>", "text/html"), fake_resp(b'{"a":2}')]
        with patch("urllib.request.urlopen", side_effect=seq), patch("time.sleep"):
            self.assertEqual(ph.fetch_json("https://x"), {"a": 2})
    def test_429_raises_rate_limited(self):
        e = urllib.error.HTTPError("https://x", 429, "slow", {"Retry-After": "60"}, None)
        with patch("urllib.request.urlopen", side_effect=e):
            with self.assertRaises(ph.RateLimited): ph.fetch("https://x")
    def test_remote_disconnected_retried(self):
        import http.client
        seq = [http.client.RemoteDisconnected("closed"), fake_resp(b'{"a":3}')]
        with patch("urllib.request.urlopen", side_effect=seq), patch("time.sleep"):
            self.assertEqual(ph.fetch_json("https://x"), {"a": 3})
    def test_403_raises(self):
        e = urllib.error.HTTPError("https://x", 403, "no", {}, None)
        with patch("urllib.request.urlopen", side_effect=e):
            with self.assertRaises(RuntimeError): ph.fetch("https://x")

class TestState(unittest.TestCase):
    def test_existing_ids_dedupe(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with patch.object(ph, "DATA", d):
                ph.append_jsonl("videos.jsonl", [{"video_id": "a"}, {"video_id": "b"}])
                self.assertEqual(ph.existing_ids("videos.jsonl", "video_id"), {"a", "b"})
    def test_unit_marker_only_after_success(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with patch.object(ph, "DATA", d):
                h = ph.Harvester(delay=0)
                h.unit("ok", lambda: 5)
                h.unit("bad", lambda: (_ for _ in ()).throw(RuntimeError("boom")))
                st = ph.load_state()
                self.assertIn("ok", st["done_units"]); self.assertNotIn("bad", st["done_units"])
                self.assertEqual(st["counts"]["ok"], 5); self.assertEqual(len(st["failed"]), 1)
    def test_sitemap_url_parse(self):
        import re
        body = "<url><loc>https://www.pornhub.com/view_video.php?viewkey=abc</loc></url>"
        self.assertEqual(re.findall(r"<loc>(.*?)</loc>", body),
                         ["https://www.pornhub.com/view_video.php?viewkey=abc"])

class TestFemaleOnlyVideos(unittest.TestCase):
    def test_categories_exist_in_official_list(self):
        p = os.path.join(os.path.dirname(__file__), "..", "data", "categories.json")
        if not os.path.exists(p): self.skipTest("categories.json not harvested yet")
        official = {c["category"] for c in json.load(open(p))}
        self.assertTrue(set(ph.FEMALE_ONLY_CATEGORIES) <= official)
    def test_no_male_or_gay_categories(self):
        for c in ph.FEMALE_ONLY_CATEGORIES:
            self.assertNotIn("gay", c); self.assertNotIn("male", c.replace("female", ""))
            self.assertNotIn("futanari", c); self.assertNotIn("trans", c)
        for core in ("lesbian", "solo-female", "masturbation", "squirt"):
            self.assertIn(core, ph.FEMALE_ONLY_CATEGORIES)
    def test_repeat_page_detection(self):
        self.assertTrue(ph.is_repeat_page("abc", "abc"))
        self.assertFalse(ph.is_repeat_page("abc", "def"))
        self.assertFalse(ph.is_repeat_page(None, "abc"))
        self.assertFalse(ph.is_repeat_page("abc", None))

if __name__ == "__main__":
    unittest.main()

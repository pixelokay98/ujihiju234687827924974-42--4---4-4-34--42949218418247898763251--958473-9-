#!/usr/bin/env python3
"""Unit tests for cosplaytele_scraper (no network except mocked fetch)."""

import http.client
import json
import os
import tempfile
import unittest
import urllib.error
from unittest import mock

import cosplaytele_scraper as cs

TG_FIXTURE = """
<div class="tgme_widget_message_wrap js-widget_message_wrap">
 <div class="tgme_widget_message text_not_supported_wrap js-widget_message" data-post="cosplaytele2/9542">
  <div class="tgme_widget_message_text js-message_text">Some Cosplayer cosplay Carlotta – Wuthering Waves<br><br><a href="https://cosplaytele.com/carlotta/" target="_blank">https://cosplaytele.com/carlotta/</a><br><br>@cosplaytele2</div>
  <a class="tgme_widget_message_photo_wrap grouped_media_wrap blured js-message_photo" style="background-image:url('https://cdn5.telesco.pe/file/AAA111.jpg')"></a>
  <a class="tgme_widget_message_photo_wrap grouped_media_wrap blured js-message_photo" style="background-image:url('https://cdn5.telesco.pe/file/BBB222.jpg')"></a>
  <div class="tgme_widget_message_reactions js-message_reactions"><span class="tgme_reaction"><i class="emoji" style="background-image:url('//telegram.org/img/emoji/40/E29DA4.png')"><b>❤</b></i>67</span><span class="tgme_reaction"><i class="emoji"><b>🔥</b></i>1.2K</span></div>
  <div class="tgme_widget_message_footer compact js-message_footer">
   <span class="tgme_widget_message_views">30.9K</span>
   <a class="tgme_widget_message_date" href="https://t.me/cosplaytele2/9542"><time datetime="2026-11-28T16:41:55+00:00">16:41</time></a>
  </div>
 </div>
</div>
<div class="tgme_widget_message_wrap js-widget_message_wrap">
 <div class="tgme_widget_message text_not_supported_wrap js-widget_message" data-post="cosplaytele2/9540">
  <a class="tgme_widget_message_photo_wrap grouped_media_wrap blured js-message_photo" style="background-image:url('https://cdn5.telesco.pe/file/CCC333.jpg')"></a>
  <div class="tgme_widget_message_footer compact js-message_footer">
   <span class="tgme_widget_message_views">950</span>
   <a class="tgme_widget_message_date" href="https://t.me/cosplaytele2/9540"><time datetime="2026-11-28T15:00:00+00:00">15:00</time></a>
  </div>
 </div>
</div>
"""


class TestParseViews(unittest.TestCase):
    def test_values(self):
        self.assertEqual(cs.parse_views("30.9K"), 30900)
        self.assertEqual(cs.parse_views("1.2M"), 1200000)
        self.assertEqual(cs.parse_views("950"), 950)
        self.assertEqual(cs.parse_views("2,345"), 2345)
        self.assertIsNone(cs.parse_views(""))
        self.assertIsNone(cs.parse_views(None))
        self.assertIsNone(cs.parse_views("abc"))


class TestParseTelegramPage(unittest.TestCase):
    def setUp(self):
        self.posts = cs.parse_telegram_page(TG_FIXTURE)

    def test_two_posts_with_ids(self):
        self.assertEqual([p["id"] for p in self.posts], [9542, 9540])

    def test_text_and_site_link(self):
        p = self.posts[0]
        self.assertIn("Carlotta", p["text"])
        self.assertIn("\n", p["text"])
        self.assertEqual(p["site_links"], ["https://cosplaytele.com/carlotta/"])

    def test_views_date_reactions_photos(self):
        p = self.posts[0]
        self.assertEqual(p["views"], 30900)
        self.assertEqual(p["views_display"], "30.9K")
        self.assertEqual(p["date"], "2026-11-28T16:41:55+00:00")
        self.assertEqual(p["reactions"], {"❤": 67, "🔥": 1200})
        self.assertEqual(p["photos"], [
            "https://cdn5.telesco.pe/file/AAA111.jpg",
            "https://cdn5.telesco.pe/file/BBB222.jpg",
        ])

    def test_photo_only_post(self):
        p = self.posts[1]
        self.assertEqual(p["text"], "")
        self.assertEqual(p["views"], 950)
        self.assertEqual(p["photos"], ["https://cdn5.telesco.pe/file/CCC333.jpg"])
        self.assertEqual(p["reactions"], {})

    def test_real_audit_html(self):
        raw = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "data", "raw", "tg_preview.html")
        if not os.path.exists(raw):
            self.skipTest("raw audit html not present")
        with open(raw, encoding="utf-8") as fh:
            posts = cs.parse_telegram_page(fh.read())
        self.assertEqual(len(posts), 7)
        self.assertEqual(posts[0]["id"], 9542)
        self.assertEqual(posts[-1]["id"], 9563)
        self.assertEqual(posts[0]["views"], 30900)
        self.assertIn("❤", posts[0]["reactions"])
        self.assertTrue(posts[0]["photos"])
        self.assertTrue(posts[0]["site_links"][0].startswith(
            "https://cosplaytele.com/"))


class TestStorageDedupeResume(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "out.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def test_dedupe_by_id(self):
        ids = cs.load_ids(self.path)
        with open(self.path, "a", encoding="utf-8") as fh:
            for item in ({"id": 1}, {"id": 2}, {"id": 1}, {"id": 3}):
                if item["id"] not in ids:
                    fh.write(json.dumps(item) + "\n")
                    ids.add(item["id"])
        self.assertEqual(cs.count_lines(self.path), 3)
        self.assertEqual(cs.load_ids(self.path), {1, 2, 3})

    def test_telegram_resume_cursor_is_min_id(self):
        self.assertIsNone(cs.next_before(set()))
        self.assertEqual(cs.next_before({9542, 9540, 9563}), 9540)

    def test_state_roundtrip_and_marker(self):
        with mock.patch.object(cs, "STATE_PATH",
                               os.path.join(self.tmp.name, "state.json")):
            state = {"phases": {"posts": {"next_page": 5, "total": 5742}}}
            cs.save_state(state)
            loaded = cs.load_state()
            self.assertEqual(loaded["phases"]["posts"]["next_page"], 5)
            self.assertEqual(loaded["phases"]["posts"]["total"], 5742)


class TestFetchErrors(unittest.TestCase):
    def test_remote_disconnected_retried_then_fetch_failed(self):
        calls = {"n": 0}

        def boom(req, timeout=None):
            calls["n"] += 1
            raise http.client.RemoteDisconnected("dropped")

        with mock.patch.object(cs.time, "sleep", lambda s: None):
            with self.assertRaises(cs.FetchFailed):
                cs.fetch_bytes("https://example.invalid/x", opener=boom)
        self.assertEqual(calls["n"], cs.RETRIES)

    def test_http_429_stops_immediately(self):
        def too_many(req, timeout=None):
            raise urllib.error.HTTPError(
                req.full_url, 429, "Too Many Requests", {}, None)

        with self.assertRaises(cs.StopHarvest) as ctx:
            cs.fetch_bytes("https://example.invalid/x", opener=too_many)
        self.assertIn("STOP 429", str(ctx.exception))

    def test_http_403_is_block_stop(self):
        def forbidden(req, timeout=None):
            raise urllib.error.HTTPError(
                req.full_url, 403, "Forbidden", {}, None)

        with self.assertRaises(cs.StopHarvest) as ctx:
            cs.fetch_bytes("https://example.invalid/x", opener=forbidden)
        self.assertIn("STOP BLOCKED", str(ctx.exception))


class TestUrls(unittest.TestCase):
    def test_media_fields_trimmed(self):
        for field in ("id", "source_url", "media_details", "mime_type"):
            self.assertIn(field, cs.MEDIA_FIELDS)
        url = (f"{cs.WP}/media?per_page=100&page=1"
               f"&_fields={cs.MEDIA_FIELDS}")
        self.assertIn("_fields=", url)
        self.assertNotIn("content", cs.MEDIA_FIELDS)


if __name__ == "__main__":
    unittest.main(verbosity=2)

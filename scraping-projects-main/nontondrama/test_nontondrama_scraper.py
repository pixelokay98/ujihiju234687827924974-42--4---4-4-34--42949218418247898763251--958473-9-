import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
import nontondrama_scraper as s

CATALOG_HTML = """
<div><a href="/contoh-drama-2025" title="Contoh Drama">
  <img src="/poster.jpg" alt="Contoh Drama"></a>
  <span>8.4 2025 EPS 6 S.2</span><span>Drama, Crime</span>
  <h3><a href="/contoh-drama-2025">Contoh Drama</a></h3></div>
<h2>Halaman 1 dari 34 total halaman</h2>"""

DETAIL_HTML = """
<meta property="og:image" content="/poster-besar.jpg">
<meta property="og:title" content="Nonton Contoh Drama (2025)">
<p>21.9.2025, Asian, Ongoing, 8.4, 1.386 pengguna</p>
<p>Terbaru: Season 1 Episode 14</p>
<p>Contoh Drama (2025) - Crime, Drama, Fantasy: Sinopsis contoh di sini.</p>
<h2>Cuplikan Series</h2>
<iframe src="https://www.youtube.com/embed/abc123"></iframe>
<p>Description: Streaming Contoh Drama gratis. Saksikan di Lk21 aksi seru
   Park Shin-Hye, Kim Jae-young Published: 2025-09-21</p>"""


class Test(unittest.TestCase):
    def test_parse_catalog(self):
        items, total = s.parse_catalog(CATALOG_HTML)
        self.assertEqual(total, 34)
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["judul"], "Contoh Drama")
        self.assertEqual(item["rating"], "8.4")
        self.assertEqual(item["tahun"], "2025")
        self.assertEqual(item["episode"], "6")
        self.assertEqual(item["season"], "2")
        self.assertEqual(item["genre"], "Drama, Crime")
        self.assertTrue(item["poster_url"].endswith("/poster.jpg"))

    def test_parse_detail(self):
        detail = s.parse_detail(DETAIL_HTML, s.BASE + "/contoh-drama-2025")
        self.assertEqual(detail["tanggal_rilis"], "21.9.2025")
        self.assertEqual(detail["kategori"], "Asian")
        self.assertEqual(detail["status"], "Ongoing")
        self.assertEqual(detail["rating"], "8.4")
        self.assertEqual(detail["pengguna"], "1.386")
        self.assertEqual(detail["episode_terbaru"], "Season 1 Episode 14")
        self.assertEqual(detail["genre"], ["Crime", "Drama", "Fantasy"])
        self.assertEqual(detail["sinopsis"], "Sinopsis contoh di sini.")
        self.assertTrue(detail["trailer_youtube"].endswith("/embed/abc123"))
        self.assertIn("Park Shin-Hye", detail["pemeran"])


if __name__ == "__main__":
    unittest.main()

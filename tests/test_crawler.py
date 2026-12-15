import unittest
from unittest.mock import Mock, patch

import crawler

ATOM = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry><id>https://arxiv.org/abs/123</id><title> A
 title </title><summary> Some
 abstract </summary></entry>
  <entry><id>missing</id><title>Incomplete</title></entry>
</feed>'''

class CrawlerTests(unittest.TestCase):
    @patch("crawler.requests.get")
    def test_parses_atom_and_normalizes_text(self, get):
        response = Mock(content=ATOM)
        get.return_value = response
        self.assertEqual(crawler.crawl_arxiv(), [{
            "title": "A title", "summary": "Some abstract",
            "link": "https://arxiv.org/abs/123"
        }])
        get.assert_called_once()
        self.assertTrue(get.call_args.args[0].startswith("https://"))
        self.assertEqual(get.call_args.kwargs["timeout"], 30)

    @patch("crawler.requests.get")
    def test_http_failure_returns_legacy_fallback(self, get):
        response = Mock()
        response.raise_for_status.side_effect = crawler.requests.HTTPError("bad status")
        get.return_value = response
        self.assertEqual(crawler.crawl_arxiv()[0]["title"], "API Error Fallback")

    @patch("crawler.requests.get")
    def test_malformed_xml_returns_legacy_fallback(self, get):
        get.return_value = Mock(content=b"<feed>")
        self.assertEqual(crawler.crawl_arxiv()[0]["title"], "API Error Fallback")

if __name__ == "__main__":
    unittest.main()

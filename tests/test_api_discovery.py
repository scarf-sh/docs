"""Integration checks against a freshly built documentation site.

Run with: python -m unittest discover -s tests -v
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ApiDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = tempfile.TemporaryDirectory()
        cls.site = Path(cls.output.name) / "site"
        subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--site-dir", str(cls.site)],
            check=True,
        )
        cls.index = json.loads((cls.site / "search/search_index.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.output.cleanup()

    def test_api_search_entry_links_directly_to_current_reference(self):
        entries = [doc for doc in self.index["docs"] if doc["title"] == "API Docs"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["location"], "https://api-docs.scarf.sh/v2.html")
        self.assertIn("v3", entries[0]["text"])

    def test_legacy_api_content_is_not_published_or_indexed(self):
        self.assertFalse((self.site / "api-v2").exists())
        self.assertFalse((self.site / "api-v2.html").exists())
        self.assertFalse((self.site / "api-v2-public.json").exists())
        self.assertNotIn("api-v2", (self.site / "sitemap.xml").read_text())
        self.assertFalse(any("api-v2" in doc["location"] for doc in self.index["docs"]))

    def test_api_navigation_is_top_level(self):
        from mkdocs.config import load_config
        nav = load_config()["nav"]
        self.assertIn({"API Docs": "https://api-docs.scarf.sh/v2.html"}, nav)
        html = (self.site / "index.html").read_text()
        self.assertIn('href="https://api-docs.scarf.sh/v2.html"', html)

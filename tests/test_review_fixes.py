"""Regression tests for defects found in the 1.1.0 adversarial review (no network)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import aso_common  # noqa: E402
import keywords  # noqa: E402
import reviews_analyze as ra  # noqa: E402
import store_fetch as sf  # noqa: E402


def run_cli(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=ROOT)


class ReviewFixTests(unittest.TestCase):
    def test_user_language_drops_stopwords_after_singular(self):
        reviews = [{"rating": 5, "title": "great", "text": "It makes things simple, makes habits stick",
                    "date": "2026-12-01", "version": "1.0"}] * 3
        words = ra.analyze(reviews)["user_language_keywords"]
        self.assertNotIn("make", words)
        self.assertNotIn("thing", words)
        self.assertIn("habit", words)

    def test_report_lists_html_in_written(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "findings").mkdir()
            (Path(d) / "findings" / "aso-ios-metadata.json").write_text(json.dumps(
                {"category": "metadata", "platform": "ios", "score": 70,
                 "findings": [{"title": "x", "severity": "low"}]}))
            r = run_cli("scripts/report.py", "--audit-dir", d, "--format", "md,html")
            self.assertEqual(r.returncode, 0, r.stderr)
            written = json.loads(r.stdout)["written"]
            self.assertTrue(any(w.endswith("aso-report.html") for w in written))
            self.assertTrue((Path(d) / "aso-report.html").exists())

    def test_assets_manifest_without_screenshots_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "old-page.json"
            p.write_text(json.dumps({"title": "x", "subtitle": "y"}))  # pre-1.1 ios-page output
            r = run_cli("scripts/assets_check.py", "--platform", "ios", "--manifest", p)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(json.loads(r.stdout)["status"], "error")

    def test_keywords_cli_errors_are_json(self):
        r = run_cli("scripts/keywords.py", "coverage", "--listing", "/nonexistent.json", "--targets", "a")
        self.assertEqual(r.returncode, 2)
        out = json.loads(r.stdout)
        self.assertEqual(out["status"], "error")
        self.assertNotIn("Traceback", r.stderr)

    def test_store_listing_carries_id_and_genres(self):
        page = {"id": "123", "title": "App", "subtitle": "Sub", "description": "d", "promotional_text": "",
                "category": "Productivity"}
        lookup = {"id": 123, "bundle_id": "com.x", "primary_genre": "Productivity",
                  "genres": ["Productivity", "Health & Fitness"]}
        l = sf.build_ios_listing(page, lookup)
        self.assertEqual(l["id"], "123")
        self.assertEqual(l["genres"], ["Productivity", "Health & Fitness"])
        self.assertEqual(l["_source"], "store")
        # pack drops the app's category words when given this listing
        self.assertIn("productivity", keywords.category_words([l["primary_genre"], *l["genres"]]))

    def test_storefront_locales_single_source_and_valid(self):
        self.assertIn("vn", keywords.STOREFRONT_LOCALES)
        self.assertIn("sa", keywords.STOREFRONT_LOCALES)
        self.assertEqual(keywords.STOREFRONT_LOCALES["us"][0], "en-US")
        self.assertIn("vi", keywords.STOREFRONT_LOCALES["us"][1])
        for cc, (default, extra) in keywords.STOREFRONT_LOCALES.items():
            for loc in [default, *extra]:
                self.assertTrue(aso_common.valid_locale(loc, "ios"), f"{cc}: {loc}")
        self.assertEqual(set(keywords.STOREFRONT_LOCALES), set(aso_common.IOS_STOREFRONT_LANGS))


if __name__ == "__main__":
    unittest.main()

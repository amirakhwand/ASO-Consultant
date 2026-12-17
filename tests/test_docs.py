"""Offline tests for the docs group: scripts/web_check.py and doc cross-references.

Run:  python3 -m unittest discover -s tests -v
"""
import io
import json
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import web_check  # noqa: E402


def fake_fetcher(table):
    """table: url -> fetch() result dict (missing keys filled in)."""
    def _f(url, timeout=20):
        base = {"url": url, "final_url": url, "status": 404, "redirects": [], "content_type": "text/html",
                "body": b"not found", "error": None}
        base.update(table.get(url, {}))
        return base
    return _f


class WebCheckHtmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = web_check.analyze_html((FIX / "web_landing.html").read_text(), "https://example.com/")

    def test_h1_and_title(self):
        self.assertEqual(self.page["h1"], ["Habitly: the habit tracker that works offline"])
        self.assertTrue(self.page["title"].startswith("Habitly: Habit Tracker for iPhone & Android"))

    def test_smart_app_banner(self):
        b = self.page["smart_app_banner"]
        self.assertTrue(b["present"])
        self.assertEqual(b["app_id"], "123456789")
        self.assertEqual(b["app_argument"], "https://example.com/open/home")

    def test_json_ld_types_graph_and_rating(self):
        ld = self.page["json_ld"]
        self.assertEqual(ld["blocks"], 3)
        for t in ("MobileApplication", "SoftwareApplication", "Organization", "FAQPage", "AggregateRating",
                  "Offer", "Question"):
            self.assertIn(t, ld["types"])
        self.assertEqual(len(ld["parse_errors"]), 1)
        self.assertEqual(len(ld["app_entities"]), 1)
        self.assertEqual(ld["app_entities"][0]["aggregateRating"]["ratingCount"], "12500")
        self.assertTrue(ld["faq_page"])

    def test_store_links_and_params(self):
        links = {l["store"]: l for l in self.page["store_links"]}
        ios = links["app_store"]
        self.assertEqual(ios["app_id"], "123456789")
        self.assertEqual(ios["params"], {"pt": "118", "ct": "website-hero", "mt": "8"})
        self.assertTrue(ios["has_attribution"])
        self.assertIn("App Store", ios["text"])
        play = links["google_play"]
        self.assertEqual(play["package"], "com.example.habitly")
        self.assertFalse(play["has_attribution"])
        self.assertEqual(len(self.page["store_links"]), 2)  # /pricing is not a store link

    def test_faq(self):
        fq = self.page["faq"]
        self.assertTrue(fq["present"] and fq["faq_heading"] and fq["faq_page_jsonld"])
        self.assertGreaterEqual(fq["question_headings"], 3)  # two h3 + one <summary>
        self.assertEqual(fq["details_elements"], 1)

    def test_issues_for_good_page(self):
        checks = {(i["check"], i["severity"]) for i in web_check.issues_for(self.page)}
        self.assertIn(("json_ld", "medium"), checks)       # the broken block
        self.assertIn(("store_links", "low"), checks)      # Play link without referrer
        self.assertNotIn("h1", {c for c, _ in checks})
        self.assertNotIn("faq", {c for c, _ in checks})

    def test_bare_spa_page(self):
        page = web_check.analyze_html((FIX / "web_bare.html").read_text())
        checks = {i["check"] for i in web_check.issues_for(page)}
        self.assertTrue({"h1", "smart_app_banner", "json_ld", "store_links", "faq"} <= checks)

    def test_classify_store_link_variants(self):
        self.assertEqual(web_check.classify_store_link("itms-apps://itunes.apple.com/app/id42")["store"], "app_store")
        cpp = web_check.classify_store_link("https://apps.apple.com/app/id42?ppid=abc-123")
        self.assertTrue(cpp["has_attribution"])
        self.assertEqual(cpp["params"], {"ppid": "abc-123"})
        g = web_check.classify_store_link(
            "https://play.google.com/store/apps/details?id=a.b&referrer=utm_source%3Dsite")
        self.assertEqual(g["params"], {"referrer": "utm_source=site"})
        self.assertIsNone(web_check.classify_store_link("https://example.com/download"))


class WebCheckWellKnownTests(unittest.TestCase):
    AASA = json.dumps({"applinks": {"details": [{"appIDs": ["ABCDE12345.com.example.habitly"],
                                                 "components": [{"/": "/open/*"}]}]}}).encode()
    LINKS = json.dumps([{"relation": ["delegate_permission/common.handle_all_urls"],
                         "target": {"namespace": "android_app", "package_name": "com.example.habitly",
                                    "sha256_cert_fingerprints": ["AA:BB"]}}]).encode()

    def test_good_files(self):
        f = fake_fetcher({
            "https://example.com/.well-known/apple-app-site-association":
                {"status": 200, "content_type": "application/json", "body": self.AASA},
            "https://example.com/.well-known/assetlinks.json":
                {"status": 200, "content_type": "application/json; charset=utf-8", "body": self.LINKS},
        })
        wk = web_check.check_wellknown("https://example.com", fetcher=f)
        self.assertEqual(wk["aasa"]["app_ids"], ["ABCDE12345.com.example.habitly"])
        self.assertEqual(wk["aasa"]["issues"], [])
        self.assertEqual(wk["assetlinks"]["packages"], ["com.example.habitly"])
        self.assertEqual(wk["assetlinks"]["fingerprints"], 1)
        self.assertEqual(wk["assetlinks"]["issues"], [])

    def test_redirect_and_content_type_and_missing(self):
        f = fake_fetcher({
            "https://example.com/.well-known/apple-app-site-association":
                {"status": 200, "content_type": "application/octet-stream", "body": self.AASA,
                 "final_url": "https://www.example.com/.well-known/apple-app-site-association",
                 "redirects": [{"status": 301, "from": "https://example.com/.well-known/apple-app-site-association",
                                "to": "https://www.example.com/.well-known/apple-app-site-association"}]},
        })
        wk = web_check.check_wellknown("https://example.com/", fetcher=f)
        msgs = " ".join(wk["aasa"]["issues"])
        self.assertIn("redirect", msgs)
        self.assertIn("does not follow redirects", msgs)
        self.assertIn("application/octet-stream", msgs)
        self.assertTrue(wk["aasa"]["json_valid"])
        self.assertIn("HTTP 404", " ".join(wk["assetlinks"]["issues"]))

    def test_blocked_host_is_info(self):
        f = fake_fetcher({u: {"error": "URLError: Tunnel connection failed: 403", "status": None}
                          for u in ("https://example.com/",
                                    "https://example.com/.well-known/apple-app-site-association",
                                    "https://example.com/.well-known/assetlinks.json")})
        rep = web_check.run("https://example.com/", fetcher=f)
        self.assertEqual(rep["status"], "error")
        rep = web_check.run("https://example.com/", html=(FIX / "web_landing.html").read_text(), fetcher=f)
        wk_issues = [i for i in rep["issues"] if i["check"] in ("aasa", "assetlinks")]
        self.assertTrue(wk_issues and all(i["severity"] == "info" for i in wk_issues))


class WebCheckCliTests(unittest.TestCase):
    def test_cli_html_file_json(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = web_check.main(["example.com", "--html-file", str(FIX / "web_landing.html"),
                                   "--no-wellknown", "--json"])
        self.assertEqual(code, 0)
        rep = json.loads(buf.getvalue())
        self.assertEqual(rep["url"], "https://example.com")
        self.assertNotIn("well_known", rep)
        self.assertEqual(rep["page"]["smart_app_banner"]["app_id"], "123456789")

    def test_cli_text(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            web_check.main(["https://example.com", "--html-file", str(FIX / "web_bare.html"), "--no-wellknown"])
        out = buf.getvalue()
        self.assertIn("H1: (none)", out)
        self.assertIn("Issues:", out)


class DocConsistencyTests(unittest.TestCase):
    """Guard the doc fixes from the 1.1.0 change list."""

    def read(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_no_es_mx_us_overflow_advice(self):
        for rel in ("references/localization.md", "skills/aso-keywords/SKILL.md",
                    "agents/aso-keyword-strategist.md", "references/fix-recipes.md"):
            txt = self.read(rel)
            for bad in ("es-MX: US overflow", "e.g. es-MX for US", "--locales 2`", "es-MX for the US"):
                self.assertFalse(bad in txt, f"{rel}: {bad}")

    def test_cpp_figure_consistent(self):
        for rel in ("references/ios-app-store.md", "references/conversion-creatives.md",
                    "references/experiments-liveops.md"):
            txt = self.read(rel)
            self.assertTrue("**2.5 percentage points**" in txt and "**156%**" in txt, rel)
            self.assertNotIn("+2.5 pp", txt, rel)

    def test_referenced_scripts_exist(self):
        names = set()
        for p in list((ROOT / "skills").glob("*/SKILL.md")) + list((ROOT / "agents").glob("*.md")) + \
                list((ROOT / "references").glob("*.md")) + [ROOT / "README.md"]:
            names |= set(re.findall(r"\b([a-z_]+\.py)\b", p.read_text(encoding="utf-8")))
        for n in names:
            self.assertTrue((ROOT / "scripts" / n).exists(), n)

    def test_referenced_references_exist(self):
        for p in list((ROOT / "skills").glob("*/SKILL.md")) + list((ROOT / "agents").glob("*.md")):
            for ref in re.findall(r"`([a-z0-9-]+\.md)`", p.read_text(encoding="utf-8")):
                if ref in ("SKILL.md", "CHANGELOG.md", "README.md"):
                    continue
                ok = (ROOT / "references" / ref).exists() or ref.startswith("aso-") or "review-prompt" in ref \
                    or ref.startswith(("competitor-", "creative-", "growth-", "keyword-"))
                self.assertTrue(ok, f"{p.name} -> {ref}")


if __name__ == "__main__":
    unittest.main()

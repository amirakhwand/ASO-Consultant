"""Tests for scripts/store_fetch.py (group "fetch"). No network: http_get / search calls are patched.

Fixtures fetch_ios_page_*.html are trimmed copies of real apps.apple.com pages saved in Dec 2026
(serialized-server-data JSON kept, reviews / similar-app shelves dropped).
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
FIX = ROOT / "tests" / "fixtures"

import aso_common  # noqa: E402
import store_fetch as sf  # noqa: E402


def page(name):
    return (FIX / f"fetch_ios_page_{name}.html").read_text(encoding="utf-8")


LOOKUP = json.loads((FIX / "fetch_ios_lookup.json").read_text(encoding="utf-8"))


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = sf.main(argv)
    return code, out.getvalue(), err.getvalue()


class IOSPageParseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = sf.parse_ios_page(page("main"), "1438388363")

    def test_core_fields(self):
        d = self.main
        self.assertEqual(d["_parsed_from"], "serialized-server-data")
        self.assertEqual((d["title"], d["subtitle"]), ("Habit Tracker", "Goal Tracker & ADHD Planner"))
        self.assertFalse(d["subtitle_is_category"])
        self.assertEqual(d["language"], "en-US")
        self.assertEqual(d["bundle_id"], "com.davetech.habit")
        self.assertTrue(d["description"].startswith("Habit Tracker: A simple daily planner"))
        self.assertNotIn("description_page", d)

    def test_ratings_and_histogram(self):
        d = self.main
        self.assertEqual(d["rating"], 4.8)
        self.assertEqual(d["rating_count"], 149819)
        self.assertEqual(list(d["rating_histogram"]), ["5", "4", "3", "2", "1"])
        self.assertEqual(d["rating_histogram"]["4"], 11023)  # float noise rounded
        self.assertEqual(sum(d["rating_histogram"].values()), 149819)

    def test_ribbon_info(self):
        d = self.main
        self.assertEqual(d["age_rating"], "4+")
        self.assertEqual(d["chart_rank"], {"position": 111, "category": "Productivity", "genre_id": "6007",
                                           "chart": "top-free"})
        self.assertEqual(d["category"], "Productivity")

    def test_iaps_privacy_compat(self):
        d = self.main
        self.assertEqual(len(d["in_app_purchases"]), 6)
        self.assertIn({"name": "Monthly Premium", "price": "$4.99"}, d["in_app_purchases"])
        self.assertEqual(d["promoted_in_app_purchases"][0]["product_id"], "HabitUpYearly")
        self.assertTrue(d["has_in_app_purchases"])
        self.assertEqual(d["privacy_data_types"],
                         [{"type": "DATA_NOT_LINKED_TO_YOU", "title": "Data Not Linked to You",
                           "categories": ["Diagnostics"]}])
        self.assertIn({"device": "iPhone", "requirement": "Requires iOS 15.0 or later."}, d["compatibility"])
        self.assertFalse(d["accessibility_declared"])
        self.assertEqual(d["accessibility_features"], [])

    def test_versions_links_media(self):
        d = self.main
        self.assertEqual(d["version"], "2.15.16")
        self.assertEqual(d["version_history"][0]["date"], "2026-12-15T02:19:34Z")
        self.assertTrue(d["whats_new"].startswith("- support iOS 27"))
        self.assertEqual(d["developer_links"]["support"], "https://intuitive.studio/habify")
        self.assertEqual(d["developer_links"]["privacy"], "http://intuitive.studio/habify/privacy")
        self.assertIsNone(d["developer_links"]["website"])
        self.assertEqual(set(d["screenshots"]), {"iphone_6_5", "ipadPro_2018", "appleWatch_2022"})
        ph = d["screenshots"]["iphone_6_5"]
        self.assertEqual(ph["count"], 10)
        self.assertEqual((ph["screenshots"][0]["width"], ph["screenshots"][0]["height"]), (1242, 2688))
        self.assertTrue(ph["screenshots"][0]["url_template"].endswith("{w}x{h}{c}.{f}"))
        self.assertRegex(ph["screenshots"][0]["bg_color"], r"^#[0-9a-f]{6}$")
        self.assertFalse(d["has_video"])
        self.assertEqual(d["app_events"], [])

    def test_promo_video_accessibility(self):
        desc = LOOKUP["descriptions"]["1499198946"]
        d = sf.parse_ios_page(page("structured"), "1499198946", desc)
        self.assertTrue(d["promotional_text"].startswith("Make plans together in the new year."))
        self.assertEqual(d["description"], desc.strip())
        self.assertTrue(d["has_video"])
        self.assertEqual(d["screenshots"]["iphone_6_5"]["videos"], 1)
        self.assertTrue(d["accessibility_declared"])
        self.assertIn("VoiceOver", d["accessibility_features"])
        self.assertEqual(d["developer_links"]["website"], "https://structured.app")
        # without the iTunes description the promo can't be separated: unknown, not empty
        self.assertIsNone(sf.parse_ios_page(page("structured"), "1499198946")["promotional_text"])

    def test_app_events(self):
        d = sf.parse_ios_page(page("events"), "626144601")
        ev = d["app_events"][0]
        self.assertEqual(ev["title"], "iPhone Duo Standing Focus")
        self.assertEqual(ev["badge"], "MAJOR UPDATE")
        self.assertEqual(ev["short"], "Fold iPhone Duo to enter immersive Focus Mode")
        self.assertTrue(ev["start"].startswith("2026-11-18"))
        self.assertTrue(d["is_editors_choice"])

    def test_subtitle_equal_to_category_is_nulled(self):
        d = sf.parse_ios_page(page("us_ko"), "1438388363")
        self.assertIsNone(d["subtitle"])
        self.assertTrue(d["subtitle_is_category"])
        self.assertEqual(d["category"], "생산성")

    def test_locale_report_fallback(self):
        ko = sf.parse_ios_page(page("us_ko"), "1438388363")
        es = sf.parse_ios_page(page("us_es"), "1438388363")
        r_ko = sf.locale_report(self.main, ko, "ko-KR", False)
        r_es = sf.locale_report(self.main, es, "es-MX", False)
        self.assertTrue(r_ko["is_fallback"])
        self.assertEqual(r_ko["asc_locale"], "ko")
        self.assertFalse(r_es["is_fallback"])
        self.assertEqual(r_es["subtitle"], "Pequeños hábitos, logra metas")

    def test_legacy_html_still_parses(self):
        html = ('<h1 class="a"><span>Habit Tracker</span></h1><h2 class="subtitle x">Goal &amp; Planner</h2>'
                '<script id=software-application type="application/ld+json">'
                '{"@type":"SoftwareApplication","aggregateRating":{"ratingValue":4.5,"reviewCount":10}}</script>')
        d = sf.parse_ios_page(html, "1")
        self.assertEqual((d["title"], d["subtitle"], d["rating"], d["rating_count"]),
                         ("Habit Tracker", "Goal & Planner", 4.5, 10))
        self.assertEqual(d["_parsed_from"], "html")


class ListingTests(unittest.TestCase):
    def test_split_promotional_text(self):
        self.assertEqual(sf.split_promotional_text("Promo!\n\nBody", "Body"), ("Promo!", "Body"))
        self.assertEqual(sf.split_promotional_text("Body", "Body\n"), ("", "Body"))
        self.assertEqual(sf.split_promotional_text("Other", "Body"), (None, "Other"))
        self.assertEqual(sf.split_promotional_text("Body", None), (None, "Body"))

    def test_build_ios_listing(self):
        lookup = sf.normalize_itunes(LOOKUP["lookup_raw_1438388363"])
        p = sf.parse_ios_page(page("main"), "1438388363", lookup["description"])
        l = sf.build_ios_listing(p, lookup)
        self.assertEqual(l["_source"], "store")
        self.assertEqual(l["_unavailable"], ["keywords"])
        self.assertEqual(l["promotional_text"], "")
        self.assertEqual((l["platform"], l["locale"], l["title"]), ("ios", "en-US", "Habit Tracker"))
        self.assertEqual(l["subtitle"], "Goal Tracker & ADHD Planner")
        self.assertNotIn("keywords", l)
        for k in ("description", "whats_new"):
            self.assertTrue(l[k])

    def test_listing_unknown_promo_and_category_subtitle(self):
        p = sf.parse_ios_page(page("us_ko"), "1438388363")
        l = sf.build_ios_listing(p, None)
        self.assertEqual(l["locale"], "ko")
        self.assertIsNone(l["subtitle"])
        self.assertTrue(l["subtitle_is_category"])
        self.assertIn("promotional_text", l["_unavailable"])
        self.assertNotIn("promotional_text", l)

    def test_play_listing(self):
        l = sf.build_play_listing({"title": "T", "short_description": "S", "description": "D"}, "en-US")
        self.assertEqual((l["_source"], l["platform"], l["short_description"]), ("store", "android", "S"))


class LookupTests(unittest.TestCase):
    def test_normalize_itunes_new_fields(self):
        n = sf.normalize_itunes(LOOKUP["lookup_raw_1438388363"])
        self.assertEqual(n["languages"].count("ZH"), 1)
        self.assertEqual(n["developer_id"], 1828382777)
        for k in ("seller_url", "seller_name", "developer_url"):
            self.assertIn(k, n)
        self.assertIn("zh-Hans", n["_note"])
        self.assertIn("rating_current_version", n["_note"])

    def test_storefronts_and_locales(self):
        self.assertEqual(aso_common.APPLE_STOREFRONTS["us"], "143441")
        self.assertEqual(aso_common.APPLE_STOREFRONTS["vn"], "143471")
        self.assertGreater(len(aso_common.APPLE_STOREFRONTS), 150)
        self.assertEqual(aso_common.IOS_STOREFRONT_LANGS["us"][0], "en-US")
        self.assertEqual(aso_common.web_to_asc_locale("zh-Hans-CN"), "zh-Hans")
        self.assertEqual(aso_common.web_to_asc_locale("ko-KR"), "ko")


class NetworkLogicTests(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(sf, "SLEEP", 0)
        p.start()
        self.addCleanup(p.stop)
        t = mock.patch.object(sf.time, "sleep", lambda *_: None)
        t.start()
        self.addCleanup(t.stop)

    @staticmethod
    def fake_search(results):
        def _s(term, country="us", limit=25):
            if term in results and isinstance(results[term], Exception):
                raise results[term]
            rows = results.get(term, [])
            return [dict(r, rank=i) for i, r in enumerate(rows, 1)][:limit]
        return _s

    def test_rank_rows_uniform(self):
        search = self.fake_search({
            "a": [{"id": 1, "title": "One"}, {"id": 42, "title": "Me"}],
            "b": [{"id": 1, "title": "One"}],
            "c": RuntimeError("GET failed: HTTP Error 403"),
        })
        with mock.patch.object(sf, "ios_search", search):
            rows = sf.rank("ios", "42", ["a", "b", "c"])
        base = {"term", "rank", "not_ranked_in_top", "results_checked", "top5", "status"}
        for r in rows:
            self.assertTrue(base <= set(r), r)
        self.assertEqual((rows[0]["rank"], rows[0]["status"], rows[0]["not_ranked_in_top"]), (2, "ok", None))
        self.assertEqual((rows[1]["rank"], rows[1]["not_ranked_in_top"]), (None, 1))
        self.assertEqual((rows[2]["status"], rows[2]["top5"], rows[2]["results_checked"]), ("error", [], 0))
        self.assertIn("403", rows[2]["error"])

    def test_cli_runtime_error_is_json_exit_2(self):
        def boom(*a, **k):
            raise RuntimeError("GET https://itunes.apple.com/search failed: HTTP Error 403: Forbidden")
        with mock.patch.object(sf, "http_get", boom):
            code, out, _ = run_main(["ios-search", "--term", "habit"])
        self.assertEqual(code, 2)
        d = json.loads(out)
        self.assertEqual(d["status"], "error")
        self.assertIn("403", d["error"])

    def test_cli_out_writes_file_and_prints_summary(self):
        search = self.fake_search({"a": [{"id": 1, "title": "One"}], "b": []})
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sf, "ios_search", search):
            path = str(Path(tmp) / "sub" / "ranks.json")
            code, out, _ = run_main(["rank", "--platform", "ios", "--app", "1", "--terms", "a,b", "--out", path])
            self.assertEqual(code, 0)
            self.assertEqual(len(out.strip().splitlines()), 1)
            summ = json.loads(out)
            self.assertEqual((summ["count"], summ["ranked"], summ["out"]), (2, 1, path))
            self.assertEqual(len(json.loads(Path(path).read_text())), 2)

    def test_reviews_default_pages_10(self):
        seen = {}
        with mock.patch.object(sf, "ios_reviews", lambda i, c, p: seen.setdefault("pages", p) and []):
            run_main(["ios-reviews", "--id", "1"])
        self.assertEqual(seen["pages"], 10)

    def test_competitors_requests_limit_plus_5(self):
        asked = {}

        def s(term, country="us", limit=25):
            asked["limit"] = limit
            return [{"id": i, "rank": i} for i in range(1, limit + 1)]
        with mock.patch.object(sf, "ios_search", s):
            res = sf.competitors("ios", "habit", limit=10)
        self.assertEqual(asked["limit"], 15)
        self.assertEqual(len(res), 10)

    def test_competitors_multi_merge(self):
        search = self.fake_search({
            "habit tracker": [{"id": 7, "title": "Me"}, {"id": 1, "title": "A"}, {"id": 2, "title": "B"}],
            "routine planner": [{"id": 2, "title": "B"}, {"id": 1, "title": "A"}, {"id": 3, "title": "C"}],
            "goal tracker": [{"id": 1, "title": "A"}],
        })
        fake_page = lambda i, c="us", lang=None, ld=None: {"subtitle": f"sub {i}", "subtitle_is_category": False}
        with mock.patch.object(sf, "ios_search", search), mock.patch.object(sf, "ios_page", fake_page):
            code, out, _ = run_main(["competitors", "--platform", "ios", "--terms",
                                     "habit tracker,routine planner,goal tracker", "--min-terms", "2",
                                     "--exclude-id", "7", "--with-subtitle", "--limit", "10"])
        self.assertEqual(code, 0)
        res = json.loads(out)
        self.assertEqual([r["id"] for r in res], [1, 2])
        self.assertEqual(res[0]["_terms"], {"habit tracker": 2, "routine planner": 2, "goal tracker": 1})
        self.assertEqual(res[0]["_term_count"], 3)
        self.assertEqual(res[1]["subtitle"], "sub 2")
        self.assertNotIn("rank", res[0])

    def test_suggest_unknown_country_warns(self):
        body = (FIX / "ios_hints.plist").read_text()
        hdrs = {}
        with mock.patch.object(sf, "http_get", lambda url, headers=None: hdrs.update(headers) or body):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                sf.ios_suggest("habit", "zz")
            self.assertIn("unknown App Store country", err.getvalue())
            self.assertEqual(hdrs["X-Apple-Store-Front"], "143441,29")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                sf.ios_suggest("habit", "vn")
            self.assertEqual(err.getvalue(), "")
            self.assertEqual(hdrs["X-Apple-Store-Front"], "143471,29")

    def test_ios_page_lang_param(self):
        self.assertEqual(sf.ios_page_url("1", "us", "es-MX"), "https://apps.apple.com/us/app/id1?l=es-MX")
        self.assertEqual(sf.ios_page_url("1", "us"), "https://apps.apple.com/us/app/id1")

    def test_ios_locales_loop(self):
        pages = {None: page("main"), "ko-KR": page("us_ko"), "es-MX": page("us_es")}

        def fake_get(url, **k):
            lang = url.split("?l=")[1] if "?l=" in url else None
            if lang not in pages:
                raise RuntimeError("HTTP Error 404")
            return pages[lang]
        with mock.patch.object(sf, "http_get", fake_get), \
                mock.patch.dict(aso_common.IOS_STOREFRONT_LANGS, {"us": ["en-US", "ko-KR", "es-MX", "vi"]}), \
                mock.patch.object(sf, "IOS_STOREFRONT_LANGS", {"us": ["en-US", "ko-KR", "es-MX", "vi"]}):
            res = sf.ios_locales("1438388363", "us")
        by = {r["locale"]: r for r in res["locales"]}
        self.assertTrue(by["en-US"]["is_default"])
        self.assertTrue(by["ko-KR"]["is_fallback"])
        self.assertFalse(by["es-MX"]["is_fallback"])
        self.assertEqual(by["vi"]["status"], "error")
        self.assertEqual(res["localized"], ["en-US", "es-MX"])

    def test_ios_top_parse(self):
        feed = {"feed": {"entry": [{"id": {"attributes": {"im:id": "9", "im:bundleId": "b.x"}},
                                    "im:name": {"label": "X"}, "im:artist": {"label": "Dev"},
                                    "category": {"attributes": {"label": "Productivity", "im:id": "6007"}}}]}}
        urls = []
        with mock.patch.object(sf, "http_get", lambda u, **k: urls.append(u) or json.dumps(feed)):
            res = sf.ios_top("us", "top-free", "6007", 10)
        self.assertEqual(res[0], {"rank": 1, "id": "9", "bundle_id": "b.x", "title": "X", "developer_name": "Dev",
                                  "category": "Productivity", "genre_id": "6007"})
        self.assertIn("/topfreeapplications/limit=10/genre=6007/json", urls[0])


if __name__ == "__main__":
    unittest.main()

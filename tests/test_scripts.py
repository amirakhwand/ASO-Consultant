"""Offline tests for claude-aso scripts (stdlib unittest; no network).

Run:  python3 -m unittest discover -s tests -v
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIX = ROOT / "tests" / "fixtures"
EX = ROOT / "examples"
sys.path.insert(0, str(SCRIPTS))

import aso_common  # noqa: E402
import keywords  # noqa: E402
import metadata_lint  # noqa: E402
import repo_scan  # noqa: E402
import reviews_analyze  # noqa: E402
import store_fetch  # noqa: E402
import assets_check  # noqa: E402


def lint(listing, **kw):
    args = SimpleNamespace(keywords=kw.get("keywords"), competitors=kw.get("competitors"), brand=kw.get("brand"))
    l = aso_common.normalize_listing(listing)
    fn = metadata_lint.lint_ios if l["platform"] == "ios" else metadata_lint.lint_android
    return {f["id"]: f for f in fn(l, args)}


class CommonTests(unittest.TestCase):
    def test_byte_len_multibyte(self):
        self.assertEqual(aso_common.byte_len("習慣"), 6)
        self.assertEqual(aso_common.char_len("習慣"), 2)

    def test_singular(self):
        self.assertEqual(aso_common.singular("habits"), "habit")
        self.assertEqual(aso_common.singular("fitness"), "fitness")
        self.assertEqual(aso_common.singular("diaries"), "diary")
        self.assertEqual(aso_common.singular("news"), "news")

    def test_load_fastlane_both_platforms(self):
        ls = aso_common.load_listing(str(EX / "fastlane" / "metadata"))
        plats = sorted(l["platform"] for l in ls)
        self.assertEqual(plats, ["android", "ios"])
        android = next(l for l in ls if l["platform"] == "android")
        self.assertEqual(android["whats_new"], "Minor fixes")  # latest changelog picked


class GPPTests(unittest.TestCase):
    def test_load_and_apply_gpp(self):
        ls = aso_common.load_listing(str(FIX / "gpp_play"))
        self.assertEqual(len(ls), 1)
        self.assertEqual(ls[0]["title"], "Loop Habit Tracker")
        self.assertEqual(ls[0]["whats_new"], "Bug fixes")
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(FIX / "gpp_play", tmp / "play")
            prop = tmp / "p.json"
            prop.write_text(json.dumps({"platform": "android", "locale": "en-US",
                                        "title": "Loop Habit Tracker: Routines",
                                        "whats_new": "New: home-screen widgets show your streak."}))
            r = subprocess.run([sys.executable, "scripts/metadata_apply.py", "--proposal", str(prop),
                                "--target", str(tmp / "play")], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual((tmp / "play/listings/en-US/title.txt").read_text().strip(), "Loop Habit Tracker: Routines")
            self.assertIn("widgets", (tmp / "play/release-notes/en-US/default.txt").read_text())
        finally:
            shutil.rmtree(tmp)


class LintIOSTests(unittest.TestCase):
    def test_bad_listing_flags(self):
        ids = lint(json.loads((EX / "listing.ios.json").read_text()),
                   keywords="habit tracker,daily planner", competitors="Todoist")
        for expected in ("policy.competitor_terms", "keywords.overlap_title_subtitle", "keywords.duplicates",
                         "keywords.spaces", "keywords.wasted_words", "policy.subtitle.pricing_or_claims",
                         "policy.description.other_platforms", "promotional_text.missing",
                         "title.primary_keyword_missing", "whats_new.generic"):
            self.assertIn(expected, ids, expected)
        self.assertEqual(ids["policy.competitor_terms"]["severity"], "critical")

    def test_good_listing_has_no_critical(self):
        ids = lint(json.loads((EX / "listing.ios.good.json").read_text()), keywords="habit tracker,daily planner")
        self.assertFalse([i for i, f in ids.items() if f["severity"] == "critical"], ids.keys())

    def test_keyword_bytes_limit(self):
        ids = lint({"platform": "ios", "title": "A", "keywords": "ä" * 60})  # 120 bytes, 60 chars
        self.assertIn("keywords.too_long", ids)

    def test_short_keyword(self):
        ids = lint({"platform": "ios", "title": "Habitly: Habit Tracker", "keywords": "ar,focus"})
        self.assertIn("keywords.too_short", ids)


class LintAndroidTests(unittest.TestCase):
    def test_bad_listing_flags(self):
        ids = lint(json.loads((EX / "listing.android.json").read_text()), brand="Habitly")
        for expected in ("policy.title.emoji_special", "policy.title.performance_terms",
                         "policy.description.keyword_list", "policy.description.keyword_stuffing",
                         "policy.description.testimonials", "short_description.special_chars"):
            self.assertIn(expected, ids, expected)
        self.assertNotIn("policy.title.all_caps", ids)  # brand whitelisted

    def test_all_caps_without_brand(self):
        ids = lint({"platform": "android", "title": "HABITLY Tracker", "short_description": "x" * 70,
                    "description": "y " * 1200})
        self.assertIn("policy.title.all_caps", ids)

    def test_ad_free_is_not_pricing(self):
        ids = lint({"platform": "android", "title": "Loop Habit Tracker",
                    "short_description": "Create good habits and track their progress over time (ad-free)"})
        self.assertNotIn("policy.short_description.performance_terms", ids)
        ids = lint({"platform": "android", "title": "Loop: Ad-Free Habit Tracker"})
        self.assertIn("policy.title.promo_cta_terms", ids)

    def test_promo_terms_high_not_critical(self):
        ids = lint({"platform": "android", "title": "Habitly: New Habit Tracker"})
        self.assertEqual(ids["policy.title.promo_cta_terms"]["severity"], "high")


class KeywordTests(unittest.TestCase):
    def test_pack_respects_limit_and_dedupes(self):
        cands = [("habit tracker", 10), ("habits", 9), ("daily planner", 8), ("routine", 7), ("app", 6),
                 ("mood journal", 5), ("water reminder", 4), ("meditation timer", 3), ("discipline", 2)]
        res = keywords.pack("Habitly: Habit Tracker", "Daily Routine", cands, limit=40, locales=2)
        f1 = res["fields"][0]["keywords"]
        self.assertLessEqual(aso_common.byte_len(f1), 40)
        words = f1.split(",")
        for banned in ("habit", "habits", "tracker", "daily", "routine", "app"):
            self.assertNotIn(banned, words)
        self.assertIn("planner", words)
        self.assertEqual(len(words), len(set(words)))
        self.assertTrue(res["fields"][1]["keywords"])  # overflow used

    def test_coverage(self):
        listing = {"platform": "ios", "title": "Habitly: Habit Tracker", "subtitle": "Daily Planner",
                   "keywords": "mood,water,reminder"}
        rows = {r["target"]: r for r in keywords.coverage(listing, ["habit tracker", "water reminder", "sleep log"])}
        self.assertTrue(rows["habit tracker"]["rankable"])
        self.assertTrue(rows["habit tracker"]["in_title"])
        self.assertTrue(rows["water reminder"]["rankable"])
        self.assertEqual(rows["sleep log"]["missing_words"], ["sleep", "log"])

    def test_density_whole_words(self):
        d = keywords.density("Habitly helps habits. Habit tracker for every habit.", ["habit"])
        self.assertEqual(d["targets"][0]["count"], 3)  # habits, Habit, habit — not Habitly

    def test_extract_gap(self):
        comps = [{"title": f"App{i}: Habit Planner", "description": "daily habit planner"} for i in range(5)]
        res = keywords.extract(comps, {"title": "Habitly: Tracker"}, top=10)
        self.assertTrue(any(g["term"] == "planner" for g in res["gaps"]))


class StoreParseTests(unittest.TestCase):
    def test_play_details(self):
        d = store_fetch.parse_play_details((FIX / "play_details.html").read_text(), "com.habitly.app")
        self.assertEqual(d["title"], "Habitly: Habit Tracker")
        self.assertEqual(d["rating"], 4.6)
        self.assertEqual(d["rating_count"], 12840)
        self.assertEqual(d["developer_name"], "Habitly Labs")
        self.assertIn("Track any habit", d["description"])
        self.assertEqual(d["short_description"], "Build lasting habits with a daily routine planner and streaks.")
        self.assertEqual(d["screenshots"], ["https://play-lh.googleusercontent.com/s1",
                                            "https://play-lh.googleusercontent.com/s2"])

    def test_play_search(self):
        ids = store_fetch.parse_play_search((FIX / "play_search.html").read_text())
        self.assertEqual(ids, ["com.top.one", "com.habitly.app", "com.third.app"])

    def test_ios_page(self):
        page = ('<h1 class="a"><div><span class="multiline-clamp__text">Habit Tracker</span></div></h1>'
                '<h2 class="subtitle svelte-x">Goal Tracker &amp; ADHD Planner</h2>'
                '<h1 data-testid="content-modal-title">This app is a no brainer.</h1>')
        d = store_fetch.parse_ios_page(page, "1")
        self.assertEqual((d["title"], d["subtitle"]), ("Habit Tracker", "Goal Tracker & ADHD Planner"))

    def test_ios_hints(self):
        hints = store_fetch.parse_ios_hints((FIX / "ios_hints.plist").read_text())
        self.assertEqual(hints[0], {"term": "habit tracker", "priority": 9200, "position": 1})

    def test_normalize_itunes(self):
        n = store_fetch.normalize_itunes({"trackId": 1, "trackName": "X", "fileSizeBytes": "1000",
                                          "averageUserRating": 4.5, "userRatingCount": 10})
        self.assertEqual(n["size_bytes"], 1000)
        self.assertEqual(n["title"], "X")


class ReviewTests(unittest.TestCase):
    def test_analyze(self):
        res = reviews_analyze.analyze(reviews_analyze.load(str(FIX / "reviews.json")))
        self.assertEqual(res["reviews"], 7)
        themes = {t["theme"]: t for t in res["themes"]}
        self.assertGreaterEqual(themes["crash_bug"]["negative"], 1)
        self.assertGreaterEqual(themes["ads"]["negative"], 1)
        self.assertTrue(res["reply_first"])
        self.assertEqual(res["versions"][-1]["version"], "3.2")


class RepoScanTests(unittest.TestCase):
    def test_sample_app(self):
        res = repo_scan.scan(FIX / "sample_app")
        ids = {f["id"]: f for f in res["findings"]}
        self.assertIn("ios-native", res["project_types"])
        self.assertIn("android-native", res["project_types"])
        self.assertEqual(ids["reviews.sentiment_gating"]["severity"], "critical")
        self.assertIn("reviews.deprecated_api", ids)
        self.assertIn("android.target_sdk", ids)
        self.assertIn("android.size.minify", ids)
        self.assertIn("web.smart_app_banner", ids)
        self.assertIn("display_name.truncated", ids)
        self.assertIn("reviews.no_android_prompt", ids)


class AssetTests(unittest.TestCase):
    def test_android_images(self):
        res = assets_check.check_android(EX / "fastlane/metadata/android/en-US/images")
        msgs = " ".join(f["message"] for f in res["findings"])
        self.assertIn("featureGraphic", msgs)
        self.assertIn("under 1080px", msgs)

    def test_ios_classify(self):
        self.assertEqual(assets_check.classify_ios(1320, 2868), "iphone_6.9")
        self.assertEqual(assets_check.classify_ios(2868, 1320), "iphone_6.9")
        self.assertIsNone(assets_check.classify_ios(1000, 1000))


class CLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=ROOT)

    def test_metadata_apply_and_report(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(EX / "fastlane", tmp / "fastlane")
            r = self.run_cli("scripts/metadata_apply.py", "--proposal", "examples/listing.ios.good.json",
                             "--target", str(tmp / "fastlane/metadata"))
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertEqual((tmp / "fastlane/metadata/en-US/subtitle.txt").read_text().strip(),
                             "Daily Routine Planner, Streaks")
            # a bad proposal is blocked by lint
            r = self.run_cli("scripts/metadata_apply.py", "--proposal", "examples/listing.android.json",
                             "--target", str(tmp / "fastlane/metadata"))
            self.assertEqual(r.returncode, 1)
            self.assertIn("blocked_by_lint", r.stdout)
            # report
            audit = tmp / "x-aso"
            (audit / "findings").mkdir(parents=True)
            (audit / "findings/a.json").write_text(json.dumps({"category": "keywords", "findings": [
                {"title": "Keyword field underused", "severity": "high", "recommendation": "Fill it",
                 "effort": "low", "platform": "ios"}]}))
            (audit / "findings/b.json").write_text(json.dumps({"category": "ratings", "score": 80, "findings": []}))
            r = self.run_cli("scripts/report.py", "--audit-dir", str(audit), "--app", "Habitly")
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            self.assertEqual(out["categories"], {"keywords": 88, "ratings": 80})
            self.assertTrue((audit / "ASO-REPORT.md").exists())
            self.assertIn("Keyword field underused", (audit / "ACTION-PLAN.md").read_text())
            self.assertTrue((audit / "aso-report.html").read_text().startswith("<!DOCTYPE html>"))
        finally:
            shutil.rmtree(tmp)

    def test_lint_cli_exit_code(self):
        r = self.run_cli("scripts/metadata_lint.py", "examples/listing.android.json", "--json")
        self.assertEqual(r.returncode, 1)
        r = self.run_cli("scripts/metadata_lint.py", "examples/listing.ios.good.json")
        self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()

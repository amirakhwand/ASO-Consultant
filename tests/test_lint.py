"""Tests for metadata_lint.py / metadata_apply.py (lint group). No network."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import aso_common  # noqa: E402
import metadata_apply  # noqa: E402
import metadata_lint  # noqa: E402


def args(**kw):
    base = dict(keywords=None, competitors=None, brand=None, role=None, locale=None, extra_keywords=None,
                extra_listings=[], has_subscriptions=False)
    base.update(kw)
    return SimpleNamespace(**base)


def lint(listing, **kw):
    l = aso_common.normalize_listing(listing)
    kind = kw.pop("kind", None)
    if kind:
        return {f["id"]: f for f in metadata_lint.lint_kind(l, args(**kw), kind)}
    fn = metadata_lint.lint_ios if l["platform"] == "ios" else metadata_lint.lint_android
    return {f["id"]: f for f in fn(l, args(**kw))}


def store_listing():
    return json.loads((FIX / "lint_store_listing_ios.json").read_text(encoding="utf-8"))


class StoreSourceTests(unittest.TestCase):
    def test_store_listing_keywords_info_not_critical(self):
        ids = lint(store_listing())
        self.assertNotIn("keywords.missing", ids)
        self.assertEqual(ids["keywords.not_visible"]["severity"], "info")
        self.assertNotIn("promotional_text.missing", ids)

    def test_absent_keywords_key_is_info(self):
        ids = lint({"platform": "ios", "title": "Habitly: Habit Tracker", "subtitle": "x"})
        self.assertIn("keywords.not_visible", ids)
        self.assertNotIn("keywords.missing", ids)

    def test_empty_keywords_still_critical(self):
        ids = lint({"platform": "ios", "title": "Habitly", "keywords": ""})
        self.assertEqual(ids["keywords.missing"]["severity"], "critical")

    def test_promo_missing_only_when_key_present(self):
        self.assertIn("promotional_text.missing", lint({"platform": "ios", "title": "A", "promotional_text": ""}))
        self.assertNotIn("promotional_text.missing", lint({"platform": "ios", "title": "A"}))

    def test_coverage_downgraded_when_keywords_hidden(self):
        ids = lint(store_listing(), keywords="daily planner,sleep log")
        self.assertEqual(ids["keywords.targets_not_covered"]["severity"], "medium")


class MatchingTests(unittest.TestCase):
    def test_diacritics_folded(self):
        ids = lint({"platform": "ios", "locale": "es-MX", "title": "Habit Tracker: Hábitos Diarios",
                    "subtitle": "Rastreador de metas", "keywords": "agenda"}, keywords="habitos diarios")
        self.assertNotIn("keywords.targets_not_covered", ids)
        self.assertNotIn("title.primary_keyword_missing", ids)

    def test_plural_stemming_english_only(self):
        en = lint({"platform": "ios", "locale": "en-US", "title": "Habit Trackers", "keywords": "x"},
                  keywords="habit tracker")
        self.assertNotIn("title.primary_keyword_missing", en)
        es = lint({"platform": "ios", "locale": "es-MX", "title": "Metas", "keywords": "x"}, keywords="meta")
        self.assertIn("title.primary_keyword_missing", es)

    def test_hangul_not_decomposed(self):
        self.assertEqual(metadata_lint._fold("습관 Hábito"), "습관 habito")

    def test_extra_keywords_union(self):
        l = {"platform": "ios", "locale": "en-US", "title": "Habit Tracker", "subtitle": "Daily Routine",
             "keywords": "planner,goals"}
        self.assertIn("keywords.targets_not_covered", lint(dict(l), keywords="habit tracker,focus timer"))
        ids = lint(dict(l), keywords="habit tracker,focus timer", extra_keywords="focus,timer,mood")
        self.assertNotIn("keywords.targets_not_covered", ids)

    def test_extra_listing_union_and_overlap(self):
        primary = {"platform": "ios", "title": "Habit Tracker", "subtitle": "Mood Planner", "keywords": "focus"}
        ids = lint({"platform": "ios", "locale": "vi", "title": "Habit Tracker: Thói Quen", "keywords":
                    "timer,mood,journal"}, keywords="focus timer", role="overflow", extra_listings=[primary])
        self.assertNotIn("keywords.targets_not_covered", ids)
        self.assertEqual(ids["keywords.overlap_other_locale"]["evidence"], ["mood"])


class OverflowRoleTests(unittest.TestCase):
    def test_overflow_skips_full_listing_checks(self):
        ids = lint({"platform": "ios", "locale": "vi", "title": "Habit Tracker: Thói Quen",
                    "subtitle": "Theo dõi mục tiêu mỗi ngày",
                    "keywords": "schedule,planner,focus,timer,journal,diary,water,sleep,habit"},
                   keywords="focus timer,habit journal", role="overflow")
        for skipped in ("description.missing", "promotional_text.missing", "title.primary_keyword_missing",
                        "title.underused", "keywords.targets_not_covered"):
            self.assertNotIn(skipped, ids)
        self.assertIn("keywords.overlap_title_subtitle", ids)  # 'habit' already in the vi name
        self.assertIn("keywords.underused", ids)

    def test_overflow_phrase_completeness(self):
        ids = lint({"platform": "ios", "locale": "vi", "title": "Thói Quen", "keywords": "focus"},
                   keywords="focus timer", role="overflow")
        self.assertEqual(ids["keywords.targets_not_covered"]["evidence"], ["focus timer"])

    def test_overflow_bytes_limit(self):
        ids = lint({"platform": "ios", "keywords": "ä" * 60}, role="overflow")
        self.assertIn("keywords.too_long", ids)


class KeywordShortTests(unittest.TestCase):
    def test_cjk_and_hangul_not_too_short(self):
        ids = lint({"platform": "ios", "locale": "ko", "title": "습관", "keywords": "위젯,하루,계획,習慣,ar"})
        self.assertEqual(ids["keywords.too_short"]["evidence"], ["ar"])
        self.assertNotIn("longer than two", ids["keywords.too_short"]["fix"])

    def test_multibyte_latin_four_bytes_ok(self):
        ids = lint({"platform": "ios", "title": "A", "keywords": "ñé,focus"})  # 4 bytes
        self.assertNotIn("keywords.too_short", ids)


class PromoTextTests(unittest.TestCase):
    def test_probe_promo(self):
        ids = lint({"platform": "ios", "title": "Habitly",
                    "promotional_text": "The BEST #1 habit challenge, only $4.99 this week"})
        self.assertEqual(ids["policy.promotional_text.pricing_or_claims"]["severity"], "medium")
        self.assertIn("promotional_text.all_caps", ids)

    def test_euro_price(self):
        ids = lint({"platform": "ios", "title": "Habitly", "promotional_text": "Jetzt nur 4,99 € im Jahr"})
        self.assertIn("policy.promotional_text.pricing_or_claims", ids)

    def test_clean_promo(self):
        ids = lint({"platform": "ios", "title": "Habitly",
                    "promotional_text": "New: Morning Routines with guided templates."})
        self.assertNotIn("policy.promotional_text.pricing_or_claims", ids)
        self.assertNotIn("promotional_text.all_caps", ids)


class KindTests(unittest.TestCase):
    def test_event_limits(self):
        ids = lint({"platform": "ios", "event_name": "30-Day Habit Challenge: Join Now!",
                    "event_short_description": "s" * 51, "event_long_description": "l" * 121}, kind="event")
        for i in ("event_name.too_long", "event_short_description.too_long", "event_long_description.too_long"):
            self.assertEqual(ids[i]["severity"], "critical")
        self.assertNotIn("description.missing", ids)
        self.assertNotIn("keywords.not_visible", ids)

    def test_event_aliases(self):
        ids = lint({"platform": "ios", "name": "Spring Streak Week", "short_description": "Build a streak"},
                   kind="event")
        self.assertEqual(ids, {})

    def test_cpp_promo_limit(self):
        ids = lint({"platform": "ios", "promotional_text": "x" * 171, "keywords": "focus,timer"}, kind="cpp")
        self.assertIn("promotional_text.too_long", ids)
        self.assertNotIn("title.missing", ids)

    def test_play_promo_content(self):
        ids = lint({"platform": "android", "promo_content_title": "y" * 81}, kind="promo-content")
        self.assertIn("promo_content_title.too_long", ids)

    def test_iap_display_name(self):
        ids = lint(store_listing())
        self.assertEqual(ids["iap_display_name.too_long"]["evidence"],
                         ["Lifetime Premium Access For Everyone Forever"])
        ids = lint({"platform": "ios", "title": "A",
                    "in_app_purchases": [{"name": "Pro", "description": "d" * 46}]})
        self.assertIn("iap_description.too_long", ids)


class HeuristicTests(unittest.TestCase):
    def test_user_count_and_medical(self):
        ids = lint(store_listing())
        self.assertEqual(ids["description.unverified_user_count"]["severity"], "medium")
        self.assertEqual(ids["description.medical_claims"]["severity"], "low")

    def test_no_medical_without_health_term(self):
        ids = lint({"platform": "ios", "title": "A", "description": "Measure your progress every day."})
        self.assertNotIn("description.medical_claims", ids)

    def test_subscription_disclosure(self):
        ids = lint(store_listing(), has_subscriptions=True)
        self.assertEqual(ids["description.subscription_disclosure"]["severity"], "medium")
        ok = store_listing()
        ok["description"] += "\nPayment renews automatically unless cancelled 24 hours before the period ends."
        self.assertNotIn("description.subscription_disclosure", lint(ok, has_subscriptions=True))
        self.assertNotIn("description.subscription_disclosure", lint(store_listing()))

    def test_android_user_count(self):
        ids = lint({"platform": "android", "title": "Loop Habit Tracker", "short_description": "s" * 70,
                    "description": "Trusted by 5M+ users worldwide.\n" + "Track habits. " * 200})
        self.assertIn("description.unverified_user_count", ids)


class CLITests(unittest.TestCase):
    def run_cli(self, *a):
        return subprocess.run([sys.executable, *a], capture_output=True, text=True, cwd=ROOT)

    def test_lint_cli_new_flags(self):
        r = self.run_cli("scripts/metadata_lint.py", str(FIX / "lint_store_listing_ios.json"), "--json",
                         "--keywords", "habit tracker,daily planner", "--has-subscriptions")
        self.assertEqual(r.returncode, 1, r.stderr)  # IAP name over 30 chars is critical
        ids = {x["id"] for x in json.loads(r.stdout)[0]["findings"]}
        self.assertIn("description.subscription_disclosure", ids)
        self.assertNotIn("keywords.missing", ids)
        r = self.run_cli("scripts/metadata_lint.py", str(FIX / "lint_overflow_proposal.json"), "--role", "overflow",
                         "--extra-keywords", "habit tracker", "--keywords", "focus timer", "--json")
        out = json.loads(r.stdout)[0]
        self.assertEqual(out["role"], "overflow")
        self.assertNotIn("description.missing", {x["id"] for x in out["findings"]})

    def test_apply_rejects_invalid_locale_and_ignores_private_keys(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            r = self.run_cli("scripts/metadata_apply.py", "--proposal", str(FIX / "lint_overflow_proposal.json"),
                             "--target", str(tmp / "metadata"))
            self.assertEqual(r.returncode, 1)
            self.assertIn("invalid_locales", r.stdout)
            self.assertFalse((tmp / "metadata").exists())
            prop = tmp / "p.json"
            prop.write_text(json.dumps({"platform": "ios", "locale": "vi", "_role": "overflow",
                                        "keywords": "focus,timer", "_verifier_status": "OK",
                                        "_options": ["a", "b"]}), encoding="utf-8")
            r = self.run_cli("scripts/metadata_apply.py", "--proposal", str(prop), "--target", str(tmp / "metadata"))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(sorted(p.name for p in (tmp / "metadata/vi").iterdir()), ["keywords.txt"])
            self.assertIn("_verifier_status", json.loads(r.stdout[r.stdout.rindex("{"):])["ignored_keys"])
            # override flag
            bad = tmp / "bad.json"
            bad.write_text(json.dumps({"platform": "ios", "locale": "xx-YY", "keywords": "focus"}))
            r = self.run_cli("scripts/metadata_apply.py", "--proposal", str(bad), "--target", str(tmp / "m2"),
                             "--allow-any-locale")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((tmp / "m2/xx-YY/keywords.txt").exists())
        finally:
            shutil.rmtree(tmp)

    def test_strip_private(self):
        self.assertEqual(metadata_apply.strip_private({"title": "A", "_x": 1}), {"title": "A"})


if __name__ == "__main__":
    unittest.main()

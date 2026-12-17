"""Tests for the analysis group: reviews_analyze.py, assets_check.py, report.py (no network)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import assets_check  # noqa: E402
import report  # noqa: E402
import reviews_analyze as ra  # noqa: E402


class ReviewsAnalyzeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviews = ra.load(str(FIX / "analysis_reviews.json"))
        cls.res = ra.analyze(cls.reviews)

    def test_versions_sorted_by_date_not_number(self):
        order = [v["version"] for v in self.res["versions"]]
        self.assertEqual(order, ["9.9", "2.1", "2.2", "2.3"])
        self.assertEqual(self.res["recent_versions"][0]["version"], "2.3")
        self.assertEqual(self.res["versions"][-1]["last_date"], "2026-11-22")

    def test_regression_flag(self):
        regs = [v["version"] for v in self.res["regressions"]]
        self.assertEqual(regs, ["2.2"])
        v23 = next(v for v in self.res["versions"] if v["version"] == "2.3")
        self.assertFalse(v23["regression"])  # n < 5

    def test_monthly(self):
        months = {m["month"]: m for m in self.res["monthly"]}
        self.assertEqual(months["2026-10"]["n"], 6)
        self.assertEqual(months["2026-10"]["low_count"], 5)
        self.assertEqual(months["2026-08"]["avg"], 5.0)

    def test_theme_word_boundaries(self):
        self.assertNotIn("ux_confusing", ra.match_themes("The build is genuinely required"))
        self.assertNotIn("support", ra.match_themes("Please contact us to join the beta"))
        self.assertIn("support", ra.match_themes("I contacted them twice, nothing"))
        self.assertNotIn("crash_bug", ra.match_themes("terror"))
        self.assertIn("crash_bug", ra.match_themes("Sync error every day"))
        self.assertIn("pricing_subscription", ra.match_themes("I won’t pay for this"))
        self.assertNotIn("pricing_subscription", ra.match_themes("The payload display is odd"))
        self.assertIn("ux_confusing", ra.match_themes("The new UI is terrible."))
        self.assertNotIn("ux_confusing", ra.match_themes("Nice design. Love it."))

    def test_praise_and_negated_recommend(self):
        self.assertNotIn("praise", ra.match_themes("I would not recommend this"))
        self.assertIn("not_recommended", ra.match_themes("Wouldn’t recommend it"))
        self.assertIn("praise", ra.match_themes("Highly recommend"))
        text = ra.render_text(self.res)
        self.assertNotIn("praise                 negative", text)
        self.assertIn("positive mentions", text)

    def test_prompt_spam_and_policy_signals(self):
        self.assertIn("review_prompt_spam", ra.match_themes("keeps asking me to rate it every time I open the app"))
        self.assertNotIn("review_prompt_spam", ra.match_themes("Crashes every time I open it"))
        sig = self.res["policy_signals"]
        self.assertEqual(sig["review_prompt_spam"]["count"], 1)
        self.assertEqual(sig["account_deletion"]["count"], 1)
        self.assertEqual(sig["refund_charge"]["count"], 1)
        self.assertTrue(sig["refund_charge"]["why"])

    def test_max_rating(self):
        res = ra.analyze(self.reviews, max_rating=2)
        self.assertEqual(res["reviews"], 5)
        self.assertEqual(set(res["distribution"]["5"] for _ in [0]), {0})

    def test_reply_first_sorted_and_note(self):
        rf = self.res["reply_first"]
        self.assertEqual([r["rating"] for r in rf], sorted(r["rating"] for r in rf))
        ones = [r["date"] for r in rf if r["rating"] == 1]
        self.assertEqual(ones, sorted(ones, reverse=True))
        self.assertIn("title", rf[0])
        self.assertFalse(self.res["reply_status_available"])
        self.assertTrue(any("reply status" in n for n in self.res["notes"]))

    def test_cli_max_rating(self):
        r = subprocess.run([sys.executable, "scripts/reviews_analyze.py", str(FIX / "analysis_reviews.json"),
                            "--max-rating", "3", "--json"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["max_rating"], 3)


class AssetsManifestTests(unittest.TestCase):
    def test_ios_page_manifest(self):
        items = assets_check.load_manifest(FIX / "analysis_ios_page_media.json")
        res = assets_check.check_ios_entries(assets_check.manifest_entries(items), source="manifest")
        self.assertEqual(res["groups"], {"iphone_6.5": 6, "ipad_13": 2, "watch": 4})
        msgs = [f for f in res["findings"]]
        sev = {f["severity"] for f in msgs}
        self.assertNotIn("critical", sev)
        # watch gets no search-results / 5-8 message
        self.assertFalse(any(f.get("group") == "watch" for f in msgs))
        # iPad has its own wording
        ipad = [f for f in msgs if f.get("group") == "ipad_13"]
        self.assertTrue(ipad and "iPad" in ipad[0]["message"] and "first 3" not in ipad[0]["message"])
        # 6.5" is an accepted fallback
        self.assertTrue(any("fallback" in f["message"] and f["severity"] == "low" for f in msgs))

    def test_list_manifest_iphone_minimum(self):
        items = [{"device": "iphone_6_9", "width": 1320, "height": 2868}] * 3
        res = assets_check.check_ios_entries(assets_check.manifest_entries(items), source="manifest")
        self.assertTrue(any("first 3 show in iPhone search" in f["message"] for f in res["findings"]))
        self.assertFalse(any("fallback" in f["message"] for f in res["findings"]))

    def test_old_iphone_only_is_critical(self):
        items = [{"device": "iphone_5_5", "width": 1242, "height": 2208}] * 5
        res = assets_check.check_ios_entries(assets_check.manifest_entries(items), source="manifest")
        self.assertTrue(any(f["severity"] == "critical" for f in res["findings"]))

    def test_cli_manifest(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            m = tmp / "m.json"
            m.write_text(json.dumps([{"device": "phone", "width": 1080, "height": 1920}] * 4
                                    + [{"device": "featureGraphic", "width": 1024, "height": 500}]))
            r = subprocess.run([sys.executable, "scripts/assets_check.py", "--platform", "android",
                                "--manifest", str(m)], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            out = json.loads(r.stdout)
            self.assertEqual(out["counts"]["phoneScreenshots"], 4)
            self.assertFalse(any("featureGraphic" in f["message"] for f in out["findings"]))
            r = subprocess.run([sys.executable, "scripts/assets_check.py", "--platform", "ios",
                                "--manifest", str(FIX / "analysis_ios_page_media.json")],
                               capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        finally:
            shutil.rmtree(tmp)

    def test_docstring_refs_exist(self):
        doc = assets_check.__doc__
        self.assertNotIn("references/creatives.md", doc)
        for ref in ("references/conversion-creatives.md", "references/ios-app-store.md",
                    "references/google-play.md"):
            self.assertIn(ref, doc)
            self.assertTrue((ROOT / ref).exists())


def _block(category, score, findings, agent=None):
    b = {"category": category, "platform": "ios", "score": score, "findings": findings}
    if agent:
        b["agent"] = agent
    return b


def _f(title, sev="medium", **kw):
    f = {"title": title, "severity": sev, "evidence": "e", "recommendation": "r", "impact": "both",
         "effort": "low", "owner": "store-console", "status": "proposed"}
    f.update(kw)
    return f


class ReportMergeTests(unittest.TestCase):
    def blocks(self):
        meta = _block("metadata", 64, [_f("Description privacy note contradicts Cloud Sync", "high"),
                                       _f("Unverifiable '15M+ happy users' claim in the description fold")])
        meta["_file"] = "aso-ios-metadata.json"
        ver = _block("metadata", 83, [_f("Live description's privacy note contradicts Cloud Sync", "high"),
                                      _f("Unverifiable '15M+ happy users' claim in the live description fold"),
                                      _f("Live subtitle has an emoji", "high")])
        ver["_file"] = "aso-verifier.json"
        kw = _block("keywords", 78, [_f("ADHD missing from keyword field", key="kw.adhd")])
        kw["_file"] = "aso-keyword-strategist.json"
        ci = _block("keywords", 80, [_f("Competitors own 'adhd planner'", key="kw.adhd")])
        ci["_file"] = "aso-competitor-intel.json"
        cr = _block("creatives", None, [_f("Icon low contrast", "high"),
                                        _f("Screenshot text unreadable", "critical", assessable=False)])
        cr["_file"] = "aso-creative-director.json"
        return [ci, ver, meta, kw, cr]  # deliberately out of order

    def test_merge_rules(self):
        m = report.merge(self.blocks())
        cats = {c["key"]: c for c in m["categories"]}
        self.assertEqual(cats["metadata"]["score"], 64)           # verifier score ignored
        self.assertEqual(cats["keywords"]["score"], 78)           # owner score, not avg with 80
        self.assertEqual(cats["keywords"]["score_source"], "agent:aso-keyword-strategist")
        self.assertEqual(cats["creatives"]["score"], 88)          # penalty fallback, non-assessable free
        titles = [f["title"] for f in cats["metadata"]["findings"]]
        self.assertEqual(len(titles), 3)                          # 2 dup verifier findings dropped
        self.assertIn("Live subtitle has an emoji", titles)
        kws = cats["keywords"]["findings"]
        self.assertEqual(len(kws), 1)
        self.assertEqual(kws[0]["agent"], "aso-keyword-strategist")
        self.assertEqual(kws[0]["cross_refs"][0]["agent"], "aso-competitor-intel")
        self.assertEqual(len(m["merged_duplicates"]), 3)
        self.assertNotIn("Screenshot text unreadable", [f["title"] for f in report.all_findings(m)])
        md = report.render_md(m, {"date": "2026-12-16", "platforms": ["ios"], "markets": ["us"]})
        self.assertIn("Not assessed", md)
        self.assertIn("Also flagged by:** aso-competitor-intel", md)
        self.assertIn("Platforms: ios", md)

    def test_non_owner_score_used_when_no_owner(self):
        ci = _block("keywords", 70, [])
        ci["_file"] = "aso-competitor-intel.json"
        m = report.merge([ci])
        self.assertEqual(m["categories"][0]["score"], 70)

    def test_same_title(self):
        self.assertTrue(report.same_title("Live keyword field is empty", "Keyword field is empty"))
        self.assertFalse(report.same_title("Keyword field is empty", "Subtitle is too long"))

    def test_validate(self):
        blocks = self.blocks()
        blocks.append({"_file": "bad.json", "category": "seo", "score": 140,
                       "findings": [{"severity": "huge"}]})
        v = report.validate(blocks)
        self.assertFalse(v["ok"])
        bad = v["files"]["bad.json"]["errors"]
        self.assertTrue(any("category" in e for e in bad))
        self.assertTrue(any("score" in e for e in bad))
        self.assertTrue(any("missing title" in e for e in bad))
        self.assertTrue(any("severity" in e for e in bad))
        self.assertTrue(any("must not include a score" in w for w in v["files"]["aso-verifier.json"]["warnings"]))

    def test_cli_validate_only_writes_nothing(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "findings").mkdir()
            (tmp / "findings/aso-offstore.json").write_text(json.dumps(_block("offstore", 50, [_f("x")])))
            r = subprocess.run([sys.executable, "scripts/report.py", "--audit-dir", str(tmp), "--validate-only"],
                               capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue(json.loads(r.stdout)["ok"])
            self.assertFalse((tmp / "ASO-REPORT.md").exists())
            (tmp / "findings/broken.json").write_text("{nope")
            r = subprocess.run([sys.executable, "scripts/report.py", "--audit-dir", str(tmp), "--validate-only"],
                               capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 1)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()

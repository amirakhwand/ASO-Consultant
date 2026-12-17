"""Offline tests for scripts/keywords.py (stdlib unittest; no network)."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import aso_common  # noqa: E402
import keywords  # noqa: E402


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        keywords.main(list(argv))
    return out.getvalue(), err.getvalue()


class CoverageTests(unittest.TestCase):
    def test_unknown_when_ios_keywords_absent(self):
        listing = {"platform": "ios", "title": "Habit Tracker", "subtitle": "Goal Tracker & ADHD Planner"}
        rows = {r["target"]: r for r in keywords.coverage(listing, ["habit tracker", "routine tracker"])}
        self.assertEqual(rows["habit tracker"]["status"], "OK")
        self.assertEqual(rows["routine tracker"]["status"], "UNKNOWN")
        self.assertIsNone(rows["routine tracker"]["rankable"])
        self.assertIn("keyword field not provided", rows["routine tracker"]["note"])

    def test_missing_when_keywords_known(self):
        listing = {"platform": "ios", "title": "Habit Tracker", "keywords": "mood,water"}
        row = keywords.coverage(listing, ["routine tracker"])[0]
        self.assertEqual(row["status"], "MISSING")
        self.assertFalse(row["rankable"])

    def test_android_never_unknown(self):
        listing = {"platform": "android", "title": "Loop Habit Tracker", "description": "simple"}
        self.assertEqual(keywords.coverage(listing, ["routine tracker"])[0]["status"], "MISSING")

    def test_ranks_mark_indexed(self):
        ranks = keywords.load_ranks([str(FIX / "keywords_ranks_ios.json")])
        self.assertEqual(ranks["routine tracker"], 1)
        listing = json.loads((FIX / "keywords_mine_ios.json").read_text())
        rows = {r["target"]: r for r in keywords.coverage(
            listing, ["Routine Tracker", "daily planner", "quit smoking"], ranks)}
        self.assertEqual(rows["Routine Tracker"]["status"], "INDEXED")
        self.assertIn("ranks #1", rows["Routine Tracker"]["note"])
        self.assertEqual(rows["daily planner"]["current_rank"], 3)
        self.assertEqual(rows["quit smoking"]["status"], "UNKNOWN")

    def test_rank_threshold_and_formats(self):
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "by_app.json"
            p1.write_text(json.dumps({"111": {"habit tracker": 60}, "222": {"habit tracker": 2}}))
            self.assertEqual(keywords.load_ranks([str(p1)], app_id=222), {"habit tracker": 2})
            p2 = Path(td) / "flat.json"
            p2.write_text(json.dumps({"Hábitos Diarios": 4, "x": None}))
            self.assertEqual(keywords.load_ranks([str(p2)]), {"habitos diarios": 4})
        listing = {"platform": "ios", "title": "A", "keywords": ""}
        row = keywords.coverage(listing, ["habit tracker"], {"habit tracker": 60})[0]
        self.assertEqual(row["status"], "MISSING")  # rank 60 is beyond --indexed-rank 50

    def test_cli_text_and_ranks_flag(self):
        out, _ = run_cli("coverage", "--listing", str(FIX / "keywords_mine_ios.json"),
                         "--targets", "routine planner,mood journal", "--ranks", str(FIX / "keywords_ranks_ios.json"))
        self.assertIn("[INDEXED] routine planner", out)
        self.assertIn("indexed (ranks #3)", out)
        self.assertIn("[UNKNOWN] mood journal", out)


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.comps = [aso_common.normalize_listing(c)
                      for c in json.loads((FIX / "keywords_competitors_ios.json").read_text())]
        self.mine = json.loads((FIX / "keywords_mine_ios.json").read_text())

    def test_self_excluded_by_title(self):
        res = keywords.extract(self.comps, self.mine, top=30)
        self.assertEqual(res["competitors"], 5)
        self.assertEqual(res["excluded"][0]["id"], 1438388363)

    def test_exclude_id(self):
        res = keywords.extract(self.comps, None, top=30, exclude_ids=["6443918070"])
        self.assertEqual(res["competitors"], 5)
        res = keywords.extract(self.comps, {"platform": "ios", "title": "Other", "bundle_id": "com.davetech.habit"})
        self.assertEqual(res["excluded"][0]["reason"], "same bundle_id as --mine")

    def test_ios_cover_only_indexed_fields(self):
        comps = [{"platform": "ios", "title": f"App{i}: Daily Planner", "description": "routine planner"}
                 for i in range(5)]
        mine = {"platform": "ios", "title": "Habit Tracker", "subtitle": "Goal Planner", "keywords": "focus",
                "description": "a daily planner for your routine"}
        rows = {r["term"]: r for r in keywords.extract(comps, mine, top=20)["terms"]}
        self.assertFalse(rows["daily"]["you_cover"])
        self.assertTrue(rows["daily"]["you_cover_description"])
        self.assertTrue(rows["planner"]["you_cover"])
        self.assertNotIn("uncertain", rows["daily"])
        # android: description is indexed
        for c in comps:
            c["platform"] = "android"
        mine["platform"] = "android"
        rows = {r["term"]: r for r in keywords.extract(comps, mine, top=20)["terms"]}
        self.assertTrue(rows["daily"]["you_cover"])
        self.assertNotIn("you_cover_description", rows["daily"])

    def test_urls_and_wasted_words_dropped(self):
        comps = [{"platform": "ios", "title": f"Habit App {i}",
                  "description": "see https://x.io/a and www.y.com or habitkit.app now 2024"} for i in range(5)]
        terms = [r["term"] for r in keywords.extract(comps, None, top=40)["terms"]]
        for bad in ("http", "https", "www", "x.io", "habitkit.app", "2024"):
            self.assertFalse(any(bad in t.split() for t in terms), bad)
        self.assertNotIn("app", terms)  # wasted unigram

    def test_null_subtitle_warning(self):
        res = keywords.extract(self.comps, self.mine, top=10)
        self.assertTrue(any("no subtitle" in w for w in res["warnings"]))
        self.assertTrue(any("no 'keywords' field" in w for w in res["warnings"]))
        self.assertTrue(all(r.get("uncertain") for r in res["gaps"]))
        _, err = run_cli("extract", "--competitors", str(FIX / "keywords_competitors_ios.json"),
                         "--mine", str(FIX / "keywords_mine_ios.json"), "--json")
        self.assertIn("warning:", err)


class PackTests(unittest.TestCase):
    def test_backward_compatible_shape(self):
        res = keywords.pack("Habitly: Habit Tracker", "Daily Routine", [("planner", 2), ("mood", 1)])
        f = res["fields"][0]
        self.assertEqual(f["keywords"], "planner,mood")
        self.assertEqual(f["bytes"], 12)
        self.assertEqual(f["words"], 2)
        self.assertEqual(res["not_placed"], [])

    def test_phrase_kept_whole_in_overflow_with_head_word(self):
        cands = [("daily planner", 10), ("quit smoking", 9), ("focus timer", 8), ("habit journal", 7),
                 ("mood journal", 6), ("water reminder", 5)]
        res = keywords.pack("Habit Tracker", "Goal Tracker & ADHD Planner", cands, limit=30, locales=2)
        f1, f2 = res["fields"]
        w1, w2 = f1["keywords"].split(","), f2["keywords"].split(",")
        self.assertIn("daily", w1)
        self.assertIn("daily planner", f1["completes_phrases"])
        # 'habit journal' could not fit in field 1, so field 2 repeats the head word 'habit'
        self.assertIn("habit", w2)
        self.assertIn("journal", w2)
        self.assertIn("habit journal", f2["completes_phrases"])
        for f in res["fields"]:
            self.assertLessEqual(aso_common.byte_len(f["keywords"]), 30)
        # no phrase split across fields
        for phrase in ("focus timer", "water reminder", "mood journal"):
            words = phrase.split()
            self.assertTrue(all(w in w1 or w in ("habit", "tracker") for w in words)
                            or all(w in w2 for w in words)
                            or phrase in res["phrases_not_completed"], phrase)

    def test_overflow_locale_null_with_candidates(self):
        res = keywords.pack("A", "", [("sun", 3), ("sky", 2)], limit=3, locales=2, exclude_locales=["es-MX"])
        self.assertEqual(res["fields"][0]["locale"], "en-US")
        self.assertIsNone(res["fields"][1]["locale"])
        self.assertNotIn("es-MX", res["fields"][1]["candidate_locales"])
        self.assertIn("vi", res["fields"][1]["candidate_locales"])
        self.assertEqual(res["fields"][1]["keywords"], "sky")
        self.assertNotIn("candidate_locales", res["fields"][0])

    def test_second_pass_uses_shared_words(self):
        # pass 1: 'timer' (score 9) doesn't fit after 'journal'; 'habit timer' needs habit+timer in overflow,
        # placed only once 'habit journal' put 'habit' there.
        cands = [("journal", 10), ("habit timer", 9), ("habit journal", 8)]
        res = keywords.pack("Tracker", "", cands, limit=13, locales=2)
        f2 = res["fields"][1]
        self.assertIn("habit timer", f2["completes_phrases"] + res["fields"][0]["completes_phrases"])
        self.assertEqual(res["phrases_not_completed"], [])

    def test_second_pass_fills_leftover_with_short_words(self):
        cands = [("meditation", 10), ("breathing", 9), ("log", 1)]
        res = keywords.pack("X", "", cands, limit=16, locales=1)
        self.assertEqual(res["fields"][0]["keywords"], "meditation,log")
        self.assertEqual(res["not_placed"], ["breathing"])

    def test_category_words_dropped(self):
        cands = [("productivity", 10), ("health", 9), ("focus", 8)]
        res = keywords.pack("Habit Tracker", "", cands, categories=["Health & Fitness", "Productivity"])
        self.assertEqual(res["fields"][0]["keywords"], "focus")
        self.assertEqual(res["dropped"]["category"], ["health", "productivity"])

    def test_cli_reads_genres_from_listing(self):
        with tempfile.TemporaryDirectory() as td:
            lp = Path(td) / "l.json"
            lp.write_text(json.dumps({"platform": "ios", "locale": "en-GB", "title": "Habit Tracker",
                                      "primary_genre": "Productivity", "genres": ["Productivity", "Health & Fitness"]}))
            out, _ = run_cli("pack", "--listing", str(lp), "--candidates", "fitness,productivity,streak", "--json")
        res = json.loads(out)
        self.assertEqual(res["fields"][0]["keywords"], "streak")
        self.assertEqual(res["fields"][0]["locale"], "en-GB")

    def test_singular_surface(self):
        res = keywords.pack("Habit Tracker", "", [("friends", 3), ("analytics", 2), ("reminders", 1)])
        self.assertEqual(res["fields"][0]["keywords"], "friend,analytics,reminder")
        self.assertEqual(res["surface_changes"], {"friends": "friend", "reminders": "reminder"})
        res = keywords.pack("Habit Tracker", "", [("friends", 3)], keep_plurals=True)
        self.assertEqual(res["fields"][0]["keywords"], "friends")


class ScoreTests(unittest.TestCase):
    def test_buckets(self):
        rows = {r["keyword"]: r for r in keywords.score_csv(str(FIX / "keywords_scored.csv"))}
        self.assertEqual(rows["habit tracker"]["bucket"], "defend")
        self.assertEqual(rows["quit smoking"]["bucket"], "exclude")
        self.assertEqual(rows["mood tracker"]["bucket"], "quick-win")
        self.assertEqual(rows["adhd planner"]["current_rank"], 5)
        self.assertIn("push", rows["adhd planner"]["note"])
        ordered = [r["keyword"] for r in keywords.score_csv(str(FIX / "keywords_scored.csv"))]
        self.assertEqual(ordered[-1], "quit smoking")  # excluded rows sink

    def test_legacy_csv_and_prefixed_rank_column(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "k.csv"
            p.write_text("keyword,popularity,difficulty,relevance,current_rank_us_itunes\nhabit,60,30,5,2\n")
            r = keywords.score_csv(str(p))[0]
            self.assertEqual(r["bucket"], "defend")
            p.write_text("keyword,volume,difficulty,relevance\nhabit,60,60,5\n")
            self.assertEqual(keywords.score_csv(str(p))[0]["bucket"], "head-term")


class EstimateTests(unittest.TestCase):
    def test_estimate_term(self):
        results = [{"id": i, "title": t, "rating_count": rc, "rank": i}
                   for i, (t, rc) in enumerate([("Habit Tracker", 150000), ("Habit Tracker - HabitKit", 9000),
                                                 ("Finch", 500000)] + [("Other", 1000)] * 7, 1)]
        hints = [{"term": "the habit burger grill", "position": 1}, {"term": "habit tracker", "position": 2}]
        row = keywords.estimate_term("habit tracker", results, hints, app="2")
        self.assertEqual(row["popularity"], 82)
        self.assertEqual(row["current_rank"], 2)
        self.assertTrue(0 < row["difficulty"] <= 100)
        self.assertIn("autocomplete pos 2 under 'habit'", row["source"])
        none = keywords.estimate_term("zzz", [], [], app="2")
        self.assertEqual((none["popularity"], none["difficulty"], none["current_rank"]), (5, 0, ""))

    def test_write_score_csv_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "est.csv"
            keywords.write_score_csv(str(p), [{"keyword": "habit", "popularity": 50, "difficulty": 20,
                                               "relevance": 5, "source": "estimate", "current_rank": 3}])
            with p.open() as fh:
                self.assertEqual(next(csv.reader(fh))[:6], keywords.SCORE_COLUMNS)
            self.assertEqual(keywords.score_csv(str(p))[0]["bucket"], "defend")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Analyze app reviews: rating mix, complaint themes, per-version trend,
language users use (keyword ideas), and which reviews to answer first.

Input: JSON list from `store_fetch.py ios-reviews`, or a CSV export from
Google Play Console (Reviews > Download) / App Store Connect / any tool with
columns like rating|Star Rating, text|Review Text, title|Review Title, version.

  reviews_analyze.py reviews.json [--json] [--top 15]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import STOPWORDS, emit, singular, tokenize  # noqa: E402

THEMES = {
    "crash_bug": r"crash|bug|freez|broken|glitch|not work|doesn'?t work|won'?t (open|load)|error|stuck|black screen",
    "performance": r"slow|lag|battery|drain|heavy|loading|takes forever|storage",
    "login_account": r"log ?in|sign ?in|password|account|verification|otp|locked out",
    "ads": r"\bads?\b|advert|commercial|pop-?up",
    "pricing_subscription": r"subscri|price|expensive|paywall|pay|charged|refund|trial|premium|money",
    "sync_data_loss": r"sync|lost (my|all)|data (loss|gone)|backup|deleted",
    "ux_confusing": r"confus|hard to|can'?t find|complicated|intuitive|cluttered|ui|interface|design",
    "feature_request": r"wish|please add|would be (nice|great)|feature request|should (add|have)|missing|need(s)? (a|an|to)",
    "notifications": r"notification|spam|reminder",
    "support": r"support|customer service|no response|contact",
    "privacy": r"privacy|tracking|permission|data collection|creepy",
    "praise": r"love|great|awesome|amazing|excellent|best|perfect|helpful|life ?saver|recommend",
}


def load(path: str) -> List[Dict]:
    p = Path(path)
    if p.suffix.lower() == ".csv":
        rows = []
        with p.open(newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                low = {k.strip().lower(): v for k, v in r.items() if k}
                rating = low.get("rating") or low.get("star rating") or low.get("stars") or 0
                rows.append({
                    "rating": int(float(rating or 0)),
                    "title": low.get("title") or low.get("review title") or "",
                    "text": low.get("text") or low.get("review text") or low.get("review") or "",
                    "version": low.get("version") or low.get("app version name") or low.get("app version code") or "",
                    "date": low.get("date") or low.get("review submit date and time") or "",
                    "language": low.get("reviewer language") or low.get("language") or "",
                    "replied": bool(low.get("developer reply text") or low.get("response")),
                })
        return rows
    data = json.loads(p.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("reviews", [])


def analyze(reviews: List[Dict], top: int = 15) -> Dict:
    n = len(reviews)
    dist = Counter(int(r.get("rating") or 0) for r in reviews)
    avg = round(sum(k * v for k, v in dist.items()) / n, 2) if n else None
    theme_counts: Dict[str, Counter] = {t: Counter() for t in THEMES}
    examples: Dict[str, List[str]] = defaultdict(list)
    for r in reviews:
        txt = f"{r.get('title') or ''} {r.get('text') or ''}"
        stars = int(r.get("rating") or 0)
        bucket = "negative" if stars <= 2 else "neutral" if stars == 3 else "positive"
        for t, pat in THEMES.items():
            if re.search(pat, txt, re.I):
                theme_counts[t][bucket] += 1
                if bucket == "negative" and len(examples[t]) < 3 and t != "praise":
                    examples[t].append(txt.strip()[:220])
    themes = sorted(
        ({"theme": t, "negative": c["negative"], "neutral": c["neutral"], "positive": c["positive"],
          "negative_share": round(c["negative"] / max(1, sum(1 for r in reviews if int(r.get('rating') or 0) <= 2)), 2),
          "examples": examples.get(t, [])} for t, c in theme_counts.items()),
        key=lambda x: -x["negative"])

    by_version: Dict[str, List[int]] = defaultdict(list)
    for r in reviews:
        if r.get("version"):
            by_version[str(r["version"])].append(int(r.get("rating") or 0))
    versions = [{"version": v, "count": len(s), "avg": round(sum(s) / len(s), 2)}
                for v, s in sorted(by_version.items(), key=lambda kv: _vkey(kv[0]))]

    # language of happy users = keyword + screenshot caption ideas
    pos_words = Counter()
    pos_bigrams = Counter()
    for r in reviews:
        if int(r.get("rating") or 0) >= 4:
            toks = [t for t in tokenize(f"{r.get('title') or ''} {r.get('text') or ''}")]
            pos_words.update(singular(t) for t in toks if t not in STOPWORDS and len(t) > 3)
            pos_bigrams.update(" ".join(b) for b in zip(toks, toks[1:])
                               if b[0] not in STOPWORDS and b[1] not in STOPWORDS)
    generic = {"app", "great", "love", "good", "really", "just", "like", "best", "awesome", "amazing", "use",
               "using", "would", "very", "much", "time", "it's", "i've", "thank", "thanks", "easy", "nice"}
    priority = sorted(
        (r for r in reviews if int(r.get("rating") or 0) <= 3 and not r.get("replied")),
        key=lambda r: (int(r.get("rating") or 0), -len(r.get("text") or "")))[:10]
    return {
        "reviews": n,
        "average_in_sample": avg,
        "distribution": {str(k): dist.get(k, 0) for k in range(5, 0, -1)},
        "negative_share": round(sum(dist.get(k, 0) for k in (1, 2)) / n, 3) if n else None,
        "themes": themes,
        "versions": versions,
        "user_language_keywords": [w for w, _ in pos_words.most_common(top * 2) if w not in generic][:top],
        "user_language_phrases": [w for w, _ in pos_bigrams.most_common(top)],
        "reply_first": [{"rating": r.get("rating"), "version": r.get("version"),
                         "text": (r.get("text") or "")[:300]} for r in priority],
        "notes": [
            "Sample-based: Apple's RSS feed returns only the most recent ~500 reviews per country.",
            "Fix the top negative theme first; reply to the 'reply_first' reviews once fixed and ask for an update.",
            "Use user_language_* terms as keyword candidates and screenshot caption wording.",
        ],
    }


def _vkey(v: str):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reviews")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = analyze(load(a.reviews), a.top)
    if a.json:
        emit(res)
    else:
        print(f"{res['reviews']} reviews, avg {res['average_in_sample']}, distribution {res['distribution']}")
        for t in res["themes"][:8]:
            if t["negative"]:
                print(f"  {t['theme']:22} negative mentions: {t['negative']}")
        print("versions:", ", ".join(f"{v['version']}={v['avg']}({v['count']})" for v in res["versions"][-6:]))
        print("user language:", ", ".join(res["user_language_keywords"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

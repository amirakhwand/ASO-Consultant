#!/usr/bin/env python3
"""Analyze app reviews: rating mix, complaint themes, per-version and monthly
trend (with regression flags), store-policy signals, the language users use
(keyword ideas), and which reviews to answer first.

Input: JSON list from `store_fetch.py ios-reviews` / `play-reviews`, or a CSV
export from Google Play Console (Reviews > Download) / App Store Connect / any
tool with columns like rating|Star Rating, text|Review Text, title|Review
Title, version, date.

  reviews_analyze.py reviews.json [--json] [--top 15] [--max-rating N]

--max-rating N   analyze only reviews rated N stars or lower (e.g. 2 for a
                 complaints-only pass).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import STOPWORDS, emit, singular, tokenize  # noqa: E402

# Negations that flip praise words ("not recommend", "wouldn't recommend", "no longer love").
_NEG = r"(?:not|never|wouldn'?t|would not|don'?t|do not|didn'?t|did not|can'?t|cannot|won'?t|no longer|hardly)"

THEMES = {
    "crash_bug": r"\bcrash|\bbugs?\b|\bbuggy\b|\bfreez|\bbroken\b|glitch|not work|doesn'?t work|don'?t work|"
                 r"stopped working|won'?t (open|load|launch)|doesn'?t (open|load|launch)|\berrors?\b|\bstuck\b|"
                 r"black screen",
    "performance": r"\bslow|\blag(s|gy|ging)?\b|battery|\bdrain|\bheavy\b|takes forever|loading|storage space",
    "login_account": r"\blog ?in\b|\bsign ?in\b|password|\baccount\b|verification|\botp\b|locked out",
    "ads": r"\bads?\b|advert|commercial|pop-?up ads?",
    "pricing_subscription": r"subscri|\bprices?\b|\bpricing\b|expensive|\bpay(s|ing|wall|walls|ment|ments)?\b|"
                            r"\bpaid\b|\bcharged\b|\brefund|\btrial\b|premium|\bmoney\b|\bcosts?\b",
    "sync_data_loss": r"\bsync|lost (my|all)|data (loss|gone)|\bbackups?\b|\bdeleted (all|my|everything)|wiped",
    "ux_confusing": r"confus|hard to (use|find|navigate|understand|figure)|can'?t find|complicated|"
                    r"not (very )?intuitive|unintuitive|cluttered|clunky",
    "feature_request": r"\bwish\b|please add|would be (nice|great|awesome|helpful)|feature request|"
                       r"should (add|have)|\bmissing\b|need(s)? (a|an|to)",
    "notifications": r"notification|reminder",
    "support": r"\bsupport\b|customer service|no response|never (heard|responded|replied|answered)|"
               r"\bcontact(ed|ing)?\b(?!\s+us\s+to\b[^.!?]{0,30}\bbeta)",
    "privacy": r"privacy|tracking|permission|data collection|creepy",
    "review_prompt_spam": r"\b(ask|asks|asked|asking)\b[^.!?]{0,25}\b(to )?(be )?(rate|rated|rating|review)\b|"
                          r"keeps? asking[^.!?]{0,30}(rate|rating|review)|\brate (it|us|this)\b|"
                          r"(review|rating) (pop|prompt|request)|"
                          r"every ?time i open[^.!?]{0,60}\b(rate|rating|review)|"
                          r"\b(rate|rating|review)\b[^.!?]{0,60}every ?time i open",
    "not_recommended": _NEG + r"\s+(\w+\s+)?recommend",
    "praise": r"\blove|\bgreat\b|awesome|amazing|excellent|\bbest\b|perfect|helpful|life ?saver|\brecommend",
}
# Bare UI words count as a UX complaint only next to a negative cue in the same sentence.
_UX_TERMS = re.compile(r"\b(ui|interface|design|redesign|layout|navigation|menus?)\b", re.I)
_UX_CUES = re.compile(r"\b(bad|terrible|awful|clunky|ugly|poor|worse|worst|horrible|annoying|hate|confusing|"
                      r"cluttered|outdated|messy|changed|ruined)\b|not (good|great|intuitive|user.?friendly)", re.I)
_PRAISE_NEGATED = re.compile(_NEG + r"\s+(\w+\s+)?(recommend|love|great|helpful|perfect|best|worth)\w*", re.I)
POSITIVE_THEMES = {"praise"}

# Store-policy signals: complaints that map to review-guideline or policy risks.
POLICY_SIGNALS = {
    "review_prompt_spam": {
        "pattern": THEMES["review_prompt_spam"],
        "why": "Repeated or custom rating prompts: Apple allows the system prompt max 3x/365 days "
               "(Guideline 5.6.1, SKStoreReviewController); Play requires the In-App Review API and forbids "
               "incentives or prompts that interrupt. Users punish prompt spam with 1-star reviews.",
    },
    "account_deletion": {
        "pattern": r"delete (my |the |your )?account|account deletion|can'?t (delete|remove) (my |the )?account|"
                   r"remove my (data|account)|close my account|erase my data",
        "why": "Apple Guideline 5.1.1(v) and Google Play's account-deletion policy require in-app account "
               "deletion (and a web link on Play) for apps that create accounts.",
    },
    "refund_charge": {
        "pattern": r"\brefund|\bcharged\b|unauthori[sz]ed (charge|payment)|double charged|billed|hidden (fee|charge)|"
                   r"auto-?renew|can'?t cancel|cancel(l)?(ed|ing)? (my |the )?(subscription|trial)|"
                   r"(took|stole|taking) my money|scam",
        "why": "Billing complaints: subscription terms must be clear before purchase (Apple 3.1.2, Play "
               "Subscriptions policy). Check the paywall shows price, period and trial end; point users to refunds.",
    },
}


def _clean(text: str) -> str:
    return (text or "").replace("\u2019", "'").replace("\u2018", "'")


def _rating(r: Dict) -> int:
    try:
        return int(float(r.get("rating") or 0))
    except (TypeError, ValueError):
        return 0


def _date(r: Dict) -> str:
    """ISO-sortable date string (YYYY-MM-DD...) or ''."""
    d = str(r.get("date") or "").strip()
    if re.match(r"\d{4}-\d{2}-\d{2}", d):
        return d[:19]
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", d)  # US-style CSV exports
    if m:
        return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    return ""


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


def match_themes(txt: str) -> List[str]:
    """Theme keys that match one review's title + text."""
    txt = _clean(txt)
    hits = []
    for t, pat in THEMES.items():
        probe = _PRAISE_NEGATED.sub(" ", txt) if t == "praise" else txt
        if re.search(pat, probe, re.I):
            hits.append(t)
    if "ux_confusing" not in hits:
        for sent in re.split(r"[.!?\n]+", txt):
            if _UX_TERMS.search(sent) and _UX_CUES.search(sent):
                hits.append("ux_confusing")
                break
    return hits


def _mean(xs: List[int]) -> Optional[float]:
    return round(sum(xs) / len(xs), 2) if xs else None


def version_trend(reviews: List[Dict], min_n: int = 5, drop: float = 0.5, window: int = 3) -> List[Dict]:
    """Per-version stats ordered by each version's most recent review date (oldest first; the
    newest build is last). A version is flagged as a regression when it has >= min_n reviews and
    its average is >= drop below the pooled mean of the `window` preceding versions."""
    by_v: Dict[str, List[Dict]] = defaultdict(list)
    for r in reviews:
        if r.get("version"):
            by_v[str(r["version"])].append(r)
    rows = []
    for v, rs in by_v.items():
        dates = [d for d in (_date(r) for r in rs) if d]
        rows.append({"version": v, "count": len(rs), "avg": _mean([_rating(r) for r in rs]),
                     "first_date": min(dates)[:10] if dates else None,
                     "last_date": max(dates)[:10] if dates else None,
                     "_ratings": [_rating(r) for r in rs]})
    rows.sort(key=lambda x: (x["last_date"] or "", _vkey(x["version"])))
    for i, row in enumerate(rows):
        prev = [s for p in rows[max(0, i - window):i] for s in p["_ratings"]]
        trailing = _mean(prev) if len(prev) >= min_n else None
        row["trailing_avg"] = trailing
        row["regression"] = bool(trailing is not None and row["count"] >= min_n
                                 and row["avg"] <= trailing - drop)
    for row in rows:
        del row["_ratings"]
    return rows


def monthly_trend(reviews: List[Dict]) -> List[Dict]:
    by_m: Dict[str, List[int]] = defaultdict(list)
    for r in reviews:
        d = _date(r)
        if d:
            by_m[d[:7]].append(_rating(r))
    return [{"month": m, "n": len(s), "avg": _mean(s), "low_count": sum(1 for x in s if x <= 2)}
            for m, s in sorted(by_m.items())]


def policy_signals(reviews: List[Dict]) -> Dict:
    out = {}
    for key, spec in POLICY_SIGNALS.items():
        hits = [r for r in reviews
                if re.search(spec["pattern"], _clean(f"{r.get('title') or ''} {r.get('text') or ''}"), re.I)]
        out[key] = {
            "count": len(hits),
            "low_rating_count": sum(1 for r in hits if _rating(r) <= 2),
            "examples": [{"rating": _rating(r), "date": _date(r)[:10] or None, "version": r.get("version"),
                          "text": _clean(f"{r.get('title') or ''} {r.get('text') or ''}").strip()[:220]}
                         for r in sorted(hits, key=lambda r: _date(r), reverse=True)[:3]],
            "why": spec["why"],
        }
    return out


def analyze(reviews: List[Dict], top: int = 15, max_rating: Optional[int] = None) -> Dict:
    if max_rating is not None:
        reviews = [r for r in reviews if _rating(r) <= max_rating]
    n = len(reviews)
    dist = Counter(_rating(r) for r in reviews)
    avg = round(sum(k * v for k, v in dist.items()) / n, 2) if n else None
    theme_counts: Dict[str, Counter] = {t: Counter() for t in THEMES}
    examples: Dict[str, List[str]] = defaultdict(list)
    n_neg = sum(1 for r in reviews if _rating(r) <= 2)
    for r in sorted(reviews, key=lambda r: _date(r), reverse=True):
        txt = _clean(f"{r.get('title') or ''} {r.get('text') or ''}")
        stars = _rating(r)
        bucket = "negative" if stars <= 2 else "neutral" if stars == 3 else "positive"
        for t in match_themes(txt):
            theme_counts[t][bucket] += 1
            want = "positive" if t in POSITIVE_THEMES else "negative"
            if bucket == want and len(examples[t]) < 3:
                examples[t].append(txt.strip()[:220])
    themes = sorted(
        ({"theme": t, "kind": "positive" if t in POSITIVE_THEMES else "complaint",
          "negative": c["negative"], "neutral": c["neutral"], "positive": c["positive"],
          "negative_share": round(c["negative"] / max(1, n_neg), 2),
          "examples": examples.get(t, [])} for t, c in theme_counts.items()),
        key=lambda x: (x["kind"] == "positive", -x["negative"]))

    versions = version_trend(reviews)

    # language of happy users = keyword + screenshot caption ideas
    pos_words = Counter()
    pos_bigrams = Counter()
    for r in reviews:
        if _rating(r) >= 4:
            toks = [t for t in tokenize(_clean(f"{r.get('title') or ''} {r.get('text') or ''}"))]
            pos_words.update(w for w in (singular(t) for t in toks if t not in STOPWORDS and len(t) > 3)
                             if w not in STOPWORDS)
            pos_bigrams.update(" ".join(b) for b in zip(toks, toks[1:])
                               if b[0] not in STOPWORDS and b[1] not in STOPWORDS)
    generic = {"app", "great", "love", "good", "really", "just", "like", "best", "awesome", "amazing", "use",
               "using", "would", "very", "much", "time", "it's", "i've", "thank", "thanks", "easy", "nice"}
    candidates = [r for r in reviews if _rating(r) <= 3 and not r.get("replied")]
    candidates.sort(key=lambda r: _date(r), reverse=True)           # newest first ...
    candidates.sort(key=lambda r: _rating(r))                       # ... within each rating (stable)
    priority = candidates[:10]
    has_reply_status = any("replied" in r for r in reviews)
    notes = [
        "Sample-based: Apple's RSS feed returns only the most recent ~500 reviews per country.",
        "Versions are ordered by their most recent review date (newest last), not by version number.",
        "Fix the top complaint theme first; reply to the 'reply_first' reviews once fixed and ask for an update.",
        "Use user_language_* terms as keyword candidates and screenshot caption wording.",
    ]
    if not has_reply_status:
        notes.append("This source has no developer-reply status (Apple's RSS feed does not include replies): "
                     "reply_first may list reviews you already answered. Check App Store Connect > Ratings and "
                     "Reviews before replying.")
    if max_rating is not None:
        notes.append(f"Filtered to reviews rated {max_rating} stars or lower.")
    return {
        "reviews": n,
        "max_rating": max_rating,
        "average_in_sample": avg,
        "distribution": {str(k): dist.get(k, 0) for k in range(5, 0, -1)},
        "negative_share": round(sum(dist.get(k, 0) for k in (1, 2)) / n, 3) if n else None,
        "themes": themes,
        "versions": versions,
        "recent_versions": versions[-6:][::-1],
        "regressions": [v for v in versions if v["regression"]],
        "monthly": monthly_trend(reviews),
        "policy_signals": policy_signals(reviews),
        "user_language_keywords": [w for w, _ in pos_words.most_common(top * 2) if w not in generic][:top],
        "user_language_phrases": [w for w, _ in pos_bigrams.most_common(top)],
        "reply_first": [{"rating": _rating(r), "date": _date(r)[:10] or None, "version": r.get("version"),
                         "id": r.get("id"), "title": (r.get("title") or "")[:120],
                         "text": (r.get("text") or "")[:300]} for r in priority],
        "reply_status_available": has_reply_status,
        "notes": notes,
    }


def _vkey(v: str):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v)]


def render_text(res: Dict) -> str:
    L = [f"{res['reviews']} reviews, avg {res['average_in_sample']}, distribution {res['distribution']}"]
    complaints = [t for t in res["themes"] if t["kind"] == "complaint" and t["negative"]]
    for t in complaints[:8]:
        L.append(f"  {t['theme']:22} negative mentions: {t['negative']}")
    for t in res["themes"]:
        if t["kind"] == "positive":
            L.append(f"  {t['theme']:22} positive mentions: {t['positive']}")
    L.append("recent versions (newest first): " + ", ".join(
        f"{v['version']}={v['avg']}({v['count']}, {v['last_date'] or 'n/a'})"
        + (" REGRESSION" if v["regression"] else "") for v in res["recent_versions"]))
    for v in res["regressions"]:
        L.append(f"  regression: {v['version']} avg {v['avg']} (n={v['count']}) vs trailing {v['trailing_avg']}")
    if res["monthly"]:
        L.append("monthly: " + ", ".join(f"{m['month']}={m['avg']}({m['n']}, {m['low_count']} low)"
                                         for m in res["monthly"][-6:]))
    sig = [f"{k}={v['count']}" for k, v in res["policy_signals"].items() if v["count"]]
    if sig:
        L.append("policy signals: " + ", ".join(sig))
    L.append("user language: " + ", ".join(res["user_language_keywords"]))
    if not res["reply_status_available"]:
        L.append("note: source has no reply status; check App Store Connect before replying.")
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reviews")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--max-rating", type=int, default=None, choices=range(1, 6), metavar="N",
                    help="only analyze reviews rated N stars or lower")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = analyze(load(a.reviews), a.top, a.max_rating)
    if a.json:
        emit(res)
    else:
        print(render_text(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Lint App Store / Google Play metadata against platform limits, policy and
ASO best practice.

Usage:
  metadata_lint.py LISTING [--platform ios|android] [--locale en-US]
                   [--keywords "habit tracker,daily planner"] [--competitors "Notion,Todoist"]
                   [--brand "Acme"] [--json]

LISTING is a JSON file (see examples/listing.ios.json), a fastlane metadata
directory (fastlane/metadata for iOS, fastlane/metadata/android for Play), or a
Gradle Play Publisher directory (app/src/main/play).

Each finding: {id, severity, field, message, fix, evidence}. Severities:
critical (will be rejected / policy violation), high (large ranking or
conversion loss), medium, low, info.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import (  # noqa: E402
    ANDROID_LIMITS, EMOJI_RE, GENERIC_RELEASE_NOTES, IOS_LIMITS, IOS_WASTED_WORDS,
    OTHER_PLATFORM_TERMS_ANDROID, OTHER_PLATFORM_TERMS_IOS, PERFORMANCE_TERMS, RANKING_PRICE_TERMS,
    REPEATED_SPECIAL_RE, STOPWORDS, all_caps_words, byte_len, char_len, emit,
    find_patterns, load_listing, singular, tokenize,
)

SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def f(fid, sev, field, msg, fix, evidence=None):
    return {"id": fid, "severity": sev, "field": field, "message": msg, "fix": fix,
            "evidence": evidence}


def _phrase_present(phrase: str, words: set) -> bool:
    toks = [singular(t) for t in tokenize(phrase) if t not in STOPWORDS]
    return bool(toks) and all(t in words for t in toks)


def lint_common(l: Dict, limits: Dict, out: List[Dict]) -> None:
    for field, lim in limits.items():
        val = l.get(field)
        if not isinstance(val, str):
            continue
        n = byte_len(val) if (field == "keywords" and l["platform"] == "ios") else char_len(val)
        if n > lim:
            unit = "bytes" if field == "keywords" and l["platform"] == "ios" else "characters"
            out.append(f(f"{field}.too_long", "critical", field,
                         f"{field} is {n} {unit}; limit is {lim}.",
                         f"Cut to {lim} {unit} or fewer. The store will reject longer values.",
                         {"length": n, "limit": lim}))


def lint_ios(l: Dict, args) -> List[Dict]:
    out: List[Dict] = []
    lint_common(l, IOS_LIMITS, out)
    title = l.get("title") or ""
    subtitle = l.get("subtitle") or ""
    keywords = l.get("keywords") or ""
    promo = l.get("promotional_text") or ""
    desc = l.get("description") or ""
    notes = l.get("whats_new") or ""
    dev = l.get("developer_name") or ""

    if not title:
        out.append(f("title.missing", "critical", "title", "App name is empty.", "Add an app name (30 chars)."))
    elif char_len(title) < 22:
        out.append(f("title.underused", "medium", "title",
                     f"App name uses {char_len(title)}/30 characters.",
                     "The name is the highest-weighted ranking field. Add your #1 keyword after the brand, "
                     "e.g. 'Brand: Core Keyword Phrase' or 'Brand - Keyword Keyword'.",
                     {"length": char_len(title)}))

    if not subtitle:
        out.append(f("subtitle.missing", "high", "subtitle", "Subtitle is empty.",
                     "Add a 30-character, benefit-led subtitle that contains your 2nd-priority keywords. "
                     "It is indexed and shown in search results."))
    elif char_len(subtitle) < 20:
        out.append(f("subtitle.underused", "medium", "subtitle",
                     f"Subtitle uses {char_len(subtitle)}/30 characters.",
                     "Fill it with indexed keywords phrased as a benefit."))

    # --- keywords field --------------------------------------------------
    if not keywords:
        out.append(f("keywords.missing", "critical", "keywords", "Keyword field is empty.",
                     "Fill all 100 bytes with comma-separated single words not already in name/subtitle. "
                     "Run keywords.py pack to build it."))
    else:
        b = byte_len(keywords)
        if b < 90 and b <= IOS_LIMITS["keywords"]:
            out.append(f("keywords.underused", "high", "keywords",
                         f"Keyword field uses {b}/100 bytes.",
                         "Unused bytes are lost ranking opportunities. Add more relevant single words.",
                         {"bytes": b}))
        if re.search(r",\s+|\s+,", keywords):
            out.append(f("keywords.spaces", "medium", "keywords",
                         "Spaces around commas waste bytes.",
                         "Use 'word1,word2,word3' with no spaces after commas.",
                         {"bytes_wasted": len(re.findall(r"\s+(?=,)|(?<=,)\s+", keywords))}))
        terms = [t.strip() for t in keywords.split(",") if t.strip()]
        short_terms = [t for t in terms if len(t) < 3]
        if short_terms:
            out.append(f("keywords.too_short", "medium", "keywords",
                         "Keywords of 1-2 characters.",
                         "App Store Connect requires each keyword to be longer than two characters. Merge or drop "
                         "them (e.g. '3d' -> keep only if accepted; use 'ar' only inside a longer term).",
                         short_terms))
        multi = [t for t in terms if " " in t]
        if multi:
            out.append(f("keywords.phrases", "low", "keywords",
                         f"{len(multi)} multi-word phrases in keyword field.",
                         "Apple combines individual words across name, subtitle and keywords, so phrases "
                         "usually waste bytes. Split into single words unless word order matters.",
                         multi[:10]))
        kw_words = [w for t in terms for w in tokenize(t)]
        counts = Counter(singular(w) for w in kw_words)
        dups = sorted(w for w, c in counts.items() if c > 1)
        if dups:
            out.append(f("keywords.duplicates", "high", "keywords",
                         "Words repeated inside the keyword field (incl. singular/plural pairs).",
                         "Each word only needs to appear once; Apple handles most plurals. Remove repeats.",
                         dups))
        ts_words = {singular(w) for w in tokenize(title + " " + subtitle)}
        overlap = sorted({w for w in kw_words if singular(w) in ts_words})
        if overlap:
            out.append(f("keywords.overlap_title_subtitle", "high", "keywords",
                         "Keyword field repeats words already in the name or subtitle.",
                         "Words in the name/subtitle are already indexed. Remove them and reuse the bytes.",
                         overlap))
        wasted = sorted({w for w in kw_words if w in IOS_WASTED_WORDS})
        if wasted:
            out.append(f("keywords.wasted_words", "medium", "keywords",
                         "Keyword field contains words Apple ignores or indexes already "
                         "('app', category names, stop words, 'free', 'iphone').",
                         "Remove them.", wasted))
        dev_words = {singular(w) for w in tokenize(dev)} - STOPWORDS
        dev_overlap = sorted({w for w in kw_words if singular(w) in dev_words})
        if dev_overlap:
            out.append(f("keywords.developer_name", "medium", "keywords",
                         "Keyword field repeats the developer/company name, which is already indexed.",
                         "Remove it.", dev_overlap))

    # --- competitor / trademark / pricing terms ------------------------
    comp = [c.strip() for c in (args.competitors or "").split(",") if c.strip()]
    indexed_text = " ".join([title, subtitle, keywords])
    hits = [c for c in comp if re.search(r"\b%s\b" % re.escape(c), indexed_text, re.I)]
    if hits:
        out.append(f("policy.competitor_terms", "critical", "keywords",
                     "Competitor or trademarked names in indexed metadata.",
                     "App Review Guideline 2.3.7 forbids packing metadata with trademarked terms or popular "
                     "app names. Remove them; this is a common rejection reason.", hits))
    for field, val in (("title", title), ("subtitle", subtitle), ("keywords", keywords)):
        p = find_patterns(val, RANKING_PRICE_TERMS)
        if p:
            out.append(f(f"policy.{field}.pricing_or_claims", "high", field,
                         f"{field} contains pricing, ranking or promotional terms.",
                         "Guideline 2.3.7: don't use pricing information or irrelevant phrases to game search. "
                         "Use promotional text or in-app events for offers.", p))
        if EMOJI_RE.search(val or ""):
            out.append(f(f"{field}.emoji", "medium", field, f"Emoji in {field}.",
                         "Emoji are not indexed, take characters, and often get rejected in the name. Remove.",
                         EMOJI_RE.findall(val)))
    # other platforms
    for field, val in (("title", title), ("subtitle", subtitle), ("description", desc),
                       ("promotional_text", promo), ("whats_new", notes), ("keywords", keywords)):
        p = find_patterns(val, OTHER_PLATFORM_TERMS_IOS)
        if p:
            out.append(f(f"policy.{field}.other_platforms", "critical", field,
                         "Mentions another mobile platform.",
                         "Guideline 2.3.10: don't reference other mobile platforms in App Store metadata. Remove.",
                         p))

    if title and subtitle:
        rep = sorted({singular(w) for w in tokenize(title)} & {singular(w) for w in tokenize(subtitle)} - STOPWORDS)
        if rep:
            out.append(f("subtitle.repeats_title", "medium", "subtitle",
                         "Subtitle repeats words from the app name.",
                         "Repeating a word doesn't add ranking weight on iOS. Use new keywords instead.", rep))

    # --- non-indexed but conversion fields --------------------------------
    if not promo:
        out.append(f("promotional_text.missing", "medium", "promotional_text",
                     "Promotional text is empty.",
                     "It's the first text on the product page and can change anytime without review. "
                     "Use it for a timely hook: a new feature, event, award or offer (≤170 chars)."))
    if desc:
        first = desc.strip().split("\n")[0]
        if char_len(first) < 40:
            out.append(f("description.weak_opening", "medium", "description",
                         "The first line of the description is very short.",
                         "Only about the first 3 lines show before 'more'. Lead with the core benefit and proof.",
                         first))
        if "\n" not in desc.strip() and char_len(desc) > 500:
            out.append(f("description.wall_of_text", "low", "description",
                         "Description has no line breaks.",
                         "Use short paragraphs and bullet lists so it can be scanned."))
    else:
        out.append(f("description.missing", "critical", "description", "Description is empty.", "Write one."))

    _release_notes(notes, out)
    _target_keyword_coverage(l, args, out, fields=("title", "subtitle", "keywords"))
    return out


def _release_notes(notes: str, out: List[Dict]) -> None:
    if not notes:
        return
    if find_patterns(notes, GENERIC_RELEASE_NOTES) and char_len(notes) < 120:
        out.append(f("whats_new.generic", "low", "whats_new",
                     "Release notes are generic ('bug fixes and improvements').",
                     "Name the user-visible change and its benefit. Returning users and reviewers read this; "
                     "it signals an actively maintained app.", notes[:120]))


def _target_keyword_coverage(l: Dict, args, out: List[Dict], fields) -> None:
    targets = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    if not targets:
        return
    words = set()
    for fld in fields:
        words |= {singular(w) for w in tokenize(l.get(fld) or "")}
    missing = [t for t in targets if not _phrase_present(t, words)]
    if missing:
        out.append(f("keywords.targets_not_covered", "high", ",".join(fields),
                     f"{len(missing)}/{len(targets)} target keywords are not fully covered by indexed fields.",
                     "Every word of a target phrase must appear somewhere in the indexed fields for the app "
                     "to rank for it. Add the missing words (highest priority in the title).", missing))
    title_words = {singular(w) for w in tokenize(l.get("title") or "")}
    if targets and not _phrase_present(targets[0], title_words):
        out.append(f("title.primary_keyword_missing", "high", "title",
                     f"Primary target keyword '{targets[0]}' is not in the title.",
                     "The title carries the most ranking weight on both stores. Put the #1 keyword in it.",
                     targets[0]))


def lint_android(l: Dict, args) -> List[Dict]:
    out: List[Dict] = []
    lint_common(l, ANDROID_LIMITS, out)
    title = l.get("title") or ""
    short = l.get("short_description") or ""
    desc = l.get("description") or ""
    dev = l.get("developer_name") or ""
    brand = [b.strip() for b in (args.brand or "").split(",") if b.strip()]

    if not title:
        out.append(f("title.missing", "critical", "title", "Title is empty.", "Add a 30-character title."))
    elif char_len(title) < 20:
        out.append(f("title.underused", "medium", "title", f"Title uses {char_len(title)}/30 characters.",
                     "Add your top keyword after the brand name."))

    for field, val in (("title", title), ("developer_name", dev)):
        if not val:
            continue
        if EMOJI_RE.search(val) or REPEATED_SPECIAL_RE.search(val):
            out.append(f(f"policy.{field}.emoji_special", "critical", field,
                         f"Emoji, emoticons or repeated special characters in {field}.",
                         "Google Play Metadata policy prohibits these in the title and developer name. Remove.",
                         EMOJI_RE.findall(val) + [m.group(0) for m in REPEATED_SPECIAL_RE.finditer(val)]))
        caps = all_caps_words(val, allow=brand)
        if caps:
            out.append(f(f"policy.{field}.all_caps", "high", field, f"ALL CAPS words in {field}.",
                         "Play policy disallows ALL CAPS unless it is part of the brand name. "
                         "Pass --brand to whitelist brand words.", caps))
        p = find_patterns(val, RANKING_PRICE_TERMS)
        if p:
            out.append(f(f"policy.{field}.performance_terms", "critical", field,
                         f"{field} contains store-performance, ranking, price or promotional terms.",
                         "Play Metadata policy: no text in the title, icon or developer name that indicates store "
                         "performance or ranking, price or promotional information ('#1', 'best', 'top', 'free', "
                         "'sale'). Remove them.", p))
        p2 = [x for x in find_patterns(val, PERFORMANCE_TERMS) if x not in p]
        if p2:
            out.append(f(f"policy.{field}.promo_cta_terms", "high", field,
                         f"{field} contains promo/CTA terms Play reviewers often reject ('new', 'no ads', "
                         "'download now', 'million downloads').",
                         "Enforcement is uneven but these put the listing at risk. Move them to the description "
                         "or promotional content.", p2))

    if not short:
        out.append(f("short_description.missing", "critical", "short_description",
                     "Short description is empty.", "Write an 80-character benefit statement with your top keywords."))
    else:
        if char_len(short) < 60:
            out.append(f("short_description.underused", "medium", "short_description",
                         f"Short description uses {char_len(short)}/80 characters.",
                         "It's indexed and is the hook above the fold. Use the space."))
        p = find_patterns(short, RANKING_PRICE_TERMS)
        if p:
            out.append(f("policy.short_description.performance_terms", "medium", "short_description",
                         "Short description contains ranking/price/promo claims.",
                         "Unverifiable claims ('best', '#1') violate the Metadata policy and erode trust; "
                         "use concrete benefits or attributed awards instead.", p))
        if EMOJI_RE.search(short) or REPEATED_SPECIAL_RE.search(short) or re.search(r"[!?]{2,}", short):
            out.append(f("short_description.special_chars", "medium", "short_description",
                         "Emoji or repeated punctuation in the short description.",
                         "Google's store listing best practices advise against emoji and repeated special "
                         "characters here. Use the 80 characters for keywords and a concrete benefit.",
                         EMOJI_RE.findall(short) + re.findall(r"[!?]{2,}", short)))

    if not desc:
        out.append(f("description.missing", "critical", "description", "Full description is empty.", "Write one."))
    else:
        if char_len(desc) < 2000:
            out.append(f("description.short", "medium", "description",
                         f"Full description is {char_len(desc)}/4000 characters.",
                         "The full description is indexed on Google Play. Cover every core feature and use "
                         "case naturally; aim for 2,500-4,000 characters."))
        toks = [t for t in tokenize(desc) if t not in STOPWORDS and len(t) > 2]
        total = max(len(tokenize(desc)), 1)
        c = Counter(singular(t) for t in toks)
        stuffed = [(w, n, round(100 * n / total, 1)) for w, n in c.most_common(10) if n / total > 0.05 and n >= 6]
        if stuffed:
            out.append(f("policy.description.keyword_stuffing", "high", "description",
                         "Possible keyword stuffing (a word above 5% of all words).",
                         "Google's Metadata policy prohibits excessive keyword repetition. Rewrite naturally; "
                         "2-3 natural mentions of a core phrase per 1,000 characters is plenty.", stuffed))
        if re.search(r"\b(keywords|tags|search terms)\s*:", desc, re.I) or \
                re.search(r"(\b[\w-]+\b\s*,\s*){8,}", desc):
            out.append(f("policy.description.keyword_list", "critical", "description",
                         "Description contains a keyword/tag list.",
                         "Lists of keywords are explicitly prohibited by the Metadata policy. Remove."))
        if re.search(r"[\"“][^\"”]{10,200}[\"”]\s*[-–—]\s*\w+", desc):
            out.append(f("policy.description.testimonials", "medium", "description",
                         "Possible user testimonials in description.",
                         "Unattributed or anonymous testimonials are prohibited. Attribute to a named "
                         "publication/award or remove."))
        if short and short.strip().lower() in desc.lower():
            out.append(f("description.repeats_short", "low", "description",
                         "Full description repeats the short description verbatim.",
                         "Google's best practices: don't repeat the short description. Use the opening lines for "
                         "new detail (who it's for, proof, key outcome)."))
        first = desc.strip().split("\n")[0]
        if char_len(first) < 40:
            out.append(f("description.weak_opening", "low", "description", "Weak opening line.",
                         "The first lines show under 'About this app'. Lead with the benefit."))
        p = find_patterns(desc, OTHER_PLATFORM_TERMS_ANDROID)
        if p:
            out.append(f("description.other_platforms", "low", "description",
                         "Mentions iOS/iPhone in the Play listing.",
                         "Not banned, but irrelevant to Play users. Remove unless needed.", p))
    _release_notes(l.get("whats_new") or "", out)
    _target_keyword_coverage(l, args, out, fields=("title", "short_description", "description"))
    if args.keywords:
        sd_words = {singular(w) for w in tokenize(short)}
        first_kw = args.keywords.split(",")[0].strip()
        if first_kw and not _phrase_present(first_kw, sd_words):
            out.append(f("short_description.primary_keyword_missing", "medium", "short_description",
                         f"Primary keyword '{first_kw}' is not in the short description.",
                         "Short description is the 2nd strongest indexed field on Play. Include it naturally."))
    return out


def score(findings: List[Dict]) -> int:
    pen = {"critical": 20, "high": 10, "medium": 4, "low": 1, "info": 0}
    return max(0, 100 - sum(pen[x["severity"]] for x in findings))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("listing")
    ap.add_argument("--platform", choices=["ios", "android"])
    ap.add_argument("--locale")
    ap.add_argument("--keywords", help="comma-separated target keyword phrases, highest priority first")
    ap.add_argument("--competitors", help="comma-separated competitor/trademark names to forbid")
    ap.add_argument("--brand", help="comma-separated brand words allowed in ALL CAPS")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    listings = load_listing(args.listing, args.platform, args.locale)
    if not listings:
        print("No listings found at", args.listing, file=sys.stderr)
        return 2
    results = []
    for l in listings:
        fn = lint_ios if l["platform"] == "ios" else lint_android
        findings = sorted(fn(l, args), key=lambda x: SEV_ORDER[x["severity"]])
        results.append({"platform": l["platform"], "locale": l.get("locale"), "score": score(findings),
                        "counts": dict(Counter(x["severity"] for x in findings)), "findings": findings})
    if args.json:
        emit(results)
    else:
        for r in results:
            print(f"\n== {r['platform']} {r['locale'] or ''}  score {r['score']}/100  {r['counts']}")
            for x in r["findings"]:
                print(f"  [{x['severity'].upper():8}] {x['id']}: {x['message']}")
                print(f"             fix: {x['fix']}")
                if x.get("evidence"):
                    print(f"             evidence: {x['evidence']}")
    worst = min((SEV_ORDER[x["severity"]] for r in results for x in r["findings"]), default=4)
    return 1 if worst == 0 else 0


if __name__ == "__main__":
    sys.exit(main())

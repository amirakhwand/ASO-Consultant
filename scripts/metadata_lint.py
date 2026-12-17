#!/usr/bin/env python3
"""Lint App Store / Google Play metadata against platform limits, policy and
ASO best practice.

Usage:
  metadata_lint.py LISTING [--platform ios|android] [--locale en-US]
                   [--keywords "habit tracker,daily planner"] [--competitors "Notion,Todoist"]
                   [--brand "Acme"] [--json]
                   [--role primary|overflow] [--kind listing|event|cpp|promo-content]
                   [--extra-keywords "focus,timer"] [--extra-listing other.json]
                   [--has-subscriptions]

--role overflow lints a secondary localization that only exists to add
keyword-field words to a storefront (e.g. es-MX or vi on the US store): only
the keyword field, its overlap with that locale's name/subtitle (and with
--extra-listing fields), and target-phrase completeness are checked.
--extra-keywords / --extra-listing add other indexed text in the same
storefront (overflow keyword fields, the primary locale) to the target
coverage union. --kind event|cpp|promo-content lints an in-app event, a
custom product page or Play promotional content instead of a full listing.
--has-subscriptions checks the iOS description for auto-renew disclosure
(Guideline 3.1.2).

A listing built from public store data (`_source: "store"`) or with no
`keywords` key gets an info finding instead of `keywords.missing`: the iOS
keyword field is never public. `promotional_text.missing` is only reported
when the listing has a `promotional_text` key (empty string).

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
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import (  # noqa: E402
    ANDROID_LIMITS, EMOJI_RE, GENERIC_RELEASE_NOTES, IOS_LIMITS, IOS_WASTED_WORDS,
    OTHER_PLATFORM_TERMS_ANDROID, OTHER_PLATFORM_TERMS_IOS, PERFORMANCE_TERMS, RANKING_PRICE_TERMS,
    REPEATED_SPECIAL_RE, STOPWORDS, all_caps_words, byte_len, char_len, emit,
    find_patterns, fold, load_listing, singular, tokenize,
)

SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def f(fid, sev, field, msg, fix, evidence=None):
    return {"id": fid, "severity": sev, "field": field, "message": msg, "fix": fix,
            "evidence": evidence}


def _opt(args, name, default=None):
    """Read an optional CLI attribute (callers may pass a bare SimpleNamespace)."""
    v = getattr(args, name, default)
    return default if v is None else v


# Scripts where diacritic stripping would change the letter (kana dakuten, Hangul jamo).
_NO_FOLD_RE = re.compile(r"[\u1100-\u11ff\u3040-\u30ff\u3130-\u318f\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff]")
_CJK_RE = _NO_FOLD_RE


def _fold(text: str) -> str:
    """aso_common.fold() for Latin/Greek/Cyrillic; CJK, kana and Hangul are kept as-is."""
    text = unicodedata.normalize("NFC", text or "")
    return "".join(ch if _NO_FOLD_RE.match(ch) else fold(ch) for ch in text)


def _is_en(locale) -> bool:
    """English plural stemming applies to en-* locales (and to listings without a locale)."""
    return not locale or str(locale).lower().startswith("en")


def _norm(word: str, en: bool = True) -> str:
    return singular(word) if en else word


def _words(text: str, en: bool = True) -> set:
    return {_norm(w, en) for w in tokenize(_fold(text))}


def _phrase_present(phrase: str, words: set, en: bool = True) -> bool:
    toks = [_norm(t, en) for t in tokenize(_fold(phrase)) if t not in STOPWORDS]
    return bool(toks) and all(t in words for t in toks)


PRICE_RE = re.compile(r"[$\u20ac\u00a3\u00a5]\s?\d|\d(?:[.,]\d+)?\s?[$\u20ac\u00a3\u00a5]")
USER_COUNT_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s?(?:[MK]\+?|million\+?|k\+|thousand\+?)\s+(?:[a-z]+\s+){0,2}?"
    r"(?:users|downloads|people|customers|members|players|installs)\b", re.I)
MEDICAL_VERB_RE = re.compile(r"\b(diagnos\w*|treat(?:s|ed|ing|ment|ments)?|cur(?:e|es|ed|ing)|heal(?:s|ing)?|"
                             r"measur\w*|prevent(?:s|ion)?|therap(?:y|eutic))\b", re.I)
HEALTH_TERM_RE = re.compile(r"\b(adhd|anxiety|depression|stress|insomnia|disease|disorder|diabetes|"
                            r"blood pressure|heart rate|hypertension|ptsd|ocd|autism|dementia|illness|"
                            r"symptoms?|medical|mental health|panic|addiction|obesity)\b", re.I)
SUBSCRIPTION_RE = re.compile(r"renew|subscri|suscrip|renova|rinnov|abonnement|\babo\b|assinatura|"
                             r"\uad6c\ub3c5|\uac31\uc2e0|\u81ea\u52d5|\u66f4\u65b0|\u8ba2\u9605|\u8a02\u95b1|"
                             r"\u30b5\u30d6\u30b9\u30af", re.I)


def _promo_checks(field: str, text: str, brand, out: List[Dict], label: str = None) -> None:
    """Ranking/price claims, hard-coded prices and ALL CAPS in promotional copy (medium)."""
    if not text:
        return
    label = label or field
    hits = find_patterns(text, RANKING_PRICE_TERMS)
    hits += [m.group(0) for m in PRICE_RE.finditer(text) if not any(m.group(0) in h or h in m.group(0)
                                                                     for h in hits)]
    if hits:
        out.append(f(f"policy.{field}.pricing_or_claims", "medium", field,
                     f"{label} contains ranking claims or hard-coded prices.",
                     "Unattributed claims ('#1', 'best') are unverifiable (Guideline 2.3.7 / Play Metadata policy), "
                     "and a hard-coded price is wrong in other storefronts and goes stale. Describe the offer or "
                     "attribute the award instead.", hits))
    caps = all_caps_words(text, allow=brand)
    if caps:
        out.append(f(f"{field}.all_caps", "medium", field, f"ALL CAPS words in {label}.",
                     "Shouting reads as spam and Play policy disallows it outside brand names. Use sentence case "
                     "(pass --brand to whitelist brand words).", caps))


def _claim_heuristics(desc: str, out: List[Dict], field: str = "description") -> None:
    if not desc:
        return
    counts = [m.group(0) for m in USER_COUNT_RE.finditer(desc)]
    if counts:
        out.append(f(f"{field}.unverified_user_count", "medium", field,
                     "User/download-count claim in the copy.",
                     "Substantiate it (analytics you can show App Review / Google) and keep it current, or "
                     "remove it. Inflated or stale counts are misleading metadata (Guideline 2.3.1, Play "
                     "Metadata policy).", counts[:5]))
    med = []
    for sent in re.split(r"(?<=[.!?])\s+|\n+", desc):
        if MEDICAL_VERB_RE.search(sent) and HEALTH_TERM_RE.search(sent):
            med.append(sent.strip()[:160])
    if med:
        out.append(f(f"{field}.medical_claims", "low", field,
                     "Wording that may read as a medical claim (diagnose/treat/cure/measure near a health term).",
                     "Apps that claim to diagnose, treat or measure health conditions get extra scrutiny "
                     "(Guideline 1.4.1; Play Health apps policy). Phrase it as support/tracking, or back the "
                     "claim with regulatory clearance.", med[:3]))


def _iap_checks(l: Dict, out: List[Dict]) -> None:
    iaps = l.get("in_app_purchases") or l.get("iaps") or []
    if not isinstance(iaps, list):
        return
    long_names, long_desc = [], []
    for item in iaps:
        if isinstance(item, str):
            name, desc = item, ""
        elif isinstance(item, dict):
            name = item.get("display_name") or item.get("name") or ""
            desc = item.get("description") or ""
        else:
            continue
        if char_len(name) > IOS_LIMITS["iap_display_name"]:
            long_names.append(name)
        if char_len(desc) > IOS_LIMITS["iap_description"]:
            long_desc.append(desc)
    if long_names:
        out.append(f("iap_display_name.too_long", "critical", "in_app_purchases",
                     f"In-app purchase display name longer than {IOS_LIMITS['iap_display_name']} characters.",
                     "App Store Connect limits IAP display names to 30 characters. Shorten; promoted IAP names "
                     "are indexed, so keep a keyword in them.", long_names))
    if long_desc:
        out.append(f("iap_description.too_long", "critical", "in_app_purchases",
                     f"In-app purchase description longer than {IOS_LIMITS['iap_description']} characters.",
                     "Shorten to 45 characters or fewer.", long_desc))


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


def _keywords_hidden(l: Dict) -> bool:
    """True when the keyword field is unknown (public store data, or no key at all), not empty."""
    kw = l.get("keywords")
    if kw:
        return False
    return ("keywords" not in l or kw is None or l.get("_source") == "store"
            or "keywords" in (l.get("_unavailable") or []))


def _extra_text(args) -> str:
    """Other indexed text in the same storefront (--extra-keywords, --extra-listing)."""
    parts = [_opt(args, "extra_keywords", "") or ""]
    for el in _opt(args, "extra_listings", []) or []:
        parts += [el.get(k) or "" for k in ("title", "subtitle", "keywords", "short_description")
                  if isinstance(el.get(k), str)]
    return " ".join(parts)


def lint_ios(l: Dict, args) -> List[Dict]:
    out: List[Dict] = []
    role = _opt(args, "role") or l.get("_role") or "primary"
    overflow = role == "overflow"
    if overflow:
        lint_common({"platform": "ios", "keywords": l.get("keywords")}, {"keywords": IOS_LIMITS["keywords"]}, out)
    else:
        lint_common(l, IOS_LIMITS, out)
    en = _is_en(l.get("locale") or _opt(args, "locale"))
    brand = [b.strip() for b in (_opt(args, "brand", "") or "").split(",") if b.strip()]
    title = l.get("title") or ""
    subtitle = l.get("subtitle") or ""
    keywords = l.get("keywords") or ""
    promo = l.get("promotional_text") or ""
    desc = l.get("description") or ""
    notes = l.get("whats_new") or ""
    dev = l.get("developer_name") or ""
    kw_hidden = _keywords_hidden(l)

    if not overflow:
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
    if not keywords and kw_hidden:
        out.append(f("keywords.not_visible", "info", "keywords",
                     "Keyword field not publicly visible (listing built from store data or without a "
                     "'keywords' key).",
                     "Verify the keyword field in App Store Connect (or fastlane keywords.txt) and lint that.",
                     {"source": l.get("_source")}))
    elif not keywords:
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
        # CJK/Hangul words are often 1-2 characters and still meaningful; >=4 UTF-8 bytes is not "tiny".
        short_terms = [t for t in terms if len(t) < 3 and not _CJK_RE.search(t) and byte_len(t) < 4]
        if short_terms:
            out.append(f("keywords.too_short", "low", "keywords",
                         "Keywords of 1-2 characters.",
                         "Very short Latin-script terms rarely match real searches and may be dropped or combine "
                         "with unrelated words. Keep them only if users actually search for them (e.g. '3d', "
                         "'ar'); otherwise use the bytes for a longer term.",
                         short_terms))
        multi = [t for t in terms if " " in t]
        if multi:
            out.append(f("keywords.phrases", "low", "keywords",
                         f"{len(multi)} multi-word phrases in keyword field.",
                         "Apple combines individual words across name, subtitle and keywords, so phrases "
                         "usually waste bytes. Split into single words unless word order matters.",
                         multi[:10]))
        kw_words = [w for t in terms for w in tokenize(t)]
        counts = Counter(_norm(_fold(w), en) for w in kw_words)
        dups = sorted(w for w, c in counts.items() if c > 1)
        if dups:
            out.append(f("keywords.duplicates", "high", "keywords",
                         "Words repeated inside the keyword field" + (" (incl. singular/plural pairs)." if en
                                                                      else "."),
                         "Each word only needs to appear once; Apple handles most plurals. Remove repeats.",
                         dups))
        ts_words = _words(title + " " + subtitle, en)
        overlap = sorted({w for w in kw_words if _norm(_fold(w), en) in ts_words})
        if overlap:
            out.append(f("keywords.overlap_title_subtitle", "high", "keywords",
                         "Keyword field repeats words already in the name or subtitle.",
                         "Words in the name/subtitle are already indexed. Remove them and reuse the bytes.",
                         overlap))
        extra = _extra_text(args)
        if extra:
            ex_words = _words(extra, en)
            ex_overlap = sorted({w for w in kw_words if _norm(_fold(w), en) in ex_words} - set(overlap))
            if ex_overlap:
                out.append(f("keywords.overlap_other_locale", "medium", "keywords",
                              "Keyword field repeats words already indexed for this storefront by another "
                              "localization (--extra-keywords / --extra-listing).",
                              "Words indexed in one localization of a storefront don't need repeating in "
                              "another. Reuse the bytes for new words.", ex_overlap))
        wasted = sorted({w for w in kw_words if w in IOS_WASTED_WORDS})
        if wasted:
            out.append(f("keywords.wasted_words", "medium", "keywords",
                         "Keyword field contains words Apple ignores or indexes already "
                         "('app', category names, stop words, 'free', 'iphone').",
                         "Remove them.", wasted))
        dev_words = _words(dev, en) - STOPWORDS
        dev_overlap = sorted({w for w in kw_words if _norm(_fold(w), en) in dev_words})
        if dev_overlap:
            out.append(f("keywords.developer_name", "medium", "keywords",
                         "Keyword field repeats the developer/company name, which is already indexed.",
                         "Remove it.", dev_overlap))

    # --- competitor / trademark / pricing terms ------------------------
    comp = [c.strip() for c in (_opt(args, "competitors", "") or "").split(",") if c.strip()]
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
        rep = sorted(_words(title, en) & _words(subtitle, en) - STOPWORDS)
        if rep:
            out.append(f("subtitle.repeats_title", "medium", "subtitle",
                         "Subtitle repeats words from the app name.",
                         "Repeating a word doesn't add ranking weight on iOS. Use new keywords instead.", rep))

    if overflow:
        _target_keyword_coverage(l, args, out, fields=("title", "subtitle", "keywords"), check_title=False)
        return out

    # --- non-indexed but conversion fields --------------------------------
    promo_known = ("promotional_text" in l and l.get("promotional_text") is not None
                   and "promotional_text" not in (l.get("_unavailable") or []))
    if promo_known and not promo.strip():
        out.append(f("promotional_text.missing", "medium", "promotional_text",
                     "Promotional text is empty.",
                     "It's the first text on the product page and can change anytime without review. "
                     "Use it for a timely hook: a new feature, event, award or offer (≤170 chars)."))
    _promo_checks("promotional_text", promo, brand, out, "Promotional text")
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
        _claim_heuristics(desc, out)
    else:
        out.append(f("description.missing", "critical", "description", "Description is empty.", "Write one."))
    _claim_heuristics(promo, out, "promotional_text")
    if _opt(args, "has_subscriptions", False) and not SUBSCRIPTION_RE.search(desc):
        out.append(f("description.subscription_disclosure", "medium", "description",
                     "App sells auto-renewing subscriptions but the description never mentions "
                     "subscription/renewal terms.",
                     "Guideline 3.1.2: state what the subscription includes, its length and that it renews "
                     "automatically unless cancelled, and link Terms (EULA) and Privacy Policy in the description "
                     "or the EULA field."))

    _iap_checks(l, out)
    _release_notes(notes, out)
    _target_keyword_coverage(l, args, out, fields=("title", "subtitle", "keywords"),
                             keywords_hidden=kw_hidden)
    return out


def lint_kind(l: Dict, args, kind: str) -> List[Dict]:
    """In-app event, custom product page or Play promotional content (no full-listing checks)."""
    out: List[Dict] = []
    brand = [b.strip() for b in (_opt(args, "brand", "") or "").split(",") if b.strip()]
    if kind == "event":
        aliases = {"event_name": ("event_name", "title"),
                   "event_short_description": ("event_short_description", "short_description"),
                   "event_long_description": ("event_long_description", "long_description", "description")}
        vals = {k: next((l.get(a) for a in al if isinstance(l.get(a), str)), None) for k, al in aliases.items()}
        limits = {k: IOS_LIMITS[k] for k in aliases}
        if not vals["event_name"]:
            out.append(f("event_name.missing", "critical", "event_name", "Event name is empty.",
                         "Add an event name (≤30 characters). It is indexed for search."))
        other = OTHER_PLATFORM_TERMS_IOS
    elif kind == "cpp":
        vals = {"promotional_text": l.get("promotional_text"), "keywords": l.get("keywords")}
        limits = {"promotional_text": IOS_LIMITS["promotional_text"], "keywords": IOS_LIMITS["keywords"]}
        other = OTHER_PLATFORM_TERMS_IOS
    else:  # promo-content (Google Play)
        vals = {"promo_content_title": next((l.get(a) for a in ("promo_content_title", "title")
                                             if isinstance(l.get(a), str)), None)}
        limits = {"promo_content_title": ANDROID_LIMITS["promo_content_title"]}
        other = OTHER_PLATFORM_TERMS_ANDROID
    for field, val in vals.items():
        if not isinstance(val, str):
            continue
        n = byte_len(val) if field == "keywords" else char_len(val)
        lim = limits[field]
        if n > lim:
            unit = "bytes" if field == "keywords" else "characters"
            out.append(f(f"{field}.too_long", "critical", field, f"{field} is {n} {unit}; limit is {lim}.",
                         f"Cut to {lim} {unit} or fewer.", {"length": n, "limit": lim}))
        if field == "keywords":
            continue
        if kind != "promo-content":  # Play promotional content is a promotion by design
            _promo_checks(field, val, brand, out)
        else:
            caps = all_caps_words(val, allow=brand)
            if caps:
                out.append(f(f"{field}.all_caps", "medium", field, f"ALL CAPS words in {field}.",
                             "Use sentence case (pass --brand to whitelist brand words).", caps))
        if EMOJI_RE.search(val):
            out.append(f(f"{field}.emoji", "low", field, f"Emoji in {field}.",
                         "Emoji are not indexed and often rejected in names. Remove.", EMOJI_RE.findall(val)))
        p = find_patterns(val, other)
        if p:
            out.append(f(f"policy.{field}.other_platforms", "critical", field, "Mentions another mobile platform.",
                         "Don't reference other mobile platforms in store metadata. Remove.", p))
        _claim_heuristics(val, out, field)
    return out


def _release_notes(notes: str, out: List[Dict]) -> None:
    if not notes:
        return
    if find_patterns(notes, GENERIC_RELEASE_NOTES) and char_len(notes) < 120:
        out.append(f("whats_new.generic", "low", "whats_new",
                     "Release notes are generic ('bug fixes and improvements').",
                     "Name the user-visible change and its benefit. Returning users and reviewers read this; "
                     "it signals an actively maintained app.", notes[:120]))


def _target_keyword_coverage(l: Dict, args, out: List[Dict], fields, check_title: bool = True,
                             keywords_hidden: bool = False) -> None:
    targets = [k.strip() for k in (_opt(args, "keywords", "") or "").split(",") if k.strip()]
    if not targets:
        return
    en = _is_en(l.get("locale") or _opt(args, "locale"))
    text = " ".join(l.get(fld) or "" for fld in fields if isinstance(l.get(fld), str))
    words = _words(text + " " + _extra_text(args), en)
    missing = [t for t in targets if not _phrase_present(t, words, en)]
    if missing:
        sev, note = "high", ""
        if keywords_hidden:
            sev = "medium"
            note = " The keyword field is not visible here, so some may be covered there."
        out.append(f("keywords.targets_not_covered", sev, ",".join(fields),
                     f"{len(missing)}/{len(targets)} target keywords are not fully covered by indexed fields."
                     + note,
                     "Every word of a target phrase must appear somewhere in the indexed fields for the app "
                     "to rank for it. Add the missing words (highest priority in the title).", missing))
    if not check_title:
        return
    title_words = _words(l.get("title") or "", en)
    if targets and not _phrase_present(targets[0], title_words, en):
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
    brand = [b.strip() for b in (_opt(args, "brand", "") or "").split(",") if b.strip()]
    en = _is_en(l.get("locale") or _opt(args, "locale"))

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
        _claim_heuristics(desc, out)
    _claim_heuristics(short, out, "short_description")
    _release_notes(l.get("whats_new") or "", out)
    _target_keyword_coverage(l, args, out, fields=("title", "short_description", "description"))
    if _opt(args, "keywords"):
        sd_words = _words(short, en)
        first_kw = _opt(args, "keywords").split(",")[0].strip()
        if first_kw and not _phrase_present(first_kw, sd_words, en):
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
    ap.add_argument("--role", choices=["primary", "overflow"],
                    help="overflow: a secondary localization used only for extra keyword-field words; checks "
                         "keyword bytes, overlap and phrase completeness only")
    ap.add_argument("--kind", choices=["listing", "event", "cpp", "promo-content"], default=None,
                    help="what LISTING describes: a full listing (default), an iOS in-app event "
                         "(event_name/event_short_description/event_long_description), a custom product page "
                         "(promotional_text, keywords) or Play promotional content (promo_content_title)")
    ap.add_argument("--extra-keywords", help="other indexed text in the same storefront (e.g. the overflow "
                                             "locale's keyword field) to include in target coverage")
    ap.add_argument("--extra-listing", action="append", default=[], metavar="PATH",
                    help="another listing for the same storefront (repeatable); its title/subtitle/keywords "
                         "join the coverage union and the cross-locale overlap check")
    ap.add_argument("--has-subscriptions", action="store_true",
                    help="the app sells auto-renewing subscriptions (iOS: check 3.1.2 disclosure wording)")
    args = ap.parse_args(argv)

    listings = load_listing(args.listing, args.platform, args.locale)
    if not listings:
        print("No listings found at", args.listing, file=sys.stderr)
        return 2
    args.extra_listings = [x for pth in args.extra_listing for x in load_listing(pth)]
    results = []
    for l in listings:
        kind = args.kind or l.get("_kind") or "listing"
        if kind != "listing":
            findings = lint_kind(l, args, kind)
        else:
            fn = lint_ios if l["platform"] == "ios" else lint_android
            findings = fn(l, args)
        findings = sorted(findings, key=lambda x: SEV_ORDER[x["severity"]])
        results.append({"platform": l["platform"], "locale": l.get("locale"), "score": score(findings),
                        "counts": dict(Counter(x["severity"] for x in findings)), "findings": findings})
        if kind != "listing" or (args.role or l.get("_role")) == "overflow":
            results[-1]["kind"] = kind
            results[-1]["role"] = args.role or l.get("_role") or "primary"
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

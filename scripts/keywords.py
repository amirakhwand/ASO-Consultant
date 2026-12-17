#!/usr/bin/env python3
"""Keyword toolkit for ASO.

Subcommands
-----------
pack      Build the optimal iOS 100-byte keyword field from a ranked candidate
          list, skipping words already indexed in the name/subtitle. Overflow
          can be packed into extra locale keyword fields that the same
          storefront also indexes (e.g. US also reads vi, ar-SA, ko, ...).
coverage  For each target phrase, show which indexed fields cover it and
          whether the app can rank for it at all.
density   Keyword frequency / density in a text (Google Play full description).
extract   Mine n-grams from competitor listings (JSON from store_fetch.py) to
          find keyword gaps: terms many competitors use that you don't.
combos    List the search phrases an iOS listing can match by combining its
          indexed words (useful to sanity-check keyword field choices).
score     Rank candidate keywords by relevance x popularity / difficulty from a
          CSV (keyword,popularity,difficulty,relevance,source[,current_rank]) —
          works with numbers exported from Apple Search Ads, Play Console or any
          ASO tool. Buckets: exclude (relevance<=2), defend (ranks #1-3),
          quick-win, head-term, long-tail.
estimate  (network, iOS) Rough popularity/difficulty/current-rank estimates from
          autocomplete position + top-10 ratings; writes the score CSV schema.

Examples
--------
  keywords.py pack --title "Habitly: Habit Tracker" --subtitle "Daily Routine & Goal Planner" \
      --candidates candidates.txt --locales 2 --category "Health & Fitness,Productivity" \
      --exclude-locales es-MX
  keywords.py coverage --listing listing.json --targets "habit tracker,goal planner,streak app" \
      --ranks raw/ranks-us.json
  keywords.py density --file full_description.txt --targets "habit tracker,routine"
  keywords.py extract --competitors comps.json --mine listing.json --top 40 --exclude-id 1438388363
  keywords.py score --csv proposals/keywords-scored.csv
  keywords.py estimate --terms "habit tracker,routine planner" --app 1438388363 --out-csv est.csv
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import (  # noqa: E402
    INDEXED_FIELDS, IOS_WASTED_WORDS, STOPWORDS, byte_len, char_len, emit, fold, load_listing,
    IOS_STOREFRONT_LANGS, singular, tokenize, web_to_asc_locale,
)


# ---------------------------------------------------------------------------
def read_candidates(path_or_csv: str) -> List[Tuple[str, float]]:
    """Read candidates: a file (one per line, optional ',score'), or an inline
    comma-separated string. Order = priority when no score is given. A line may be a
    phrase ("focus timer"); pack keeps a phrase's words together in one field."""
    p = Path(path_or_csv)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else path_or_csv.split(",")
    out: List[Tuple[str, float]] = []
    n = len(lines)
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if p.exists() and "," in line:
            term, _, sc = line.rpartition(",")
            try:
                out.append((term.strip(), float(sc)))
                continue
            except ValueError:
                pass
        out.append((line, float(n - i)))
    return out


# Additional localizations each App Store storefront indexes (references/localization.md §1).
# Overflow keyword fields go into one of these; the tool never picks one for you, because the
# right slot depends on which localizations the app already serves as real listings.
def _storefront_locales() -> Dict[str, tuple]:
    """storefront -> (default ASC locale, [additional ASC locales]), derived from
    aso_common.IOS_STOREFRONT_LANGS so there is one table to maintain."""
    out = {}
    for cc, langs in IOS_STOREFRONT_LANGS.items():
        locs = [web_to_asc_locale(l) for l in langs]
        out[cc] = (locs[0], locs[1:])
    return out


STOREFRONT_LOCALES = _storefront_locales()

_KEEP_PLURAL_SUFFIXES = ("ics", "etes", "ous", "ss")


def _content_words(term: str) -> List[str]:
    return [w for w in tokenize(term)
            if w not in STOPWORDS and w not in IOS_WASTED_WORDS and len(w) >= 2 and "." not in w]


def category_words(categories) -> set:
    """Words of the app's store categories ('Health & Fitness' -> health, fitness): already indexed."""
    out = set()
    for c in categories or []:
        for w in tokenize(str(c)):
            if w not in STOPWORDS and len(w) > 1:
                out.add(singular(w))
    return out


def pack(title: str, subtitle: str, candidates: List[Tuple[str, float]], limit: int = 100,
         locales: int = 1, developer: str = "", categories=None, keep_plurals: bool = False,
         primary_locale: str = None, storefront: str = "us", exclude_locales=None) -> Dict:
    """Pack candidate words/phrases into keyword fields.

    Field 1 is the primary locale: its words combine with the name/subtitle. Fields 2+ are
    overflow fields for additional localizations the storefront indexes. Words do not combine
    across locales, so a phrase is only placed in a field that can hold *all* its missing words;
    in an overflow field that includes head words already in the primary name (e.g. 'habit').
    """
    title_words = {singular(w) for w in tokenize(f"{title} {subtitle}")} - STOPWORDS
    dev_words = {singular(w) for w in tokenize(developer)} - STOPWORDS
    cat_words = category_words(categories)
    global_indexed = dev_words | cat_words          # indexed in every locale
    indexed = title_words | global_indexed          # indexed in the primary locale

    # surface forms: identity = singular key; output = shortest form (singular unless risky)
    surfaces: Dict[str, str] = {}
    supplied: Dict[str, set] = defaultdict(set)
    dropped = {"indexed": set(), "category": set(), "stop_or_wasted": set()}
    units: Dict[frozenset, Dict] = {}
    for term, sc in candidates:
        for w in tokenize(term):
            if w in STOPWORDS or w in IOS_WASTED_WORDS or len(w) < 2:
                dropped["stop_or_wasted"].add(w)
        keys: List[str] = []
        for w in _content_words(term):
            key = singular(w)
            if key in cat_words and key not in title_words:
                dropped["category"].add(w)
            options = [w]
            if not keep_plurals and key != w and not w.endswith(_KEEP_PLURAL_SUFFIXES):
                options.append(key)
            best = min(options, key=lambda x: (byte_len(x), x != key))
            if key not in surfaces or byte_len(best) < byte_len(surfaces[key]):
                surfaces[key] = best
            supplied[key].add(w)
            if key not in keys:
                keys.append(key)
        if not keys:
            continue
        fk = frozenset(keys)
        u = units.get(fk)
        if u is None or sc > u["score"]:
            units[fk] = {"term": term, "keys": keys, "score": sc}
    surface_changes = {w: surfaces[k] for k, ws in supplied.items() for w in sorted(ws) if w != surfaces[k]}
    for key in surfaces:
        if key in title_words or key in dev_words:
            dropped["indexed"].add(surfaces[key])

    n_fields = max(1, locales)
    fields: List[List[str]] = [[] for _ in range(n_fields)]  # lists of keys
    used = [0] * n_fields

    def needed(keys: List[str], i: int) -> List[str]:
        have = set(fields[i]) | (indexed if i == 0 else global_indexed)
        return [k for k in keys if k not in have]

    def cost(need: List[str], i: int) -> int:
        if not need:
            return 0
        return sum(byte_len(surfaces[k]) for k in need) + len(need) - (0 if fields[i] else 1)

    def place(keys: List[str]) -> bool:
        for i in range(n_fields):
            need = needed(keys, i)
            if used[i] + cost(need, i) <= limit:
                used[i] += cost(need, i)
                fields[i].extend(need)
                return True
        return False

    def complete_somewhere(keys: List[str]) -> bool:
        return any(not needed(keys, i) for i in range(n_fields))

    ordered = sorted(units.values(), key=lambda u: (-u["score"], cost(needed(u["keys"], 0), 0)))
    skipped = [u for u in ordered if not complete_somewhere(u["keys"]) and not place(u["keys"])]
    # second pass: earlier placements may have made skipped phrases cheaper (shared words);
    # retry the cheapest first until nothing more fits
    changed = True
    while changed and skipped:
        changed = False
        skipped.sort(key=lambda u: min(cost(needed(u["keys"], i), i) for i in range(n_fields)))
        for u in list(skipped):
            if complete_somewhere(u["keys"]) or place(u["keys"]):
                skipped.remove(u)
                changed = True
    # third pass: single words of phrases that could not be completed, shortest first
    loose = []
    for u in skipped:
        for k in u["keys"]:
            if k not in loose and not any(k in f for f in fields) and k not in indexed:
                loose.append(k)
    for k in sorted(loose, key=lambda k: byte_len(surfaces[k])):
        place([k])

    def completes(i: int) -> List[str]:
        out = []
        for u in units.values():
            if len(u["keys"]) < 2 or not (set(u["keys"]) & set(fields[i])):
                continue
            if not needed(u["keys"], i):
                out.append(u["term"])
        return out

    placed = set().union(*map(set, fields))
    exclude = set(exclude_locales or [])
    sf_key = (storefront or "us").lower()
    if sf_key not in STOREFRONT_LOCALES:
        print(f"warning: storefront {storefront!r} is not in the localization table; no overflow "
              "candidate_locales (check references/localization.md §1)", file=sys.stderr)
    sf_default, sf_extra = STOREFRONT_LOCALES.get(sf_key, (None, []))
    primary = primary_locale or sf_default
    out_fields = []
    for i, fl in enumerate(fields):
        f = {"field": i + 1, "role": "primary" if i == 0 else "overflow",
             "locale": primary if i == 0 else None,
             "keywords": ",".join(surfaces[k] for k in fl), "bytes": used[i], "words": len(fl),
             "completes_phrases": completes(i)}
        if i:
            f["candidate_locales"] = [l for l in sf_extra if l not in exclude and l != primary]
        out_fields.append(f)
    result = {
        "indexed_in_title_subtitle": sorted(indexed - STOPWORDS),
        "phrases_in_title_subtitle": [u["term"] for u in units.values() if len(u["keys"]) > 1
                                      and all(k in indexed for k in u["keys"])],
        "fields": out_fields,
        "not_placed": [surfaces[k] for u in skipped for k in u["keys"]
                       if k not in placed and k not in indexed],
        "phrases_not_completed": [u["term"] for u in skipped if len(u["keys"]) > 1],
        "dropped": {k: sorted(v) for k, v in dropped.items() if v},
        "surface_changes": surface_changes,
        "notes": [
            "Words are single, comma-separated, no spaces.",
            ("Plurals collapsed to the shorter singular form (Apple matches singular/plural)."
             if not keep_plurals else "Shortest supplied surface form kept (--keep-plurals)."),
            "Words already in the name, subtitle or developer name were removed (already indexed).",
        ],
    }
    result["not_placed"] = list(dict.fromkeys(result["not_placed"]))
    if cat_words:
        result["notes"].append("Category words (%s) dropped: the app's store category is indexed."
                               % ", ".join(sorted(cat_words)))
    if n_fields > 1:
        result["notes"].append(
            "Fields 2+ are overflow fields for an additional localization the storefront indexes; "
            "locale is null on purpose. Pick one from candidate_locales that the app does NOT serve "
            "as a real listing (check `store_fetch.py ios-locales` / the live page), and never put "
            "English overflow into a live market's locale (e.g. es-MX if you sell in Mexico). "
            "Phrases are kept whole per field because words don't combine across locales.")
    return result


def load_ranks(paths, app_id=None) -> Dict[str, int]:
    """Read rank files: store_fetch.py rank output ([{term, rank}]), {"results": [...]},
    {term: rank}, or {app_id: {term: rank}}. Returns folded term -> best (lowest) rank."""
    out: Dict[str, int] = {}

    def add(term, r):
        if term is None or r in (None, ""):
            return
        try:
            r = int(r)
        except (TypeError, ValueError):
            return
        k = " ".join(fold(str(term)).split())
        if k not in out or r < out[k]:
            out[k] = r

    for path in paths or []:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(data, dict) and "results" in data:
            data = data["results"]
        if isinstance(data, list):
            for row in data:
                if isinstance(row, dict):
                    add(row.get("term") or row.get("keyword"), row.get("rank"))
        elif isinstance(data, dict):
            if data and all(isinstance(v, dict) for v in data.values()):
                if app_id is not None and str(app_id) in data:
                    data = data[str(app_id)]
                elif len(data) == 1:
                    data = next(iter(data.values()))
                else:
                    print(f"warning: {path} is keyed by app id; pass --app-id (or a listing with 'id')",
                          file=sys.stderr)
                    continue
            for term, r in data.items():
                add(term, r)
    return out


UNKNOWN_LABEL = "UNKNOWN (not in title/subtitle; keyword field not provided)"


def coverage(listing: Dict, targets: List[str], ranks: Dict[str, int] = None,
             indexed_rank: int = 50) -> List[Dict]:
    plat = listing.get("platform", "ios")
    fields = [f for f in INDEXED_FIELDS[plat] if listing.get(f)]
    words_by_field = {f: {singular(w) for w in tokenize(listing.get(f) or "")} for f in fields}
    all_words = set().union(*words_by_field.values()) if words_by_field else set()
    keywords_known = plat != "ios" or listing.get("keywords") is not None
    ranks = ranks or {}
    rows = []
    for t in targets:
        toks = [singular(w) for w in tokenize(t) if w not in STOPWORDS]
        missing = [w for w in toks if w not in all_words]
        where = {w: [f for f in fields if w in words_by_field[f]] for w in toks}
        exact_in = [f for f in fields if t.lower() in (listing.get(f) or "").lower()]
        rank = ranks.get(" ".join(fold(t).split()))
        if not missing:
            status, rankable = "OK", True
        elif not keywords_known:
            status, rankable = "UNKNOWN", None
        else:
            status, rankable = "MISSING", False
        if rank is not None and rank <= indexed_rank and status != "OK":
            status, rankable = "INDEXED", True
        row = {
            "target": t,
            "status": status,
            "rankable": rankable,
            "missing_words": missing,
            "word_locations": where,
            "exact_phrase_in": exact_in,
            "in_title": all(w in words_by_field.get("title", set()) for w in toks) if toks else False,
        }
        if rank is not None or ranks:
            row["current_rank"] = rank
        if status == "UNKNOWN":
            row["note"] = UNKNOWN_LABEL
        elif status == "INDEXED":
            row["note"] = f"indexed (ranks #{rank})" + (
                "; words not in the fields you provided, so the hidden keyword field or another "
                "indexed source covers them" if missing else "")
        rows.append(row)
    return rows


def density(text: str, targets: List[str]) -> Dict:
    toks = tokenize(text)
    total = max(len(toks), 1)
    stoks = [singular(t) for t in toks]
    rows = []
    for t in targets:
        ph = [singular(w) for w in tokenize(t)]
        phrase = " ".join(ph)
        k = len(ph)
        n = sum(1 for i in range(len(stoks) - k + 1) if k and stoks[i:i + k] == ph)
        rows.append({"target": t, "count": n, "per_1000_chars": round(1000 * n / max(char_len(text), 1), 2),
                     "density_pct": round(100 * n * max(len(phrase.split()), 1) / total, 2)})
    content = [singular(t) for t in toks if t not in STOPWORDS and len(t) > 2]
    uni = Counter(content).most_common(25)
    bi = Counter(" ".join(p) for p in zip(toks, toks[1:])
                 if p[0] not in STOPWORDS and p[1] not in STOPWORDS).most_common(15)
    return {"chars": char_len(text), "words": total, "targets": rows,
            "top_terms": [{"term": w, "count": c, "pct": round(100 * c / total, 2)} for w, c in uni],
            "top_bigrams": [{"term": w, "count": c} for w, c in bi]}


def ngrams(text: str, n: int) -> List[str]:
    # tokenize() already strips URLs; also drop bare domains/emails and pure numbers
    toks = [t for t in tokenize(text) if "." not in t and "@" not in t]
    grams = []
    for i in range(len(toks) - n + 1):
        g = toks[i:i + n]
        if g[0] in STOPWORDS or g[-1] in STOPWORDS:
            continue
        if any(len(x) < 2 or x.isdigit() for x in g):
            continue
        grams.append(" ".join(singular(x) for x in g))
    return grams


def _norm_title(t) -> str:
    return re.sub(r"[^0-9a-z]+", "", fold(str(t or "")))


def is_same_app(c: Dict, mine: Dict = None, exclude_ids=()) -> str:
    """Return the reason a competitor entry is the user's own app ('' if it isn't)."""
    ids = {str(x) for x in (exclude_ids or ()) if str(x)}
    for fld in ("id", "bundle_id", "package"):
        v = c.get(fld)
        if v not in (None, "") and str(v) in ids:
            return f"{fld} in --exclude-id"
    if mine:
        for fld in ("id", "bundle_id", "package"):
            v, m = c.get(fld), mine.get(fld)
            if v not in (None, "") and m not in (None, "") and str(v) == str(m):
                return f"same {fld} as --mine"
        if mine.get("title") and _norm_title(c.get("title")) == _norm_title(mine.get("title")):
            return "same title as --mine"
    return ""


def extract(competitors: List[Dict], mine: Dict = None, top: int = 40, platform: str = None,
            exclude_ids=()) -> Dict:
    weights = {"title": 5, "subtitle": 3, "short_description": 3, "keywords": 3, "description": 1}
    excluded = []
    kept = []
    for c in competitors:
        why = is_same_app(c, mine, exclude_ids)
        if why:
            excluded.append({"id": c.get("id"), "title": c.get("title"), "reason": why})
        else:
            kept.append(c)
    competitors = kept
    plat = platform or (mine or {}).get("platform") or (competitors[0].get("platform") if competitors else None) \
        or "ios"
    warnings: List[str] = []
    doc_freq: Counter = Counter()
    weighted: Counter = Counter()
    for c in competitors:
        seen = set()
        for fld, w in weights.items():
            txt = c.get(fld) or ""
            for n in (1, 2, 3):
                for g in ngrams(txt, n):
                    weighted[g] += w * (1.5 if n > 1 else 1)
                    seen.add(g)
        doc_freq.update(seen)
    if plat == "ios" and competitors:
        nulls = sum(1 for c in competitors if not c.get("subtitle"))
        if nulls * 2 > len(competitors):
            warnings.append(
                f"{nulls}/{len(competitors)} competitors have no subtitle (the iTunes Search API does not "
                "return it); subtitle terms are under-counted. Fetch subtitles with `store_fetch.py ios-page`.")

    def words_of(fields) -> set:
        out = set()
        for fld in fields:
            out |= {singular(w) for w in tokenize(mine.get(fld) or "")}
        return out

    mine_words = mine_desc_words = set()
    keywords_known = True
    if mine:
        if plat == "ios":
            mine_words = words_of(("title", "subtitle", "keywords"))
            mine_desc_words = words_of(("description",))
            keywords_known = mine.get("keywords") is not None
            if not keywords_known:
                warnings.append("--mine has no 'keywords' field: you_cover only reflects title and subtitle; "
                                "terms flagged as gaps may already be in the hidden keyword field.")
        else:
            mine_words = words_of(INDEXED_FIELDS.get(plat, weights))
    rows = []
    n_comp = max(len(competitors), 1)
    for g, score in weighted.most_common(top * 4):
        df = doc_freq[g]
        if df < max(2, math.ceil(n_comp * 0.25)) and n_comp >= 4:
            continue
        gw = g.split()
        if len(gw) == 1 and g in IOS_WASTED_WORDS:
            continue  # 'app', 'free', 'iphone': never worth targeting
        row = {"term": g, "competitors_using": df, "share": round(df / n_comp, 2), "weighted": round(score, 1),
               "you_cover": all(w in mine_words for w in gw) if mine else None}
        if mine and plat == "ios":
            row["you_cover_description"] = all(w in mine_desc_words for w in gw)
            if not row["you_cover"] and not keywords_known:
                row["uncertain"] = True
        rows.append(row)
        if len(rows) >= top:
            break
    gaps = [r for r in rows if r["you_cover"] is False]
    return {"competitors": len(competitors), "platform": plat, "excluded": excluded, "warnings": warnings,
            "terms": rows, "gaps": gaps}


def combos(listing: Dict, max_len: int = 2, limit: int = 200) -> List[str]:
    plat = listing.get("platform", "ios")
    words = []
    for f in INDEXED_FIELDS[plat]:
        for w in tokenize(listing.get(f) or ""):
            if "," in w:
                continue
            if w not in STOPWORDS and w not in words:
                words.append(w)
    out = list(words)
    for n in range(2, max_len + 1):
        for combo in itertools.permutations(words, n):
            out.append(" ".join(combo))
            if len(out) >= limit:
                return out
    return out


SCORE_COLUMNS = ["keyword", "popularity", "difficulty", "relevance", "source", "current_rank"]


def _rank_value(r: Dict):
    for k, v in r.items():
        if k and k.strip().lower().startswith("current_rank") and str(v or "").strip():
            try:
                return int(float(v))
            except ValueError:
                return None
    return None


def score_csv(path: str) -> List[Dict]:
    """priority = relevance(1-5) * popularity(0-100) / (difficulty(0-100)+10).

    CSV schema: keyword,popularity,difficulty,relevance,source[,current_rank]
    Buckets: exclude (relevance <= 2, whatever the popularity), defend (you already rank #1-3:
    keep these words where they are), quick-win, head-term, long-tail."""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in ("keyword", "popularity", "difficulty", "relevance")
                   if c not in (reader.fieldnames or []) and not (c == "popularity" and "volume" in
                                                                   (reader.fieldnames or []))]
        if missing:
            print(f"warning: {path} lacks column(s) {', '.join(missing)}; expected "
                  "keyword,popularity,difficulty,relevance,source[,current_rank]", file=sys.stderr)
        for r in reader:
            try:
                pop = float(r.get("popularity") or r.get("volume") or 0)
                dif = float(r.get("difficulty") or 50)
                rel = float(r.get("relevance") or 3)
            except ValueError:
                continue
            rank = _rank_value(r)
            prio = rel * pop / (dif + 10)
            if rel <= 2:
                bucket = "exclude"
            elif rank is not None and 1 <= rank <= 3:
                bucket = "defend"
            elif dif < 40 and pop >= 20 and rel >= 4:
                bucket = "quick-win"
            elif pop >= 50:
                bucket = "head-term"
            else:
                bucket = "long-tail"
            row = {**r, "priority": round(prio, 2), "bucket": bucket}
            if rank is not None:
                row["current_rank"] = rank
                if 4 <= rank <= 10 and bucket != "exclude":
                    row["note"] = f"ranks #{rank}: push into the top 3 (strongest field placement)"
            rows.append(row)
    return sorted(rows, key=lambda x: (x["bucket"] == "exclude", -x["priority"]))


# --- estimate (network; optional) -------------------------------------------
def _median(xs: List[float]) -> float:
    xs = sorted(xs)
    if not xs:
        return 0.0
    m = len(xs) // 2
    return float(xs[m]) if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2.0


def suggest_prefix(term: str) -> str:
    """Prefix typed to see whether `term` autocompletes: first word for phrases, else a stem."""
    words = term.split()
    if len(words) > 1:
        return words[0]
    return term[:max(3, len(term) - 2)]


def estimate_term(term: str, results: List[Dict], hints: List[Dict], app: str = None,
                  prefix: str = None) -> Dict:
    """Rough, documented estimates (label them as estimates):
    popularity_est: autocomplete position p of the exact term under a short prefix
        -> max(10, 90 - 8*(p-1)); not suggested -> 5.
    difficulty_est: 18*log10(median ratings of top 10 + 1) + 2*(top-10 titles containing the exact
        phrase), clamped 0-100.
    current_rank: position of `app` (id or bundle id) in the search results (None = not in them).
    Note: iTunes Search API order only approximates App Store search order."""
    t = " ".join(fold(term).split())
    pos = next((h.get("position") or i for i, h in enumerate(hints or [], 1)
                if " ".join(fold(str(h.get("term") or "")).split()) == t), None)
    pop = max(10, 90 - 8 * (pos - 1)) if pos else 5
    top10 = (results or [])[:10]
    med = _median([float(r.get("rating_count") or 0) for r in top10])
    exact = sum(1 for r in top10 if t in fold(str(r.get("title") or "")))
    dif = int(max(0, min(100, round(18 * math.log10(med + 1) + 2 * exact))))
    rank = None
    if app:
        rank = next((r.get("rank") or i for i, r in enumerate(results or [], 1)
                     if str(r.get("id")) == str(app) or str(r.get("bundle_id")) == str(app)), None)
    src = (f"estimate: autocomplete pos {pos} under '{prefix or suggest_prefix(term)}'" if pos
           else f"estimate: not in autocomplete under '{prefix or suggest_prefix(term)}'")
    src += f"; top10 median {int(med)} ratings, {exact} exact-title"
    return {"keyword": term, "popularity": pop, "difficulty": dif, "relevance": "", "source": src,
            "current_rank": rank if rank is not None else ""}


def estimate(terms: List[str], app: str = None, country: str = "us") -> List[Dict]:  # pragma: no cover
    import time
    import store_fetch
    rows, hint_cache = [], {}
    for term in terms:
        prefix = suggest_prefix(term)
        try:
            if prefix not in hint_cache:
                hint_cache[prefix] = store_fetch.ios_suggest(prefix, country)
                time.sleep(store_fetch.SLEEP)
            hints = hint_cache[prefix]
            results = store_fetch.ios_search(term, country, 200)
            time.sleep(store_fetch.SLEEP)
            rows.append(estimate_term(term, results, hints, app, prefix))
        except Exception as e:
            print(f"estimate {term!r} failed: {e}", file=sys.stderr)
            rows.append({"keyword": term, "popularity": "", "difficulty": "", "relevance": "",
                         "source": f"estimate failed: {e}", "current_rank": ""})
    return rows


def write_score_csv(path: str, rows: List[Dict]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=SCORE_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("pack")
    p.add_argument("--title", default="")
    p.add_argument("--subtitle", default="")
    p.add_argument("--developer", default="")
    p.add_argument("--listing", help="read title/subtitle/developer/genres/locale from a listing file instead")
    p.add_argument("--candidates", required=True,
                   help="file (one word or phrase per line, optional ',score') or inline csv")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--locales", type=int, default=1, help="number of keyword fields to fill (overflow locales)")
    p.add_argument("--category", default="",
                   help="the app's store categories, comma-separated (e.g. 'Health & Fitness,Productivity'); "
                        "their words are already indexed and dropped. Also read from --listing genres")
    p.add_argument("--keep-plurals", action="store_true", help="keep the shortest supplied form, not the singular")
    p.add_argument("--locale", help="primary locale of field 1 (default: listing locale or storefront default)")
    p.add_argument("--storefront", default="us", help="storefront whose additional locales are overflow candidates")
    p.add_argument("--exclude-locales", default="",
                   help="locales the app already serves as real listings (never offered as overflow)")

    c = sub.add_parser("coverage")
    c.add_argument("--listing", required=True)
    c.add_argument("--targets", required=True)
    c.add_argument("--locale")
    c.add_argument("--ranks", action="append", default=[],
                   help="rank file(s) from store_fetch.py rank (repeatable or comma-separated); a target "
                        "ranked within --indexed-rank is reported as indexed")
    c.add_argument("--app-id", help="app id for rank files keyed by app id (default: listing 'id')")
    c.add_argument("--indexed-rank", type=int, default=50)

    d = sub.add_parser("density")
    d.add_argument("--file")
    d.add_argument("--text")
    d.add_argument("--targets", default="")

    e = sub.add_parser("extract")
    e.add_argument("--competitors", required=True, help="JSON list of listings (store_fetch.py output)")
    e.add_argument("--mine", help="your listing; your own app is dropped from the competitor set")
    e.add_argument("--exclude-id", default="", help="comma-separated ids/bundle ids/packages to drop")
    e.add_argument("--platform", choices=["ios", "android"],
                   help="default: --mine's platform. ios: you_cover = title/subtitle/keywords only")
    e.add_argument("--top", type=int, default=40)

    m = sub.add_parser("combos")
    m.add_argument("--listing", required=True)
    m.add_argument("--max-len", type=int, default=2)

    s = sub.add_parser("score")
    s.add_argument("--csv", required=True)

    t = sub.add_parser("estimate")
    t.add_argument("--terms", required=True, help="comma-separated terms, or a file with one per line")
    t.add_argument("--app", help="your app id or bundle id (for current_rank)")
    t.add_argument("--country", default="us")
    t.add_argument("--out-csv", help="write rows in the score CSV schema (fill in relevance before scoring)")

    for sp in (p, c, d, e, m, s, t):
        sp.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    def csv_list(v):
        return [x.strip() for x in (v or "").split(",") if x.strip()]

    if a.cmd == "pack":
        title, subtitle, dev = a.title, a.subtitle, a.developer
        cats = csv_list(a.category)
        locale = a.locale
        if a.listing:
            l = load_listing(a.listing)[0]
            title = l.get("title") or title
            subtitle = l.get("subtitle") or subtitle
            dev = l.get("developer_name") or dev
            locale = locale or l.get("locale")
            if not cats:
                cats = [g for g in ([l.get("primary_genre")] + list(l.get("genres") or [])) if g]
        res = pack(title, subtitle, read_candidates(a.candidates), a.limit, a.locales, dev,
                   categories=cats, keep_plurals=a.keep_plurals, primary_locale=locale,
                   storefront=a.storefront, exclude_locales=csv_list(a.exclude_locales))
        if a.json:
            emit(res)
        else:
            for fl in res["fields"]:
                cands = ",".join(fl.get("candidate_locales") or [])
                loc = fl["locale"] or ("overflow; choose a locale from " + cands if cands else "overflow")
                print(f"keyword field {fl['field']} [{loc}] ({fl['bytes']}/{a.limit} bytes, {fl['words']} words):\n"
                      f"{fl['keywords']}")
                if fl["completes_phrases"]:
                    print("  completes: " + "; ".join(fl["completes_phrases"]))
                print()
            if res["not_placed"]:
                print("not placed:", ", ".join(res["not_placed"]))
            if res["phrases_not_completed"]:
                print("phrases not completed:", "; ".join(res["phrases_not_completed"]))
            for n in res["notes"]:
                print("note:", n)
    elif a.cmd == "coverage":
        listing = load_listing(a.listing, locale=a.locale)[0]
        rank_files = [x for v in a.ranks for x in csv_list(v)]
        ranks = load_ranks(rank_files, a.app_id or listing.get("id")) if rank_files else None
        rows = coverage(listing, csv_list(a.targets), ranks, a.indexed_rank)
        if a.json:
            emit(rows)
        else:
            for r in rows:
                label = {"OK": "OK     ", "MISSING": "MISSING", "UNKNOWN": "UNKNOWN", "INDEXED": "INDEXED"}[r["status"]]
                extra = f"  {r['note']}" if r.get("note") else ""
                if r["status"] == "OK" and r.get("current_rank"):
                    extra = f"  ranks #{r['current_rank']}"
                print(f"[{label}] {r['target']:30} title:{'y' if r['in_title'] else 'n'} "
                      f"missing:{','.join(r['missing_words']) or '-'}{extra}")
    elif a.cmd == "density":
        text = Path(a.file).read_text(encoding="utf-8") if a.file else (a.text or "")
        emit(density(text, csv_list(a.targets)))
    elif a.cmd == "extract":
        comps = json.loads(Path(a.competitors).read_text(encoding="utf-8"))
        comps = comps if isinstance(comps, list) else comps.get("results", [])
        from aso_common import normalize_listing
        comps = [normalize_listing(x) for x in comps]
        mine = load_listing(a.mine)[0] if a.mine else None
        res = extract(comps, mine, a.top, a.platform, csv_list(a.exclude_id))
        for w in res["warnings"]:
            print("warning: " + w, file=sys.stderr)
        if a.json:
            emit(res)
        else:
            print(f"{res['competitors']} competitors analysed"
                  + (f" ({len(res['excluded'])} excluded as your own app)" if res["excluded"] else ""))
            for r in res["terms"]:
                if r["you_cover"] in (None, True):
                    flag = ""
                elif r.get("uncertain"):
                    flag = "  <-- GAP? (keyword field unknown)"
                elif r.get("you_cover_description"):
                    flag = "  <-- GAP (only in description, not indexed on iOS)"
                else:
                    flag = "  <-- GAP"
                print(f"{r['term']:32} used by {r['competitors_using']:>2} ({int(r['share']*100)}%){flag}")
    elif a.cmd == "combos":
        listing = load_listing(a.listing)[0]
        emit(combos(listing, a.max_len))
    elif a.cmd == "score":
        emit(score_csv(a.csv))
    elif a.cmd == "estimate":
        tp = Path(a.terms)
        terms = ([x.strip() for x in tp.read_text(encoding="utf-8").splitlines() if x.strip()
                  and not x.startswith("#")] if tp.exists() else csv_list(a.terms))
        rows = estimate(terms, a.app, a.country)
        if a.out_csv:
            write_score_csv(a.out_csv, rows)
        emit(rows)
    return 0


def cli(argv=None) -> int:
    """main() with failures (missing/invalid files, network errors) reported as JSON on stdout, exit 2."""
    try:
        return main(argv)
    except (RuntimeError, ValueError, OSError) as e:
        print(json.dumps({"status": "error", "error": f"{type(e).__name__}: {e}",
                          "cmd": (argv or sys.argv[1:])[:1]}))
        return 2


if __name__ == "__main__":
    sys.exit(cli())

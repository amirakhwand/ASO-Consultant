#!/usr/bin/env python3
"""Keyword toolkit for ASO.

Subcommands
-----------
pack      Build the optimal iOS 100-byte keyword field from a ranked candidate
          list, skipping words already indexed in the name/subtitle. Overflow
          can be packed into extra locale keyword fields that the same
          storefront also indexes (e.g. US also reads es-MX).
coverage  For each target phrase, show which indexed fields cover it and
          whether the app can rank for it at all.
density   Keyword frequency / density in a text (Google Play full description).
extract   Mine n-grams from competitor listings (JSON from store_fetch.py) to
          find keyword gaps: terms many competitors use that you don't.
combos    List the search phrases an iOS listing can match by combining its
          indexed words (useful to sanity-check keyword field choices).
score     Rank candidate keywords by relevance x popularity / difficulty from a
          CSV (keyword,popularity,difficulty,relevance) — works with numbers
          exported from Apple Search Ads, Play Console or any ASO tool.

Examples
--------
  keywords.py pack --title "Habitly: Habit Tracker" --subtitle "Daily Routine & Goal Planner" \
      --candidates candidates.txt --locales 2
  keywords.py coverage --listing listing.json --targets "habit tracker,goal planner,streak app"
  keywords.py density --file full_description.txt --targets "habit tracker,routine"
  keywords.py extract --competitors comps.json --mine listing.json --top 40
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import (  # noqa: E402
    INDEXED_FIELDS, IOS_WASTED_WORDS, STOPWORDS, byte_len, char_len, emit, load_listing,
    singular, tokenize,
)


# ---------------------------------------------------------------------------
def read_candidates(path_or_csv: str) -> List[Tuple[str, float]]:
    """Read candidates: a file (one per line, optional ',score'), or an inline
    comma-separated string. Order = priority when no score is given."""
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


def pack(title: str, subtitle: str, candidates: List[Tuple[str, float]], limit: int = 100,
         locales: int = 1, developer: str = "") -> Dict:
    indexed = {singular(w) for w in tokenize(f"{title} {subtitle} {developer}")}
    # explode phrases into words, keep best score per word, remember source phrases
    word_score: Dict[str, float] = {}
    surface: Dict[str, str] = {}
    word_src: Dict[str, List[str]] = defaultdict(list)
    for term, sc in candidates:
        for w in tokenize(term):
            if w in STOPWORDS or w in IOS_WASTED_WORDS or len(w) < 2:
                continue
            key = singular(w)
            if key in indexed:
                continue
            # keep the shortest surface form for the singular key (fewer bytes)
            word_score[key] = max(word_score.get(key, 0), sc)
            if key not in surface or byte_len(w) < byte_len(surface[key]):
                surface[key] = w
            word_src[key].append(term)
    ranked = sorted(((surface[k], v) for k, v in word_score.items()), key=lambda kv: (-kv[1], byte_len(kv[0])))
    fields: List[List[str]] = [[] for _ in range(max(1, locales))]
    used = [0] * len(fields)
    skipped = []
    for word, sc in ranked:
        placed = False
        for i in range(len(fields)):
            cost = byte_len(word) + (1 if fields[i] else 0)
            if used[i] + cost <= limit:
                fields[i].append(word)
                used[i] += cost
                placed = True
                break
        if not placed:
            skipped.append(word)
    # second pass: greedily fill leftover bytes with smaller skipped words
    result = {
        "indexed_in_title_subtitle": sorted(indexed - STOPWORDS),
        "fields": [{"keywords": ",".join(fl), "bytes": used[i], "words": len(fl)} for i, fl in enumerate(fields)],
        "not_placed": skipped,
        "notes": [
            "Words are single, comma-separated, no spaces; plurals collapsed to singular.",
            "Words already in the name, subtitle or developer name were removed (already indexed).",
        ],
    }
    if locales > 1:
        result["notes"].append(
            "Fields 2+ go into additional localizations the same storefront indexes (see "
            "references/localization.md). Verify the storefront/locale mapping before relying on it.")
    return result


def coverage(listing: Dict, targets: List[str]) -> List[Dict]:
    plat = listing.get("platform", "ios")
    fields = [f for f in INDEXED_FIELDS[plat] if listing.get(f)]
    words_by_field = {f: {singular(w) for w in tokenize(listing.get(f) or "")} for f in fields}
    all_words = set().union(*words_by_field.values()) if words_by_field else set()
    rows = []
    for t in targets:
        toks = [singular(w) for w in tokenize(t) if w not in STOPWORDS]
        missing = [w for w in toks if w not in all_words]
        where = {w: [f for f in fields if w in words_by_field[f]] for w in toks}
        exact_in = [f for f in fields if t.lower() in (listing.get(f) or "").lower()]
        rows.append({
            "target": t,
            "rankable": not missing,
            "missing_words": missing,
            "word_locations": where,
            "exact_phrase_in": exact_in,
            "in_title": all(w in words_by_field.get("title", set()) for w in toks) if toks else False,
        })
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
    toks = [t for t in tokenize(text)]
    grams = []
    for i in range(len(toks) - n + 1):
        g = toks[i:i + n]
        if g[0] in STOPWORDS or g[-1] in STOPWORDS:
            continue
        if any(len(x) < 2 for x in g):
            continue
        grams.append(" ".join(singular(x) for x in g))
    return grams


def extract(competitors: List[Dict], mine: Dict = None, top: int = 40) -> Dict:
    weights = {"title": 5, "subtitle": 3, "short_description": 3, "keywords": 3, "description": 1}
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
    mine_words = set()
    if mine:
        for fld in weights:
            mine_words |= {singular(w) for w in tokenize(mine.get(fld) or "")}
    rows = []
    n_comp = max(len(competitors), 1)
    for g, score in weighted.most_common(top * 4):
        df = doc_freq[g]
        if df < max(2, math.ceil(n_comp * 0.25)) and n_comp >= 4:
            continue
        gw = g.split()
        rows.append({"term": g, "competitors_using": df, "share": round(df / n_comp, 2), "weighted": round(score, 1),
                     "you_cover": all(w in mine_words for w in gw) if mine else None})
        if len(rows) >= top:
            break
    gaps = [r for r in rows if r["you_cover"] is False]
    return {"competitors": n_comp, "terms": rows, "gaps": gaps}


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


def score_csv(path: str) -> List[Dict]:
    """priority = relevance(1-5) * popularity(0-100) / (difficulty(0-100)+10)."""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                pop = float(r.get("popularity") or r.get("volume") or 0)
                dif = float(r.get("difficulty") or 50)
                rel = float(r.get("relevance") or 3)
            except ValueError:
                continue
            prio = rel * pop / (dif + 10)
            rows.append({**r, "priority": round(prio, 2),
                         "bucket": ("quick-win" if dif < 40 and pop >= 20 and rel >= 4 else
                                    "head-term" if pop >= 50 else "long-tail")})
    return sorted(rows, key=lambda x: -x["priority"])


# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("pack")
    p.add_argument("--title", default="")
    p.add_argument("--subtitle", default="")
    p.add_argument("--developer", default="")
    p.add_argument("--listing", help="read title/subtitle from a listing file instead")
    p.add_argument("--candidates", required=True, help="file (one per line, optional ',score') or inline csv")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--locales", type=int, default=1, help="number of keyword fields to fill (overflow locales)")

    c = sub.add_parser("coverage")
    c.add_argument("--listing", required=True)
    c.add_argument("--targets", required=True)
    c.add_argument("--locale")

    d = sub.add_parser("density")
    d.add_argument("--file")
    d.add_argument("--text")
    d.add_argument("--targets", default="")

    e = sub.add_parser("extract")
    e.add_argument("--competitors", required=True, help="JSON list of listings (store_fetch.py output)")
    e.add_argument("--mine")
    e.add_argument("--top", type=int, default=40)

    m = sub.add_parser("combos")
    m.add_argument("--listing", required=True)
    m.add_argument("--max-len", type=int, default=2)

    s = sub.add_parser("score")
    s.add_argument("--csv", required=True)

    for sp in (p, c, d, e, m, s):
        sp.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "pack":
        title, subtitle, dev = a.title, a.subtitle, a.developer
        if a.listing:
            l = load_listing(a.listing)[0]
            title, subtitle, dev = l.get("title", ""), l.get("subtitle", ""), l.get("developer_name", "")
        res = pack(title, subtitle, read_candidates(a.candidates), a.limit, a.locales, dev)
        if a.json:
            emit(res)
        else:
            for i, fl in enumerate(res["fields"], 1):
                print(f"keyword field {i} ({fl['bytes']}/{a.limit} bytes, {fl['words']} words):\n{fl['keywords']}\n")
            if res["not_placed"]:
                print("not placed:", ", ".join(res["not_placed"]))
    elif a.cmd == "coverage":
        listing = load_listing(a.listing, locale=a.locale)[0]
        rows = coverage(listing, [t.strip() for t in a.targets.split(",") if t.strip()])
        if a.json:
            emit(rows)
        else:
            for r in rows:
                status = "OK " if r["rankable"] else "MISSING"
                print(f"[{status}] {r['target']:30} title:{'y' if r['in_title'] else 'n'} "
                      f"missing:{','.join(r['missing_words']) or '-'}")
    elif a.cmd == "density":
        text = Path(a.file).read_text(encoding="utf-8") if a.file else (a.text or "")
        emit(density(text, [t.strip() for t in a.targets.split(",") if t.strip()]))
    elif a.cmd == "extract":
        comps = json.loads(Path(a.competitors).read_text(encoding="utf-8"))
        comps = comps if isinstance(comps, list) else comps.get("results", [])
        from aso_common import normalize_listing
        comps = [normalize_listing(x) for x in comps]
        mine = load_listing(a.mine)[0] if a.mine else None
        res = extract(comps, mine, a.top)
        if a.json:
            emit(res)
        else:
            print(f"{res['competitors']} competitors analysed")
            for r in res["terms"]:
                flag = "" if r["you_cover"] in (None, True) else "  <-- GAP"
                print(f"{r['term']:32} used by {r['competitors_using']:>2} ({int(r['share']*100)}%){flag}")
    elif a.cmd == "combos":
        listing = load_listing(a.listing)[0]
        emit(combos(listing, a.max_len))
    elif a.cmd == "score":
        emit(score_csv(a.csv))
    return 0


if __name__ == "__main__":
    sys.exit(main())

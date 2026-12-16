#!/usr/bin/env python3
"""Merge specialist findings into one scored ASO report.

  report.py --audit-dir <app>-aso/ [--format md,html]

Reads every <audit-dir>/findings/*.json (written by the aso-* agents, schema
below), computes weighted category scores and an overall ASO Health Score,
and writes:
  <audit-dir>/ASO-REPORT.md      full report
  <audit-dir>/ACTION-PLAN.md     prioritized checklist (auto-fixed vs manual)
  <audit-dir>/aso-report.html    single-file HTML (optional)
  <audit-dir>/audit-data.json    merged machine-readable data

Findings JSON schema (one file per agent):
{
  "category": "keywords|metadata|creatives|ratings|localization|quality|growth|offstore",
  "platform": "ios|android|both",
  "agent": "aso-keyword-strategist",  # optional; defaults to the file name stem
  "score": 0-100 | null,          # agent's own category score, set by judgment (optional)
  "coverage": 0-100,              # optional: % of the category's criteria that could be assessed
  "what_works": ["..."],
  "data_gaps": ["..."],           # optional: data that was unavailable
  "findings": [{
     "title": "...", "severity": "critical|high|medium|low|info",
     "key": "metadata.privacy_note_contradiction",   # optional cross-agent dedupe key
     "assessable": true,          # false = criterion could not be checked (no penalty, listed apart)
     "platform": "ios|android|both", "evidence": "...", "recommendation": "...",
     "impact": "visibility|conversion|both", "effort": "low|medium|high",
     "owner": "auto-fixed|code|store-console|design|marketing|product",
     "status": "fixed|proposed|manual|not_assessable"
  }]
}

Scoring and merge rules:
- A category's score comes from its owner agent(s) (CATEGORY_OWNERS, e.g. keywords ->
  aso-keyword-strategist). Other agents' scores are used only when no owner block has a
  score; with no agent score at all, the fallback is 100 minus severity penalties of the
  category's findings (critical 25, high 12, medium 5, low 2).
- aso-verifier.json never contributes a score. Its findings are added only when no
  finding with the same (normalized) title already exists.
- Findings sharing a "key" are merged: the first owner wins (owner agents first, then
  other agents, verifier last); later ones become cross-refs on the winning finding.
- Findings with "assessable": false (or status "not_assessable") carry no penalty and
  are listed under "Not assessed" instead of the priorities.

  report.py --audit-dir <app>-aso/ --validate-only   # schema-check findings/*.json, write nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import fold  # noqa: E402

CATEGORY_WEIGHTS = {
    "keywords": 20,      # keyword strategy & indexed-field coverage
    "metadata": 15,      # metadata quality, policy compliance, copy
    "creatives": 20,     # icon, screenshots, video, feature graphic (conversion)
    "ratings": 15,       # rating, volume, recency, replies, prompt implementation
    "localization": 10,  # markets, locales, cross-indexing
    "quality": 10,       # vitals, crashes, size, update cadence, platform reqs
    "growth": 5,         # CPP/CSL, A/B tests, in-app events, promo content, featuring
    "offstore": 5,       # web/SEO/GEO, deep links, smart banner, referral
}
CATEGORY_NAMES = {
    "keywords": "Keywords & Search Relevance", "metadata": "Metadata & Policy",
    "creatives": "Creatives & Conversion", "ratings": "Ratings & Reviews",
    "localization": "Localization & Markets", "quality": "Technical Quality & Store Health",
    "growth": "Experiments, Events & Featuring", "offstore": "Off-Store Discovery (Web, AI, Deep Links)",
}
CATEGORY_OWNERS = {
    "keywords": ["aso-keyword-strategist"],
    "metadata": ["aso-ios-metadata", "aso-play-metadata"],
    "creatives": ["aso-creative-director"],
    "ratings": ["aso-ratings-reviews"],
    "localization": ["aso-localization"],
    "quality": ["aso-technical-quality"],
    "growth": ["aso-growth-levers"],
    "offstore": ["aso-offstore"],
}
VERIFIER = "aso-verifier"
SEV_PENALTY = {"critical": 25, "high": 12, "medium": 5, "low": 2, "info": 0}
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
EFFORT_ORDER = {"low": 0, "medium": 1, "high": 2}
ENUMS = {
    "platform": {"ios", "android", "both"},
    "impact": {"visibility", "conversion", "both"},
    "effort": {"low", "medium", "high"},
    "owner": {"auto-fixed", "code", "store-console", "design", "marketing", "product"},
    "status": {"fixed", "proposed", "manual", "not_assessable"},
}
RECOMMENDED_FIELDS = ("evidence", "recommendation", "impact", "effort", "owner", "status")
_TITLE_NOISE = {"the", "a", "an", "in", "on", "of", "and", "its", "own", "to", "is", "are", "for", "with",
                "live", "current", "currently", "listing", "app", "s"}


def load_findings(d: Path, errors: Optional[List[str]] = None) -> List[Dict]:
    out = []
    for p in sorted((d / "findings").glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            msg = f"{p.name} is not valid JSON ({e})"
            if errors is not None:
                errors.append(msg)
            print(f"warning: {msg}", file=sys.stderr)
            continue
        items = data if isinstance(data, list) else [data]
        for it in items:
            if not isinstance(it, dict):
                continue
            it.setdefault("_file", p.name)
            out.append(it)
    return out


def agent_of(block: Dict) -> str:
    return str(block.get("agent") or Path(block.get("_file", "")).stem)


def is_verifier(block: Dict) -> bool:
    return agent_of(block) == VERIFIER or block.get("_file") == VERIFIER + ".json"


def is_owner(block: Dict) -> bool:
    return agent_of(block) in CATEGORY_OWNERS.get(block.get("category", "metadata"), [])


def is_assessable(f: Dict) -> bool:
    return f.get("assessable") is not False and f.get("status") != "not_assessable"


def norm_title(t: str) -> str:
    words = re.findall(r"[a-z0-9]+", fold(t or ""))
    return " ".join(w for w in words if w not in _TITLE_NOISE)


def same_title(a: str, b: str, threshold: float = 0.6) -> bool:
    na, nb = norm_title(a), norm_title(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    sa, sb = set(na.split()), set(nb.split())
    return len(sa & sb) / len(sa | sb) >= threshold


def penalty_score(findings: List[Dict]) -> int:
    pen = sum(SEV_PENALTY.get(f.get("severity", "info"), 0) for f in findings
              if f.get("status") != "fixed" and is_assessable(f))
    return max(0, 100 - pen)


def category_score(block: Dict) -> int:
    """Agent-provided score wins; penalty formula is the fallback."""
    if isinstance(block.get("score"), (int, float)) and not isinstance(block.get("score"), bool):
        return int(max(0, min(100, block["score"])))
    return penalty_score(block.get("findings", []))


def _has_score(b: Dict) -> bool:
    return isinstance(b.get("score"), (int, float)) and not isinstance(b.get("score"), bool)


def _block_rank(b: Dict) -> Tuple[int, str]:
    return (2 if is_verifier(b) else 0 if is_owner(b) else 1, b.get("_file", ""))


def merge(blocks: List[Dict]) -> Dict:
    cats: Dict[str, Dict] = {}
    by_key: Dict[str, Dict] = {}
    placed: List[Dict] = []
    merged_out = []
    for b in sorted(blocks, key=_block_rank):
        c = b.get("category", "metadata")
        if c not in CATEGORY_WEIGHTS:
            print(f"warning: {b.get('_file')}: unknown category {c!r}; filed under metadata", file=sys.stderr)
            c = "metadata"
        cur = cats.setdefault(c, {"blocks": [], "findings": [], "what_works": [], "data_gaps": [],
                                  "coverage": []})
        cur["blocks"].append(b)
        agent = agent_of(b)
        for f in b.get("findings", []):
            if not isinstance(f, dict):
                continue
            f.setdefault("platform", b.get("platform", "both"))
            f["category"] = c
            f["agent"] = agent
            winner = by_key.get(str(f["key"])) if f.get("key") else None
            if winner is None and is_verifier(b):
                winner = next((g for g in placed if same_title(g.get("title", ""), f.get("title", ""))), None)
            if winner is not None:
                winner.setdefault("cross_refs", []).append(
                    {"agent": agent, "category": c, "title": f.get("title"), "severity": f.get("severity")})
                merged_out.append({"agent": agent, "title": f.get("title"), "merged_into": winner.get("title"),
                                   "owner_agent": winner.get("agent")})
                continue
            if f.get("key"):
                by_key[str(f["key"])] = f
            placed.append(f)
            cur["findings"].append(f)
        if not is_verifier(b):
            cur["what_works"] += b.get("what_works", [])
            cur["data_gaps"] += b.get("data_gaps", []) if isinstance(b.get("data_gaps"), list) else []
            if isinstance(b.get("coverage"), (int, float)):
                cur["coverage"].append(b["coverage"])
    result = []
    total_w, total = 0, 0.0
    for key, w in CATEGORY_WEIGHTS.items():
        if key not in cats:
            continue
        cat = cats[key]
        owners = [b for b in cat["blocks"] if is_owner(b) and _has_score(b)]
        others = [b for b in cat["blocks"] if not is_owner(b) and not is_verifier(b) and _has_score(b)]
        if owners:
            s = round(sum(category_score(b) for b in owners) / len(owners))
            source = "agent:" + ",".join(agent_of(b) for b in owners)
        elif others:
            s = round(sum(category_score(b) for b in others) / len(others))
            source = "agent:" + ",".join(agent_of(b) for b in others)
        else:
            s = penalty_score(cat["findings"])
            source = "penalty"
        assessable = [f for f in cat["findings"] if is_assessable(f)]
        if cat["findings"] and not assessable and source == "penalty":
            s, source = None, "not_assessed"
        coverage = round(sum(cat["coverage"]) / len(cat["coverage"])) if cat["coverage"] else None
        result.append({"key": key, "name": CATEGORY_NAMES[key], "weight": w, "score": s, "score_source": source,
                       "coverage": coverage, "findings": cat["findings"], "what_works": cat["what_works"],
                       "data_gaps": cat["data_gaps"],
                       "contributors": [agent_of(b) for b in cat["blocks"]]})
        if s is not None:
            total_w += w
            total += s * w
    overall = round(total / total_w) if total_w else None
    return {"overall": overall, "categories": result, "merged_duplicates": merged_out}


def validate(blocks: List[Dict], load_errors: Optional[List[str]] = None) -> Dict:
    """Schema-check findings blocks. Errors break the merge; warnings are contract slips."""
    files: Dict[str, Dict[str, List[str]]] = {}
    for e in load_errors or []:
        name = e.split(" ", 1)[0]
        files.setdefault(name, {"errors": [], "warnings": []})["errors"].append(e)
    for b in blocks:
        rep = files.setdefault(b.get("_file", "?"), {"errors": [], "warnings": []})
        E, W = rep["errors"], rep["warnings"]
        cat = b.get("category")
        if cat not in CATEGORY_WEIGHTS:
            E.append(f"category {cat!r} is not one of {sorted(CATEGORY_WEIGHTS)}")
        if b.get("platform") is not None and b.get("platform") not in ENUMS["platform"]:
            E.append(f"platform {b.get('platform')!r} is not ios|android|both")
        sc = b.get("score")
        if sc is not None and (not _has_score(b) or not 0 <= sc <= 100):
            E.append(f"score {sc!r} must be a number 0-100 or null")
        if is_verifier(b) and sc is not None:
            W.append("aso-verifier.json must not include a score (ignored)")
        if agent_of(b) == "aso-competitor-intel" and sc is not None:
            W.append("aso-competitor-intel should omit score (keywords is owned by aso-keyword-strategist; ignored "
                     "when the owner scores)")
        fs = b.get("findings", [])
        if not isinstance(fs, list):
            E.append("findings must be a list")
            continue
        for i, f in enumerate(fs):
            where = f"findings[{i}]"
            if not isinstance(f, dict):
                E.append(f"{where} is not an object")
                continue
            if not str(f.get("title") or "").strip():
                E.append(f"{where}: missing title")
            where = f"{where} ({str(f.get('title') or '')[:50]!r})"
            if f.get("severity") not in SEV_PENALTY:
                E.append(f"{where}: severity {f.get('severity')!r} is not critical|high|medium|low|info")
            for fld in RECOMMENDED_FIELDS:
                if f.get(fld) in (None, ""):
                    W.append(f"{where}: missing {fld}")
            for fld, allowed in ENUMS.items():
                if f.get(fld) not in (None, "") and f.get(fld) not in allowed:
                    W.append(f"{where}: {fld} {f.get(fld)!r} not in {sorted(allowed)}")
            if "assessable" in f and not isinstance(f["assessable"], bool):
                W.append(f"{where}: assessable must be true/false")
            if "key" in f and not isinstance(f["key"], str):
                W.append(f"{where}: key must be a string")
    ok = not any(r["errors"] for r in files.values())
    return {"ok": ok, "files": files,
            "errors": sum(len(r["errors"]) for r in files.values()),
            "warnings": sum(len(r["warnings"]) for r in files.values())}


def grade(s):
    if s is None:
        return "n/a"
    return "A" if s >= 90 else "B" if s >= 80 else "C" if s >= 70 else "D" if s >= 55 else "F"


def all_findings(m: Dict, assessable_only: bool = True) -> List[Dict]:
    fs = [f for c in m["categories"] for f in c["findings"] if is_assessable(f) or not assessable_only]
    return sorted(fs, key=lambda f: (SEV_ORDER.get(f.get("severity"), 5),
                                     EFFORT_ORDER.get(f.get("effort", "medium"), 1)))


def _join(v) -> str:
    if v is None or v == "":
        return "n/a"
    return ", ".join(map(str, v)) if isinstance(v, (list, tuple)) else str(v)


def _score_txt(s) -> str:
    return "n/a" if s is None else str(s)


def render_md(m: Dict, meta: Dict) -> str:
    L = [f"# ASO Audit: {meta.get('app', 'App')}", "",
         f"_Generated {meta['date']} by claude-aso • Platforms: {_join(meta.get('platforms'))} • "
         f"Markets: {_join(meta.get('markets'))}_", "",
         f"## ASO Health Score: **{_score_txt(m['overall'])}/100 ({grade(m['overall'])})**", "",
         "| Category | Weight | Score | Grade |", "|---|---:|---:|:-:|"]
    for c in m["categories"]:
        cov = f" (coverage {c['coverage']}%)" if c.get("coverage") is not None else ""
        L.append(f"| {c['name']} | {c['weight']}% | {_score_txt(c['score'])}{cov} | {grade(c['score'])} |")
    if meta.get("unavailable"):
        L += ["", f"_Not available to this audit: {_join(meta.get('unavailable'))}._"]
    fs = all_findings(m)
    crit = [f for f in fs if f.get("severity") in ("critical", "high") and f.get("status") != "fixed"]
    L += ["", "## Top priorities", ""]
    for f in crit[:10]:
        L.append(f"1. **{f.get('title')}** ({f.get('platform')}, {f.get('severity')}, impact: "
                 f"{f.get('impact', 'n/a')}, effort: {f.get('effort', 'n/a')}): {f.get('recommendation', '')}")
    fixed = [f for f in fs if f.get("status") == "fixed"]
    if fixed:
        L += ["", "## Already fixed by claude-aso", ""]
        L += [f"- [x] {f.get('title')}: {f.get('recommendation', '')}" for f in fixed]
    for c in m["categories"]:
        L += ["", f"## {c['name']} ({_score_txt(c['score'])}/100)", ""]
        if c["what_works"]:
            L.append("**What works:** " + "; ".join(map(str, c["what_works"])))
            L.append("")
        if c.get("data_gaps"):
            L.append("**Data gaps:** " + "; ".join(map(str, c["data_gaps"])))
            L.append("")
        ranked = sorted(c["findings"], key=lambda f: SEV_ORDER.get(f.get("severity"), 5))
        for f in [x for x in ranked if is_assessable(x)]:
            L.append(f"### [{f.get('severity', 'info').upper()}] {f.get('title')}")
            if f.get("evidence"):
                L.append(f"- **Evidence:** {f['evidence']}")
            if f.get("recommendation"):
                L.append(f"- **Fix:** {f['recommendation']}")
            L.append(f"- **Platform:** {f.get('platform')} • **Impact:** {f.get('impact', 'n/a')} • "
                     f"**Effort:** {f.get('effort', 'n/a')} • **Owner:** {f.get('owner', 'n/a')} • "
                     f"**Status:** {f.get('status', 'proposed')}")
            if f.get("cross_refs"):
                L.append("- **Also flagged by:** " + "; ".join(
                    f"{x['agent']} ({x['category']}, {x.get('severity')})" for x in f["cross_refs"]))
            L.append("")
        na = [x for x in ranked if not is_assessable(x)]
        if na:
            L.append("**Not assessed (no penalty):**")
            L += [f"- {f.get('title')}: {f.get('evidence') or f.get('recommendation') or ''}" for f in na]
            L.append("")
    return "\n".join(L) + "\n"


def render_plan(m: Dict, meta: Dict) -> str:
    fs = [f for f in all_findings(m) if f.get("severity") != "info"]
    groups = [
        ("Done automatically", lambda f: f.get("status") == "fixed"),
        ("Do this week: quick wins (high impact, low effort)",
         lambda f: f.get("status") != "fixed" and f.get("severity") in ("critical", "high") and f.get("effort", "medium") == "low"),
        ("Next 30 days", lambda f: f.get("status") != "fixed" and f.get("severity") in ("critical", "high")
         and f.get("effort", "medium") != "low"),
        ("Backlog", lambda f: f.get("status") != "fixed" and f.get("severity") in ("medium", "low")),
    ]
    L = [f"# ASO Action Plan: {meta.get('app', 'App')}", "",
         "Owners: `auto-fixed` = claude-aso changed it in the repo; `code` = engineering; "
         "`store-console` = App Store Connect / Play Console; `design`; `marketing`; `product`.", ""]
    seen = set()
    for title, pred in groups:
        items = [f for f in fs if pred(f) and id(f) not in seen]
        if not items:
            continue
        L += [f"## {title}", ""]
        for f in items:
            seen.add(id(f))
            box = "x" if f.get("status") == "fixed" else " "
            L.append(f"- [{box}] **{f.get('title')}** [{f.get('platform')}] ({f.get('owner', 'n/a')}): "
                     f"{f.get('recommendation', '')}")
        L.append("")
    L += ["## Measure", "",
          "- Record baseline now: impressions, product page views, conversion rate (App Store Connect > Analytics; "
          "Play Console > Store performance), keyword ranks (`store_fetch.py rank`), rating and rating count.",
          "- Change one group of variables at a time. Re-measure after 14-28 days (iOS changes apply with the next "
          "approved version; Play listings settle in ~1-3 weeks).",
          "- Re-run `/aso audit` monthly and after every major release."]
    return "\n".join(L) + "\n"


def render_html(md_text: str, meta: Dict) -> str:
    body = []
    for line in md_text.splitlines():
        esc = html.escape(line)
        esc = esc.replace("**", "")
        if line.startswith("### "):
            body.append(f"<h3>{esc[4:]}</h3>")
        elif line.startswith("## "):
            body.append(f"<h2>{esc[3:]}</h2>")
        elif line.startswith("# "):
            body.append(f"<h1>{esc[2:]}</h1>")
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-:"):
                continue
            body.append("<tr>" + "".join(f"<td>{html.escape(c.replace('**', ''))}</td>" for c in cells) + "</tr>")
        elif line.startswith(("- ", "1. ")):
            body.append(f"<li>{esc.split(' ', 1)[1]}</li>")
        elif line.strip():
            body.append(f"<p>{esc}</p>")
    joined = "\n".join(body).replace("</h2>\n<tr>", "</h2>\n<table><tr>")
    joined = joined.replace("</tr>\n<h2>", "</tr></table>\n<h2>")
    css = ("body{font:15px/1.55 -apple-system,Segoe UI,Roboto,sans-serif;max-width:920px;margin:40px auto;"
           "padding:0 20px;color:#1d1d1f}h1{font-size:28px}h2{margin-top:36px;border-bottom:1px solid #ddd;"
           "padding-bottom:6px}h3{font-size:16px;margin-bottom:4px}table{border-collapse:collapse;width:100%}"
           "td{border-bottom:1px solid #eee;padding:6px 8px}li{margin:4px 0}")
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>ASO Audit: "
            f"{html.escape(meta.get('app', 'App'))}</title><style>{css}</style></head><body>{joined}</body></html>")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audit-dir", required=True)
    ap.add_argument("--app", default=None)
    ap.add_argument("--platforms", default=None)
    ap.add_argument("--markets", default=None)
    ap.add_argument("--format", default="md,html")
    ap.add_argument("--validate-only", action="store_true",
                    help="schema-check findings/*.json and print the result; write no reports "
                         "(exit 1 on errors)")
    a = ap.parse_args(argv)
    d = Path(a.audit_dir)
    load_errors: List[str] = []
    blocks = load_findings(d, load_errors)
    if a.validate_only:
        res = validate(blocks, load_errors)
        if not blocks and not load_errors:
            res["ok"] = False
            res["files"]["findings/"] = {"errors": [f"no findings/*.json in {d}"], "warnings": []}
            res["errors"] += 1
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["ok"] else 1
    meta_path = d / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    meta.update({k: v for k, v in {"app": a.app, "platforms": a.platforms, "markets": a.markets}.items() if v})
    meta["date"] = dt.date.today().isoformat()
    if not blocks:
        print(f"No findings in {d}/findings/*.json", file=sys.stderr)
        return 2
    m = merge(blocks)
    md_text = render_md(m, meta)
    (d / "ASO-REPORT.md").write_text(md_text, encoding="utf-8")
    (d / "ACTION-PLAN.md").write_text(render_plan(m, meta), encoding="utf-8")
    (d / "audit-data.json").write_text(json.dumps({"meta": meta, **m}, indent=2, ensure_ascii=False), encoding="utf-8")
    written = ["ASO-REPORT.md", "ACTION-PLAN.md", "audit-data.json"]
    if "html" in a.format:
        (d / "aso-report.html").write_text(render_html(md_text, meta), encoding="utf-8")
        written.append("aso-report.html")
    print(json.dumps({"overall": m["overall"], "grade": grade(m["overall"]),
                      "categories": {c["key"]: c["score"] for c in m["categories"]},
                      "score_sources": {c["key"]: c["score_source"] for c in m["categories"]},
                      "merged_duplicates": len(m["merged_duplicates"]),
                      "written": [str(d / n) for n in written]},
                     indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

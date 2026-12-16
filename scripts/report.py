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
  "score": 0-100,                 # agent's own category score (optional)
  "what_works": ["..."],
  "findings": [{
     "title": "...", "severity": "critical|high|medium|low|info",
     "platform": "ios|android|both", "evidence": "...", "recommendation": "...",
     "impact": "visibility|conversion|both", "effort": "low|medium|high",
     "owner": "auto-fixed|code|store-console|design|marketing|product",
     "status": "fixed|proposed|manual"
  }]
}
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import sys
from pathlib import Path
from typing import Dict, List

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
SEV_PENALTY = {"critical": 25, "high": 12, "medium": 5, "low": 2, "info": 0}
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
EFFORT_ORDER = {"low": 0, "medium": 1, "high": 2}


def load_findings(d: Path) -> List[Dict]:
    out = []
    for p in sorted((d / "findings").glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            print(f"warning: {p.name} is not valid JSON ({e})", file=sys.stderr)
            continue
        items = data if isinstance(data, list) else [data]
        for it in items:
            it.setdefault("_file", p.name)
            out.append(it)
    return out


def category_score(block: Dict) -> int:
    if isinstance(block.get("score"), (int, float)):
        return int(max(0, min(100, block["score"])))
    pen = sum(SEV_PENALTY.get(f.get("severity", "info"), 0) for f in block.get("findings", [])
              if f.get("status") != "fixed")
    return max(0, 100 - pen)


def merge(blocks: List[Dict]) -> Dict:
    cats: Dict[str, Dict] = {}
    for b in blocks:
        c = b.get("category", "metadata")
        cur = cats.setdefault(c, {"scores": [], "findings": [], "what_works": []})
        cur["scores"].append(category_score(b))
        for f in b.get("findings", []):
            f.setdefault("platform", b.get("platform", "both"))
            f["category"] = c
            cur["findings"].append(f)
        cur["what_works"] += b.get("what_works", [])
    result = []
    total_w, total = 0, 0.0
    for key, w in CATEGORY_WEIGHTS.items():
        if key not in cats:
            continue
        s = round(sum(cats[key]["scores"]) / len(cats[key]["scores"]))
        result.append({"key": key, "name": CATEGORY_NAMES[key], "weight": w, "score": s,
                       "findings": cats[key]["findings"], "what_works": cats[key]["what_works"]})
        total_w += w
        total += s * w
    overall = round(total / total_w) if total_w else None
    return {"overall": overall, "categories": result}


def grade(s):
    if s is None:
        return "n/a"
    return "A" if s >= 90 else "B" if s >= 80 else "C" if s >= 70 else "D" if s >= 55 else "F"


def all_findings(m: Dict) -> List[Dict]:
    fs = [f for c in m["categories"] for f in c["findings"]]
    return sorted(fs, key=lambda f: (SEV_ORDER.get(f.get("severity"), 5),
                                     EFFORT_ORDER.get(f.get("effort", "medium"), 1)))


def render_md(m: Dict, meta: Dict) -> str:
    L = [f"# ASO Audit: {meta.get('app', 'App')}", "",
         f"_Generated {meta['date']} by claude-aso • Platforms: {meta.get('platforms', 'n/a')} • "
         f"Markets: {meta.get('markets', 'n/a')}_", "",
         f"## ASO Health Score: **{m['overall']}/100 ({grade(m['overall'])})**", "",
         "| Category | Weight | Score | Grade |", "|---|---:|---:|:-:|"]
    for c in m["categories"]:
        L.append(f"| {c['name']} | {c['weight']}% | {c['score']} | {grade(c['score'])} |")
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
        L += ["", f"## {c['name']} ({c['score']}/100)", ""]
        if c["what_works"]:
            L.append("**What works:** " + "; ".join(c["what_works"]))
            L.append("")
        for f in sorted(c["findings"], key=lambda f: SEV_ORDER.get(f.get("severity"), 5)):
            L.append(f"### [{f.get('severity', 'info').upper()}] {f.get('title')}")
            if f.get("evidence"):
                L.append(f"- **Evidence:** {f['evidence']}")
            if f.get("recommendation"):
                L.append(f"- **Fix:** {f['recommendation']}")
            L.append(f"- **Platform:** {f.get('platform')} • **Impact:** {f.get('impact', 'n/a')} • "
                     f"**Effort:** {f.get('effort', 'n/a')} • **Owner:** {f.get('owner', 'n/a')} • "
                     f"**Status:** {f.get('status', 'proposed')}")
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
    a = ap.parse_args(argv)
    d = Path(a.audit_dir)
    meta_path = d / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    meta.update({k: v for k, v in {"app": a.app, "platforms": a.platforms, "markets": a.markets}.items() if v})
    meta["date"] = dt.date.today().isoformat()
    blocks = load_findings(d)
    if not blocks:
        print(f"No findings in {d}/findings/*.json", file=sys.stderr)
        return 2
    m = merge(blocks)
    md_text = render_md(m, meta)
    (d / "ASO-REPORT.md").write_text(md_text, encoding="utf-8")
    (d / "ACTION-PLAN.md").write_text(render_plan(m, meta), encoding="utf-8")
    (d / "audit-data.json").write_text(json.dumps({"meta": meta, **m}, indent=2, ensure_ascii=False), encoding="utf-8")
    if "html" in a.format:
        (d / "aso-report.html").write_text(render_html(md_text, meta), encoding="utf-8")
    print(json.dumps({"overall": m["overall"], "grade": grade(m["overall"]),
                      "categories": {c["key"]: c["score"] for c in m["categories"]},
                      "written": [str(d / n) for n in ("ASO-REPORT.md", "ACTION-PLAN.md", "audit-data.json")]},
                     indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

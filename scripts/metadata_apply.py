#!/usr/bin/env python3
"""Write optimized metadata into the repo's store-metadata files, only after
it passes metadata_lint.py with no critical findings.

  metadata_apply.py --proposal proposal.json --target fastlane/metadata [--dry-run]
  metadata_apply.py --proposal proposal.json --target store.config.json   (Expo EAS metadata)
  metadata_apply.py --proposal proposal.json --target app/src/main/play     (Gradle Play Publisher)

proposal.json: one listing or a list of listings (same schema as
examples/listing.*.json, each with platform + locale). Only fields present
in the proposal are written. Prints a unified diff of every change. Never
uploads anything: pushing to App Store Connect / Play Console stays a human
decision (`fastlane deliver` / `fastlane supply` / `eas metadata:push`).

Keys starting with "_" (notes such as _verifier_status, _options) are never
written. A locale that is not a valid App Store Connect / Play Console code
(aso_common.IOS_LOCALES / PLAY_LOCALES, or fastlane's "default") blocks the
apply unless --allow-any-locale is passed. "_role": "overflow" or "_kind"
(event|cpp|promo-content) in a proposal is honored by the lint gate.
"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import (FASTLANE_ANDROID_FILES, FASTLANE_IOS_FILES, GPP_ANDROID_FILES, is_gpp_dir,  # noqa: E402
                        normalize_listing, valid_locale)
import metadata_lint  # noqa: E402

IOS_FIELD_TO_FILE = {v: k for k, v in FASTLANE_IOS_FILES.items()}
ANDROID_FIELD_TO_FILE = {v: k for k, v in FASTLANE_ANDROID_FILES.items()}
GPP_FIELD_TO_FILE = {v: k for k, v in GPP_ANDROID_FILES.items()}

# Expo EAS store.config.json (apple only) field mapping
EAS_FIELDS = {"title": "title", "subtitle": "subtitle", "keywords": "keywords",
              "promotional_text": "promoText", "description": "description", "whats_new": "releaseNotes"}


def lint_ok(listing: Dict) -> List[Dict]:
    args = SimpleNamespace(keywords=None, competitors=None, brand=listing.get("_brand"),
                           role=listing.get("_role"), locale=listing.get("locale"))
    kind = listing.get("_kind") or "listing"
    if kind != "listing":
        findings = metadata_lint.lint_kind(listing, args, kind)
    else:
        fn = metadata_lint.lint_ios if listing["platform"] == "ios" else metadata_lint.lint_android
        findings = fn(listing, args)
    return [f for f in findings if f["severity"] == "critical" and not f["id"].endswith(".missing")]


def strip_private(listing: Dict) -> Dict:
    """Drop notes/metadata keys ('_verifier_status', '_options', ...) before writing."""
    return {k: v for k, v in listing.items() if not str(k).startswith("_")}


def diff(old: str, new: str, name: str) -> str:
    return "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"a/{name}", f"b/{name}"))


def apply_fastlane(listings: List[Dict], target: Path, dry: bool) -> List[str]:
    changes = []
    for l in listings:
        loc = l.get("locale") or "en-US"
        if l["platform"] == "ios":
            base, mapping = target / loc, IOS_FIELD_TO_FILE
        else:
            base = (target if target.name == "android" else target / "android") / loc
            mapping = ANDROID_FIELD_TO_FILE
        for field, fname in mapping.items():
            if field not in l or l[field] is None:
                continue
            p = base / fname
            old = p.read_text(encoding="utf-8") if p.exists() else ""
            new = str(l[field]).rstrip("\n") + "\n"
            if old.rstrip("\n") == new.rstrip("\n"):
                continue
            changes.append(diff(old, new, str(p)))
            if not dry:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(new, encoding="utf-8")
    return changes


def apply_gpp(listings: List[Dict], target: Path, dry: bool) -> List[str]:
    """Gradle Play Publisher layout: <play>/listings/<locale>/*.txt, <play>/release-notes/<locale>/default.txt."""
    play = target.parent if target.name == "listings" else target
    changes = []
    for l in listings:
        if l["platform"] != "android":
            continue
        loc = l.get("locale") or "en-US"
        targets = {play / "listings" / loc / fname: field for field, fname in GPP_FIELD_TO_FILE.items()}
        targets[play / "release-notes" / loc / "default.txt"] = "whats_new"
        for p, field in targets.items():
            if field not in l or l[field] is None:
                continue
            old = p.read_text(encoding="utf-8") if p.exists() else ""
            new = str(l[field]).rstrip("\n") + "\n"
            if old.rstrip("\n") == new.rstrip("\n"):
                continue
            changes.append(diff(old, new, str(p)))
            if not dry:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(new, encoding="utf-8")
    return changes


def apply_eas(listings: List[Dict], target: Path, dry: bool) -> List[str]:
    cfg = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {"configVersion": 0, "apple": {}}
    old_txt = json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"
    info = cfg.setdefault("apple", {}).setdefault("info", {})
    for l in listings:
        if l["platform"] != "ios":
            continue
        loc = info.setdefault(l.get("locale") or "en-US", {})
        for field, key in EAS_FIELDS.items():
            if field in l and l[field] is not None:
                if key == "keywords":
                    loc[key] = [k for k in str(l[field]).split(",") if k]
                else:
                    loc[key] = l[field]
    new_txt = json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"
    if old_txt == new_txt:
        return []
    if not dry:
        target.write_text(new_txt, encoding="utf-8")
    return [diff(old_txt, new_txt, str(target))]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--proposal", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="write even if lint finds critical issues")
    ap.add_argument("--allow-any-locale", action="store_true",
                    help="write locales that are not known App Store / Play locale codes")
    a = ap.parse_args(argv)
    data = json.loads(Path(a.proposal).read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("listings", [data])
    listings = [normalize_listing(x) for x in items]
    bad_locales = {}
    for l in listings:
        loc = l.get("locale") or "en-US"
        if not valid_locale(str(loc), l["platform"]):
            bad_locales[f"{l['platform']}/{loc}"] = (
                f"'{loc}' is not a valid {'App Store Connect' if l['platform'] == 'ios' else 'Play Console'} "
                "locale code")
    if bad_locales and not a.allow_any_locale:
        print(json.dumps({"applied": False, "invalid_locales": bad_locales}, indent=2, ensure_ascii=False))
        return 1
    blocked = {}
    for l in listings:
        crit = lint_ok(l)
        if crit:
            blocked[f"{l['platform']}/{l.get('locale')}"] = [c["message"] for c in crit]
    if blocked and not a.force:
        print(json.dumps({"applied": False, "blocked_by_lint": blocked}, indent=2))
        return 1
    ignored = sorted({k for l in listings for k in l if str(k).startswith("_")})
    listings = [strip_private(l) for l in listings]
    target = Path(a.target)
    if target.suffix == ".json":
        changes = apply_eas(listings, target, a.dry_run)
    elif target.is_dir() and is_gpp_dir(target):
        changes = apply_gpp(listings, target, a.dry_run)
    else:
        changes = apply_fastlane(listings, target, a.dry_run)
    for c in changes:
        print(c)
    summary = {"applied": not a.dry_run, "files_changed": len(changes)}
    if ignored:
        summary["ignored_keys"] = ignored
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

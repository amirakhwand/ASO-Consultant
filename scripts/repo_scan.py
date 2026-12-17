#!/usr/bin/env python3
"""Scan an app's source repository for everything ASO-relevant that can be
fixed in code, and report what's missing.

  repo_scan.py /path/to/app/repo [--json]

Detects
  * project type: iOS (Xcode), Android (Gradle), Flutter, React Native, Expo,
    Kotlin Multiplatform, Unity, Capacitor/Ionic
  * store metadata sources: fastlane (deliver/supply), Expo/EAS metadata
    (store.config.json), App Store Connect / Play API scripts
  * in-app review prompts: SKStoreReviewController / AppStore.requestReview /
    RequestReviewAction, Play In-App Review (ReviewManager), Flutter
    in_app_review, react-native store-review, expo-store-review
  * localization coverage: .lproj / .xcstrings / values-xx / ARB / i18n json
  * display name (CFBundleDisplayName / android:label) and length
  * deep links: Associated Domains, apple-app-site-association,
    Android App Links (autoVerify), assetlinks.json
  * web: Smart App Banner meta, schema.org MobileApplication JSON-LD, store badges
  * Android app size levers: minifyEnabled/R8, shrinkResources, App Bundle
  * analytics/attribution SDKs (to judge whether CVR can be measured)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aso_common import emit  # noqa: E402

SKIP_DIRS = {".git", "node_modules", "Pods", "build", ".gradle", "DerivedData", ".dart_tool", "vendor",
             ".build", "Carthage", ".idea", ".venv", "venv", "dist", ".next", ".expo", "Library", "Temp"}
TEXT_EXT = {".swift", ".m", ".mm", ".h", ".kt", ".kts", ".java", ".dart", ".js", ".jsx", ".ts", ".tsx",
            ".gradle", ".xml", ".plist", ".json", ".html", ".htm", ".yml", ".yaml", ".rb", ".cs",
            ".entitlements", ".xcstrings", ".strings", ".arb", ".properties", ".md", ".txt", ""}
MAX_FILES = 25000
MAX_SIZE = 1_500_000

PATTERNS = {
    "review_prompt_ios": r"SKStoreReviewController|requestReview\(|RequestReviewAction|\.requestReview\b|AppStore\.requestReview",
    "skstorereview_deprecated": r"SKStoreReviewController",
    "review_from_button": r"(Button|onClick|onPressed|IBAction|setOnClickListener)[^\n]{0,120}(requestReview|launchReviewFlow|InAppReview\.instance\.requestReview)",
    "custom_review_dialog": r"(Rate (us|this app)|Enjoying [A-Z][\w ]{0,30}\?|Do you (like|love|enjoy))",
    "target_sdk": r"targetSdk(Version)?\s*(=)?\s*(\d+)",
    "accessibility": r"accessibilityLabel|contentDescription|Semantics\(|accessibilityHint|AccessibilityInfo",
    "engage_sdk": r"com\.google\.android\.engage",
    "app_intents": r"import AppIntents|AppShortcutsProvider",
    "review_prompt_android": r"ReviewManagerFactory|requestReviewFlow|launchReviewFlow|com\.google\.android\.play:review",
    "review_prompt_cross": r"in_app_review|InAppReview\.instance|react-native-in-app-review|expo-store-review|StoreReview\.requestReview|react-native-rate|@capacitor-community/in-app-review",
    "review_deeplink_write": r"action=write-review|itms-apps://.*review|market://details",
    "associated_domains": r"com\.apple\.developer\.associated-domains|applinks:",
    "android_app_links": r"android:autoVerify=\"true\"",
    "smart_app_banner": r"<meta\s+name=[\"']apple-itunes-app[\"']",
    "schema_mobile_app": r"\"@type\"\s*:\s*\"(MobileApplication|SoftwareApplication)\"",
    "store_badge_link": r"apps\.apple\.com/|play\.google\.com/store/apps/details",
    "analytics_sdk": r"FirebaseAnalytics|firebase_analytics|@react-native-firebase/analytics|Amplitude|Mixpanel|AppsFlyer|Adjust\b|Branch\b|Singular|PostHog|Segment|TelemetryDeck|RevenueCat",
    "crash_sdk": r"Crashlytics|Sentry|Bugsnag|Instabug|Embrace|Datadog",
    "skadnetwork": r"SKAdNetworkItems|SKAdNetworkIdentifier",
    "minify_on": r"(minifyEnabled|isMinifyEnabled)\s*(=)?\s*true",
    "shrink_resources": r"(shrinkResources|isShrinkResources)\s*(=)?\s*true",
    "android_bundle": r"bundleRelease|bundle\s*\{|\.aab\b",
    "privacy_manifest": r"NSPrivacyAccessedAPITypes|NSPrivacyTracking",
}


def walk(root: Path):
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") or d in (".well-known",)]
        for fn in filenames:
            p = Path(dirpath) / fn
            count += 1
            if count > MAX_FILES:
                return
            yield p


def scan(root: Path) -> Dict:
    root = root.resolve()
    hits: Dict[str, List[str]] = defaultdict(list)
    files = defaultdict(list)
    loc_ios, loc_android, loc_other = set(), set(), set()
    display_names = []
    for p in walk(root):
        rel = str(p.relative_to(root))
        name = p.name
        low = rel.lower()
        # project markers
        if name.endswith(".xcodeproj") or name == "project.pbxproj":
            files["xcode"].append(rel)
        if name in ("build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts"):
            files["gradle"].append(rel)
        if name == "pubspec.yaml":
            files["flutter"].append(rel)
        if name == "package.json" and "node_modules" not in rel:
            files["package_json"].append(rel)
        if name in ("app.json", "app.config.js", "app.config.ts", "eas.json"):
            files["expo"].append(rel)
        if name == "store.config.json":
            files["eas_metadata"].append(rel)
        if name in ("Fastfile", "Deliverfile", "Supplyfile", "Appfile"):
            files["fastlane"].append(rel)
        if "fastlane/metadata" in low and name in ("name.txt", "title.txt", "keywords.txt", "subtitle.txt",
                                                    "short_description.txt", "full_description.txt"):
            files["fastlane_metadata"].append(rel)
        if "/play/listings/" in "/" + rel and name in ("title.txt", "short-description.txt", "full-description.txt"):
            files["gpp_metadata"].append(rel)
        if name == "ProjectSettings.asset":
            files["unity"].append(rel)
        if name in ("capacitor.config.json", "capacitor.config.ts"):
            files["capacitor"].append(rel)
        if name == "apple-app-site-association":
            files["aasa"].append(rel)
        if name == "assetlinks.json":
            files["assetlinks"].append(rel)
        if name == "AndroidManifest.xml":
            files["android_manifest"].append(rel)
        if name == "Info.plist":
            files["info_plist"].append(rel)
        if name.endswith(".entitlements"):
            files["entitlements"].append(rel)
        if name == "PrivacyInfo.xcprivacy":
            files["privacy_manifest"].append(rel)
        if name.endswith(".html") and ("public" in low or "web" in low or "site" in low or "docs" in low or name == "index.html"):
            files["web_html"].append(rel)
        # localization
        m = re.search(r"([A-Za-z_-]+)\.lproj/", rel)
        if m and m.group(1) != "Base":
            loc_ios.add(m.group(1))
        m = re.search(r"/values-([a-z]{2}(-r[A-Z]{2})?|b\+[A-Za-z+]+)/strings\.xml$", rel)
        if m:
            loc_android.add(m.group(1))
        m = re.search(r"(?:^|/)(?:intl_|app_)([a-z]{2}(?:_[A-Z]{2})?)\.arb$", rel)
        if m:
            loc_other.add(m.group(1))
        m = re.search(r"(?:locales?|i18n|translations)/([a-z]{2}(?:[-_][A-Za-z]{2})?)(?:\.json|/)", rel)
        if m:
            loc_other.add(m.group(1))
        # content scan
        if p.suffix.lower() not in TEXT_EXT:
            continue
        try:
            if p.stat().st_size > MAX_SIZE:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if name.endswith(".xcstrings"):
            try:
                data = json.loads(text)
                for entry in data.get("strings", {}).values():
                    loc_ios.update((entry.get("localizations") or {}).keys())
            except ValueError:
                pass
        for key, pat in PATTERNS.items():
            if len(hits[key]) < 8 and re.search(pat, text):
                hits[key].append(rel)
        if name == "Info.plist":
            m = re.search(r"<key>CFBundleDisplayName</key>\s*<string>([^<]*)</string>", text)
            if m:
                display_names.append({"file": rel, "platform": "ios", "value": m.group(1)})
        if name == "strings.xml" and "/values/" in rel:
            m = re.search(r'<string name="app_name"[^>]*>([^<]*)</string>', text)
            if m:
                display_names.append({"file": rel, "platform": "android", "value": m.group(1)})

    kinds = []
    pkg_text = ""
    for pj in files["package_json"][:5]:
        try:
            pkg_text += (root / pj).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            pass
    if files["flutter"]:
        kinds.append("flutter")
    if "react-native" in pkg_text:
        kinds.append("react-native")
    if '"expo"' in pkg_text or files["expo"]:
        kinds.append("expo")
    if files["capacitor"]:
        kinds.append("capacitor")
    if files["unity"]:
        kinds.append("unity")
    if files["xcode"] or files["info_plist"]:
        kinds.append("ios-native")
    if files["gradle"] or files["android_manifest"]:
        kinds.append("android-native")
    has_ios = any(k in kinds for k in ("ios-native", "flutter", "react-native", "expo", "capacitor", "unity"))
    has_android = any(k in kinds for k in ("android-native", "flutter", "react-native", "expo", "capacitor", "unity"))

    findings = []

    def add(sev, fid, msg, fix, auto=False, evidence=None):
        findings.append({"severity": sev, "id": fid, "message": msg, "fix": fix,
                         "auto_fixable": auto, "evidence": evidence})

    if not kinds:
        add("info", "project.not_found", "No iOS/Android/cross-platform app project detected at this path.",
            "Point repo_scan.py at the app's repository root. Store-side checks still work without it.")
        return {"root": str(root), "project_types": [], "files": {k: v[:20] for k, v in files.items() if v},
                "signals": {k: v for k, v in hits.items() if v},
                "localizations": {"ios": sorted(loc_ios), "android": sorted(loc_android), "other": sorted(loc_other)},
                "display_names": display_names, "findings": findings}
    # review-prompt anti-patterns (Apple 5.6.1, Google In-App Review API rules)
    gating = []
    for rel in (hits["review_prompt_ios"] + hits["review_prompt_android"] + hits["review_prompt_cross"])[:20]:
        try:
            txt = (root / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if re.search(r"\b(are you enjoying|enjoying|do you (like|love|enjoy)|happy with|like using|rate us 5)"
                     r"\b[^\"\n]{0,40}\?", txt, re.I):
            gating.append(rel)
    if gating:
        add("critical", "reviews.sentiment_gating",
            "Review prompt appears to be gated by a sentiment question ('Enjoying the app?').",
            "Google's In-App Review API forbids asking any opinion question before or while showing the review "
            "card; Apple treats 'filtered' feedback as review manipulation. Trigger the native prompt from "
            "engagement signals (sessions, completed tasks) only, and keep a separate non-gating feedback entry.",
            auto=True, evidence=gating)
    if hits["skstorereview_deprecated"]:
        add("low", "reviews.deprecated_api", "SKStoreReviewController is deprecated (iOS 18).",
            "Use AppStore.requestReview(in:) or SwiftUI @Environment(\\.requestReview).", auto=True,
            evidence=hits["skstorereview_deprecated"][:5])
    if hits["review_from_button"]:
        add("high", "reviews.prompt_from_button", "Native review prompt appears to be triggered from a button.",
            "Apple: avoid requesting a review as the result of a user action; Google: don't put the In-App Review "
            "API behind a call-to-action. For a 'Rate us' button, open the store page instead "
            "(iOS: apps.apple.com/app/idID?action=write-review; Android: market://details?id=PKG).",
            auto=True, evidence=hits["review_from_button"][:5])
    for rel in files["gradle"][:10]:
        try:
            txt = (root / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        m = re.search(r"targetSdk(?:Version)?\s*=?\s*(\d+)", txt)
        if m and int(m.group(1)) < 36:
            add("critical", "android.target_sdk", f"targetSdk {m.group(1)} in {rel}.",
                "Google Play requires new apps and updates to target API 36 since Aug 31, 2026 (API 37 from "
                "Aug 2027); apps below 35 are hidden from new users on newer Android versions.",
                auto=True, evidence={"file": rel, "targetSdk": int(m.group(1))})
    any_review = hits["review_prompt_ios"] or hits["review_prompt_android"] or hits["review_prompt_cross"]
    if not any_review:
        add("high", "reviews.no_in_app_prompt",
            "No in-app review prompt found.",
            "Ratings volume and recency drive both ranking and conversion. Add the native prompt "
            "(SKStoreReviewController/RequestReviewAction on iOS, Play In-App Review API on Android) after a "
            "success moment, never on first launch, never gated on sentiment. See references/ratings-reviews.md.",
            auto=True)
    else:
        if has_ios and not (hits["review_prompt_ios"] or hits["review_prompt_cross"]):
            add("high", "reviews.no_ios_prompt", "No iOS review prompt found.", "Add RequestReviewAction / requestReview.", True)
        if has_android and not (hits["review_prompt_android"] or hits["review_prompt_cross"]):
            add("high", "reviews.no_android_prompt", "No Play In-App Review flow found.",
                "Add com.google.android.play:review and launchReviewFlow at a success moment.", True)
    if not (files["fastlane_metadata"] or files["eas_metadata"] or files["gpp_metadata"]):
        add("medium", "metadata.not_in_repo",
            "Store metadata isn't version-controlled (no fastlane metadata or EAS store.config.json).",
            "Put listing text in the repo (`fastlane deliver download_metadata` / `fastlane supply init`, "
            "Gradle Play Publisher `bootstrapListing`, or `eas metadata:pull`) so every change is reviewable, "
            "diffable and testable with metadata_lint.py.",
            auto=True)
    if has_ios and not hits["associated_domains"]:
        add("low", "deeplinks.ios_associated_domains", "No Associated Domains / universal links.",
            "Universal links let web pages, ads and custom product pages open specific screens; needed for "
            "CPP deep links and web-to-app flows.", auto=True)
    if has_android and not hits["android_app_links"]:
        add("low", "deeplinks.android_app_links", "No verified Android App Links (autoVerify).",
            "Add intent filters with android:autoVerify=\"true\" and publish /.well-known/assetlinks.json; used by "
            "custom store listing deep links and Google search app results.", auto=True)
    if files["web_html"] and has_ios and not hits["smart_app_banner"]:
        add("low", "web.smart_app_banner", "Website HTML found but no Smart App Banner.",
            "Add <meta name=\"apple-itunes-app\" content=\"app-id=YOUR_ID\"> to key pages.", auto=True,
            evidence=files["web_html"][:5])
    if files["web_html"] and not hits["schema_mobile_app"]:
        add("low", "web.schema", "No schema.org MobileApplication/SoftwareApplication JSON-LD on the website.",
            "Add JSON-LD so search engines and AI assistants can identify the app, its OS, rating and store URLs.",
            auto=True, evidence=files["web_html"][:5])
    if has_android and files["gradle"] and not hits["minify_on"]:
        add("medium", "android.size.minify", "R8 minification not enabled for release.",
            "Enable isMinifyEnabled/isShrinkResources in the release build type. Smaller downloads convert better, "
            "especially on cellular and in emerging markets.", auto=True)
    if not hits["analytics_sdk"]:
        add("info", "measure.no_analytics", "No analytics/attribution SDK detected.",
            "Store consoles show store-side conversion, but you need in-app retention data to judge whether new "
            "keywords bring the right users.")
    if not hits["crash_sdk"]:
        add("medium", "quality.no_crash_reporting", "No crash reporting SDK detected.",
            "Google Play reduces visibility above 1.09% user-perceived crash rate / 0.47% ANR rate; crashes also "
            "cause 1-star reviews. Add Crashlytics/Sentry and watch Android vitals.")
    for d in display_names:
        if len(d["value"]) > 12 and not d["value"].startswith("@"):
            add("low", "display_name.truncated", f"Home-screen name '{d['value']}' ({len(d['value'])} chars) "
                "will truncate under the icon.",
                "Keep the on-device display name short (~12 chars); keywords belong in the store title, not here.",
                auto=True, evidence=d)
    ios_locs = sorted(loc_ios)
    and_locs = sorted(loc_android)
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
    if len(ios_locs) + len(and_locs) + len(loc_other) == 0:
        add("medium", "l10n.none", "App UI is not localized.",
            "Localized listings are the largest cheap ASO lever; localizing the app itself keeps conversion and "
            "ratings up in those markets. Start with the top revenue/download markets.")

    return {
        "root": str(root),
        "project_types": kinds,
        "files": {k: v[:20] for k, v in files.items() if v},
        "signals": {k: v for k, v in hits.items() if v},
        "localizations": {"ios": ios_locs, "android": and_locs, "other": sorted(loc_other)},
        "display_names": display_names,
        "findings": sorted(findings, key=lambda x: order[x["severity"]]),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = scan(Path(a.root))
    if a.json:
        emit(res)
    else:
        print("project:", ", ".join(res["project_types"]) or "unknown")
        print("localizations:", res["localizations"])
        for fnd in res["findings"]:
            auto = " (auto-fixable)" if fnd["auto_fixable"] else ""
            print(f"[{fnd['severity'].upper():6}] {fnd['id']}{auto}: {fnd['message']}\n          -> {fnd['fix']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

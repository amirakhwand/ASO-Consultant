---
name: aso-fix
description: "Apply every auto-fixable App Store Optimization improvement directly in an app's repository: scaffold or update fastlane/EAS store metadata with lint-clean optimized text, implement a policy-compliant in-app review prompt, remove sentiment gating, add universal links / Android App Links files, Smart App Banner and MobileApplication JSON-LD on the website, R8/target SDK fixes, short display name. Use for '/aso fix', 'apply the ASO fixes', 'fix my app's ASO in code'."
user-invocable: true
argument-hint: "<repo path>"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
  category: marketing
---

# Apply ASO Fixes in the Repo

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `fix-recipes.md` and `policy-guardrails.md`.

## Steps
1. `repo_scan.py <repo>` → project types, signals, findings with `auto_fixable: true`.
2. If an audit exists (`<app>-aso/proposals/`), use its verified proposals; otherwise run `aso-metadata` / `aso-keywords` quickly for the listing text.
3. Plan the change list and show it to the user (files, what/why). Confirm unless the user already said to apply.
4. Apply, in this order, each as a focused change:
   1. **Metadata files** — `metadata_apply.py --dry-run`, then apply (scaffold if missing).
   2. **Review prompt** — remove gating, replace deprecated API (keep the `#available(iOS 16, *)` fallback when the deployment target is below 16; record successes in the success action, not on view appear), add success-moment policy + calls at 1-3 real success points, add "Rate us" (store link) + "Send feedback" entries if a settings screen exists.
   3. **Deep links** — entitlements/intent filters + `.well-known` files if the repo hosts the website; otherwise generate the files into `aso/well-known/` and tell the user where to host them.
   4. **Website** — Smart App Banner meta, JSON-LD (real ratings only), store badges with campaign params. Check before and after with `web_check.py <url> --html-file <built page>`.
   5. **Android build** — R8/shrinkResources, targetSdk ≥ 36 (check compile issues), App Bundle.
   6. **Display name** — shorten if truncated (ask first: it is user-visible branding).
5. Verify: run the project's build/lint/tests if available (`xcodebuild`, `./gradlew assembleDebug lint`, `flutter analyze`, `npm test`) — report results faithfully. Re-run `repo_scan.py` and `metadata_lint.py` to show before/after.
6. Summarize changed files; do not commit/push unless asked. List the manual steps that remain (store console actions) with exact paths.

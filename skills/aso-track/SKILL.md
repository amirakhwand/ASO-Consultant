---
name: aso-track
description: "Track App Store / Google Play ASO over time: save a baseline of keyword ranks, rating, rating count, and current metadata, then compare later snapshots to measure the effect of metadata or creative changes. Use for '/aso track baseline', '/aso track compare', 'did my ASO changes work'."
user-invocable: true
argument-hint: "baseline|compare <target> [terms]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
  category: marketing
---

# ASO Tracking

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

## baseline
1. Terms: from `proposals/keyword-plan.json` `tracking_set`, or the user's list (30-100 per locale ideal; respect rate limits — ~3 s between iOS calls).
2. Save to `aso-tracking/<platform>-<id>/<YYYY-MM-DD>.json`:
   - `store_fetch.py rank --platform ios --app <id> --terms "<...>" --country <cc> --out <snapshot>` (rows with `status: error` are failed requests: re-run those terms rather than recording them as "not ranked")
   - `store_fetch.py ios-lookup --id <id>` → rating, rating_count, version, title, description hash
   - Android: `rank --platform android --app <pkg>` + `play-details`
   - Current metadata files (copy of fastlane metadata) and a note of what changed and when it shipped.
3. Ask the user to also export: App Store Connect conversion by source, Play Console CTR + search terms for the same date range.

## compare
Load the two most recent snapshots (or named dates) and report per term: rank before → after (Δ), newly ranking / dropped terms, rating & count delta, and whether the change window is long enough (iOS ≥ 2-4 weeks after approval; Play ≥ 14-21 days). Call out confounders (featuring, paid bursts, seasonality, store algorithm news). Recommend keep / revert / iterate per change.

Note: public search endpoints (iTunes Search API) only approximate App Store search order (results are personalized and ads sit above organic results); treat ±2 positions as noise. Compare `status: ok` rows only.

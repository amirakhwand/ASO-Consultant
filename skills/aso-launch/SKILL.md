---
name: aso-launch
description: "Pre-launch App Store Optimization for a new iOS or Android app: naming and keyword strategy before the first submission, package/bundle name, category choice, listing copy, screenshot plan, pre-orders/pre-registration, review prompt in v1, deep links, landing page, featuring nomination timing, and a launch-week velocity plan. Use for 'launching an app', 'new app ASO', '/aso launch'."
user-invocable: true
argument-hint: "<repo or app idea>"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# Pre-Launch ASO

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

## Checklist (produce `aso-launch-plan.md`)
1. **Positioning & name**: brand + primary keyword pattern; check name availability/similar names (`store_fetch.py ios-search --term "<name>"`, `play-search`); ensure the on-device display name is short.
2. **Identifiers**: Play package name is permanent — descriptive is fine (weak signal); never change later. iOS bundle ID likewise.
3. **Keywords**: run `aso-keywords` with long-tail focus (new apps cannot win head terms yet).
4. **Category**: most relevant; consider chart competition; iOS secondary category.
5. **Listing copy**: `aso-metadata` for both stores; lint-clean.
6. **Creatives**: `aso-creatives` brief; Play feature graphic (required), ≥4 screenshots ≥1080px; iOS required sizes; plan dark-mode and large-screen sets.
7. **v1 code**: review prompt policy, crash reporting, deep links, analytics with source attribution (`fix-recipes.md`).
8. **Pre-launch demand**: Apple pre-order (2-180 days), Play pre-registration (≤90 days, pre-reg CSL + promotional content), waitlist/landing page, TestFlight/Play open testing.
9. **Featuring**: Apple nomination (App Launch) ≥3 weeks ahead (ideally 2-3 months), Play promotional content ≥14 days ahead.
10. **Launch week velocity**: concentrate installs (community, PR, creators, paid burst, email) into the same days — chart rank follows velocity; prepare an in-app event / promotional content for launch week; reply to every early review.
11. **Baseline & cadence**: `/aso track baseline` on day 1; iterate keywords every 4-6 weeks.

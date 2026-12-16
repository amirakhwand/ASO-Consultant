---
name: aso-audit
description: "Full App Store Optimization audit for an iOS and/or Google Play app: fetches store data once, runs parallel specialist subagents (keywords, iOS metadata, Play metadata, competitors, creatives, ratings, localization, technical quality, growth levers, off-store), verifies every proposal against store policy, applies safe fixes in the repo on request, and produces a scored report plus action plan. Use for 'audit my app', 'why isn't my app ranking', 'improve my installs', or '/aso audit'."
user-invocable: true
argument-hint: "<app store id/url | play package/url | repo path> [markets]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# Full ASO Audit

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.
Output directory: `<app-slug>-aso/`, created in the current working directory (or inside the repo under `aso/` if the user wants it committed).

```
<app>-aso/
  meta.json            app, platforms, ids, markets, competitors, goals, data_sources, unavailable
  raw/                 fetched data, shared by every agent (fetch once)
  findings/<agent>.json + .md
  proposals/           listing proposals (JSON), caption sets, briefs, code patches
  ASO-REPORT.md  ACTION-PLAN.md  aso-report.html  audit-data.json
```

## Stage 0: Intake & fetch once
1. Establish the intake facts from the `aso` hub skill. Write them to `meta.json`. Keep going without optional data, but record each gap in `meta.unavailable`.
2. Fetch and save to `raw/`. Run each script call once; if a host is blocked, note it and use WebFetch of the public page as a fallback.
   - **iOS:**
     - `store_fetch.py ios-lookup --id <ID> --country <cc> --out raw/ios-lookup.json`
     - `ios-page --id <ID> --out raw/ios-page.json` (subtitle)
     - `ios-reviews --id <ID> --pages 10 --out raw/ios-reviews.json`
   - **Android:**
     - `store_fetch.py play-details --id <pkg> --out raw/play-details.json`
     - Ask for a Play Console reviews CSV if review analysis matters.
   - **Repo** (if given):
     - `repo_scan.py <repo> --json > raw/repo-scan.json`
     - If fastlane or EAS metadata exists: `metadata_lint.py <metadata dir> --json > raw/lint-repo.json`. These files are the source of truth for the user's *current* hidden fields (the iOS keyword field and Play short description aren't public).
   - **iOS keyword field:** it isn't public. Get it from repo metadata, the user, or the App Store Connect API. If it's unavailable, the keyword agent proposes one from scratch.
   - **Competitor seeds:** for 2–3 core terms, run `store_fetch.py competitors --platform <p> --term "<term>" --limit 10 --out raw/competitors-<p>-<term>.json`.
3. Build a normalized current listing per platform and locale at `raw/listing.<platform>.<locale>.json`. Use the schema from `examples/listing.*.json`: fields `title`, `subtitle`, `keywords`, `promotional_text`, `short_description`, `description`, `whats_new`, `developer_name`.

## Stage 1: Parallel specialists
Launch these **in one message** so they run concurrently. Pass each one `output_dir`, the platforms, the markets, the raw file paths, and the specific question it owns. Each agent writes `findings/<agent>.json` (schema: `references/scoring-rubric.md`) plus a short `.md`, and puts concrete proposals in `proposals/`.

| Agent | Category | Skip when |
|---|---|---|
| `aso-keyword-strategist` | keywords | never |
| `aso-ios-metadata` | metadata | no iOS app |
| `aso-play-metadata` | metadata | no Android app |
| `aso-competitor-intel` | (feeds keywords/creatives) | never |
| `aso-creative-director` | creatives | never |
| `aso-ratings-reviews` | ratings | pre-launch (then: prompt implementation only) |
| `aso-localization` | localization | never |
| `aso-technical-quality` | quality | never (store-only data if no repo) |
| `aso-growth-levers` | growth | never |
| `aso-offstore` | offstore | never |

Dependencies: the metadata agents need the keyword strategy. Two ways to handle this:
- **(a)** Run `aso-keyword-strategist` and `aso-competitor-intel` first (in parallel), then launch the rest.
- **(b)** Launch everyone together, and tell the metadata agents to read `proposals/keyword-plan.json` when it appears, otherwise derive their own targets.

Prefer (a) when the iOS keyword field or the Play title is being rewritten.

## Stage 2: Verify (always)
Run `aso-verifier` on `proposals/` and `findings/`. It:
- runs `metadata_lint.py` on every proposed listing (must have zero critical findings)
- checks each proposal against `policy-guardrails.md`
- checks that every finding has evidence and keyword claims are backed by data
- removes or repairs anything that fails

Only verified proposals move forward.

## Stage 3: Apply safe fixes (when the user asked for fixes, or after confirming)
- **Metadata files:**
  - `metadata_apply.py --proposal proposals/listing.<p>.<locale>.json --target <repo>/fastlane/metadata --dry-run`
  - Show the diff, then apply.
  - If the repo has no metadata files, offer to scaffold them (`fix-recipes.md` §1).
- **Code fixes from `fix-recipes.md`:**
  - review prompt at success moments (remove sentiment gating)
  - deep-link files and entitlements
  - Smart App Banner and JSON-LD on the website
  - R8 and target SDK
  - short display name
  Follow the project's conventions, keep the build green (run the project's build or tests if available), and never commit or push unless asked.
- Mark each applied item `status: "fixed", owner: "auto-fixed"` in its findings file.
- **Never:** upload to the stores, post review replies, reset ratings, create CPPs, CSLs or experiments. These go into the action plan as manual steps with exact console paths.

## Stage 4: Report
1. `report.py --audit-dir <app>-aso --app "<App name>" --platforms "iOS, Android" --markets "US, ..."`
2. Read the generated `ASO-REPORT.md` and fix any obvious formatting gaps.
3. Reply to the user with:
   - **ASO Health Score** and grade, plus the per-category table
   - **Top 5 actions**, ranked by impact over effort. Each one says what, why (with evidence) and expected effect.
   - **What was already fixed** in the repo (files changed)
   - **What you need to do manually**, with exact steps: e.g. "App Store Connect → your app → [version] → App Store tab → Keywords → paste …"
   - **Proposed new metadata**, side by side with the current values and character counts
   - **What more data would sharpen this** (exports, API keys)
   - **Measurement plan:** baseline saved (`/aso track baseline`), recheck date
4. Offer next steps: apply fixes, produce the screenshot brief, set up rank tracking.

## Quality bar
- Every recommendation names the exact field, the current value, the proposed value, and the reason.
- New copy is written out in full and fits the limits (show the counts).
- Separate Official facts from Industry heuristics when you justify a recommendation.
- Don't recommend more than the team can do in a month. Rank everything else into a backlog.

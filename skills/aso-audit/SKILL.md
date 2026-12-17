---
name: aso-audit
description: "Full App Store Optimization audit for an iOS and/or Google Play app: fetches store data once, runs parallel specialist subagents (keywords, iOS metadata, Play metadata, competitors, creatives, ratings, localization, technical quality, growth levers, off-store), verifies every proposal against store policy, applies safe fixes in the repo on request, and produces a scored report plus action plan. Use for 'audit my app', 'why isn't my app ranking', 'improve my installs', or '/aso audit'."
user-invocable: true
argument-hint: "<app store id/url | play package/url | repo path> [markets]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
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
   - **Default `unavailable` for a store-only audit:** only `"keyword field (private)"` and `"App Store Connect / Play Console analytics"`. Promotional text is **not** unavailable: the product page shows it when it is set (`ios-page` returns `promotional_text`). Add other items only when a fetch actually failed or a host was blocked (name the host).
2. **Network preflight** (before fetching): try one cheap request per host the audit needs: `itunes.apple.com`, `apps.apple.com`, `play.google.com`, and the image CDNs `is1-ssl.mzstatic.com` … `is5-ssl.mzstatic.com` and `play-lh.googleusercontent.com` (e.g. `curl -sI -L -o /dev/null -w '%{http_code}' <url>`; use `-L`, because `apps.apple.com/<cc>/app/id<N>` redirects to the slugged URL). Write the result to `meta.json` → `network`. If a host is blocked, add it to `meta.unavailable` and tell each affected agent in its prompt (e.g. the creative director when the image CDN is blocked). That agent writes one `info` finding up front naming the blocked host and scores only what it can assess (`scoring-rubric.md`, not-assessable rule) instead of rediscovering the block.
3. Fetch and save to `raw/`. Run each script call once; Apple 403/429 responses are retried with backoff by the scripts. If a host is blocked, note it and use WebFetch of the public page as a fallback. Use `--out` for large outputs: the script writes the file and prints a one-line summary.
   - **iOS:**
     - `store_fetch.py ios-lookup --id <ID> --country <cc> --out raw/ios-lookup.json`
     - `ios-page --id <ID> --country <cc> --out raw/ios-page.json`: subtitle (null + `subtitle_is_category` when the page shows the category name), rating and histogram, promotional text, IAPs, privacy and accessibility labels, age rating, version history, developer links, in-app events, screenshots per `mediaType`. Agents read these fields from this file instead of grepping HTML.
     - `ios-locales --id <ID> --country <cc> --out raw/ios-locales-<cc>.json`: which additional languages have a live listing (`is_fallback: false`) vs. free overflow slots
     - `ios-reviews --id <ID> --pages 10 --out raw/ios-reviews.json` (10 pages; agents must not overwrite this file)
   - **Android:**
     - `store_fetch.py play-details --id <pkg> --out raw/play-details.json`
     - Ask for a Play Console reviews CSV if review analysis matters.
   - **Repo** (if given):
     - `repo_scan.py <repo> --json > raw/repo-scan.json`
     - If fastlane or EAS metadata exists: `metadata_lint.py <metadata dir> --json > raw/lint-repo.json`. These files are the source of truth for the user's *current* hidden fields (the iOS keyword field and Play short description aren't public).
   - **iOS keyword field:** it isn't public. Get it from repo metadata, the user, or the App Store Connect API. If it's unavailable, the keyword agent proposes one from scratch.
   - **Competitor seeds:** `store_fetch.py competitors --platform <p> --terms "<t1>,<t2>,<t3>" --min-terms 2 --exclude-id <your id> --limit 10 [--with-subtitle] --out raw/competitors-<p>.json` (merged list with `_terms {term: rank}`, your own app removed).
4. Build a normalized current listing per platform and locale at `raw/listing.<platform>.<locale>.json`: `store_fetch.py ios-listing --id <ID> --country <cc> --out raw/listing.ios.<locale>.json` (or `play-listing`), or repo metadata. Schema from `examples/listing.*.json`: fields `title`, `subtitle`, `keywords`, `promotional_text`, `short_description`, `description`, `whats_new`, `developer_name`. A listing built from the store carries `_source: "store"` and `_unavailable: ["keywords", ...]`; lint then reports the keyword field as not visible (info), not as missing.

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

### Ownership: who reports what (others cross-reference, never duplicate)
| Topic | Owner | Others |
|---|---|---|
| Keyword score and keyword plan | `aso-keyword-strategist` | `aso-competitor-intel` adds keyword findings **without a score** |
| Name/subtitle choice | `aso-keyword-strategist` (measured plan) | metadata agents adopt it; alternatives become staged tests |
| Policy issues in the live description and other live metadata | `aso-ios-metadata` / `aso-play-metadata` | `aso-verifier` cross-refs only; adds a live-listing issue only if no agent reported it |
| Screenshot content, captions, competitor creative grid (`raw/creative-grid.json`) | `aso-creative-director` | `aso-competitor-intel` links to the grid |
| Accessibility labels, device-set coverage (6.9"/6.5"/iPad/Duo sets), crash data, release cadence | `aso-technical-quality` | creatives note screenshot *content* only |
| Version regressions as a review theme | `aso-ratings-reviews` | quality uses crash data, not review themes |
| Listing proposals (`proposals/listing.*.json`) | metadata and localization agents | `aso-offstore` writes only web artifacts under `proposals/web/` |

When two agents could raise the same issue, give the finding a shared `key` (e.g. `"metadata.privacy_note_contradiction"`); `report.py` keeps the owner's finding and turns the others into cross-refs.

## Stage 2: Verify (always)
Run `aso-verifier` on `proposals/` and `findings/`. It:
- runs `metadata_lint.py` on every proposed listing (must have zero critical findings; overflow-locale listings with `--role overflow`, events/CPPs with `--kind`)
- checks each proposal against `policy-guardrails.md`
- checks that every finding has evidence and keyword claims are backed by data
- removes or repairs anything that fails
- never writes a score; it adds a finding only for a live-listing issue no other agent reported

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
1. `report.py --audit-dir <app>-aso --validate-only`: schema-check every `findings/*.json` and fix what it reports (missing fields, a score in `aso-verifier.json` or `aso-competitor-intel.json`, invalid severities).
2. `report.py --audit-dir <app>-aso --app "<App name>" --platforms "iOS, Android" --markets "US, ..."`. Always run it: the report files are part of the deliverable.
3. Read the generated `ASO-REPORT.md` and fix any obvious formatting gaps.
4. Reply to the user with:
   - **ASO Health Score** and grade, plus the per-category table
   - **Top 5 actions**, ranked by impact over effort. Each one says what, why (with evidence) and expected effect.
   - **What was already fixed** in the repo (files changed)
   - **What you need to do manually**, with exact steps: e.g. "App Store Connect → your app → [version] → App Store tab → Keywords → paste …"
   - **Proposed new metadata**, side by side with the current values and character counts
   - **What more data would sharpen this** (exports, API keys)
   - **Measurement plan:** baseline saved (`/aso track baseline`), recheck date
5. Offer next steps: apply fixes, produce the screenshot brief, set up rank tracking.

## Quality bar
- Every recommendation names the exact field, the current value, the proposed value, and the reason.
- New copy is written out in full and fits the limits (show the counts).
- Separate Official facts from Industry heuristics when you justify a recommendation.
- Don't recommend more than the team can do in a month. Rank everything else into a backlog.

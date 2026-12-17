---
name: aso
description: "App Store Optimization (ASO) for iOS App Store and Google Play: full audits with parallel specialist subagents, keyword research, metadata rewriting (title, subtitle, keyword field, short/full description), screenshot and icon strategy, ratings and review prompts, localization and cross-localization, custom product pages and store listing experiments, in-app events, featuring, AI-assistant discovery (Ask Play, Gemini, App Store tags), and fixes applied directly in the app repo (fastlane metadata, review prompt code, deep links). Triggers on: ASO, app store optimization, app store ranking, keywords for my app, App Store listing, Google Play listing, Play Store, subtitle, keyword field, short description, screenshots, app icon, conversion rate, installs, downloads, ratings, reviews, featuring, custom product page, store listing experiment."
user-invocable: true
argument-hint: "[command] [app id | package | store URL | repo path]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
  category: marketing
---

# ASO: App Store Optimization for iOS & Google Play

**Invocation:** `/aso <command> <target>`. The target can be an App Store ID or URL, a bundle ID, a Play package name or URL, a path to the app's repo, or any combination of these.

**Goal:** get the app **seen** (rank for relevant searches, charts, featuring and AI surfaces) and **chosen** (the icon, screenshots, copy and rating convince people to install). Fix what can be fixed in the repo. For everything else, give precise, prioritized instructions.

**Runtime:** scripts are standard-library Python 3.8+ and need no install:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py" ...`
References live in `${CLAUDE_PLUGIN_ROOT}/references/`. Read only the ones the current task needs.

## Commands

| Command | What it does | Skill |
|---|---|---|
| `/aso audit <target>` | Full audit. Parallel specialist subagents, verifier pass, scored report, action plan, optional auto-fixes | `aso-audit` |
| `/aso keywords <target or seed terms>` | Keyword research: seeds, autocomplete, competitor gap, scoring, placement plan, iOS keyword field packing | `aso-keywords` |
| `/aso metadata <target> [ios\|android]` | Rewrite title, subtitle, keywords, promo text, short and full description, What's New. Lint, then write to repo files | `aso-metadata` |
| `/aso creatives <target>` | Icon, screenshot, video and feature-graphic audit; caption copy; slot-by-slot design brief; spec check | `aso-creatives` |
| `/aso reviews <target>` | Review mining, complaint themes, reply drafts, rating-prompt implementation | `aso-reviews` |
| `/aso competitors <target or term>` | Competitor set, keyword gap, positioning and creative teardown | `aso-competitors` |
| `/aso localize <target> [markets]` | Market prioritization, per-locale keywords, iOS cross-localization plan, localized metadata | `aso-localize` |
| `/aso fix <repo>` | Apply every auto-fixable item in the repo (metadata files, review prompt, deep links, web tags, build config) | `aso-fix` |
| `/aso experiments <target>` | A/B test plan (PPO, SLE), CPP/CSL map, in-app events and promotional content, featuring nomination draft | `aso-experiments` |
| `/aso launch <repo or idea>` | Pre-launch ASO checklist and launch-week plan | `aso-launch` |
| `/aso track baseline\|compare <target>` | Save and compare keyword ranks, rating and metadata snapshots | `aso-track` |
| `/aso offstore <target>` | Web landing page, AI-assistant discovery, deep links, paid/PR/social pointers | `aso-offstore` |

If the user just says "optimize my app" or "do ASO", run `/aso audit`.

## Intake: always establish these first
1. **Platforms:** iOS, Android, or both. **Identifiers:** App Store ID or URL, Play package. Find them in the repo (`PRODUCT_BUNDLE_IDENTIFIER`, `applicationId`) or with `store_fetch.py ios-lookup --bundle`.
2. **Released or pre-launch?** Pre-launch → `aso-launch`.
3. **Repo path**, if the user wants fixes applied in code.
4. **Target markets.** Default: US, plus the markets from the app's localizations.
5. **Known competitors** (2–5), the business model, and the main goal (installs, paying users, a specific audience).
6. Data the user can export (optional, much better): App Store Connect analytics, Play Console store performance (CTR, search terms), reviews CSV, Android vitals, Apple Ads keyword popularity.

Don't block on optional items. Proceed with what's available and list what more data would unlock.

## Operating principles
1. **Relevance first.** Never chase a keyword the app doesn't satisfy. Irrelevant traffic converts badly, and poor conversion lowers ranking.
2. **Visibility × conversion.** Every metadata recommendation is judged on both: will it rank, and will it make the right person tap Install?
3. **Evidence or nothing.** Quote the actual metadata, numbers and files. Label claims Official, Industry or Unverified, following the references. Never fabricate rankings, volumes or ratings. If a fetch fails, say so.
4. **Policy is a hard constraint.** Every proposal passes `references/policy-guardrails.md`, and `metadata_lint.py` must report zero critical findings.
5. **Fix vs. point.** Apply changes inside the repo: metadata files, code, web files. **Never** push to App Store Connect or Play Console, post review replies, or reset ratings without explicit approval. For console-only work, give exact step-by-step instructions.
6. **One change set at a time, measured.** Record a baseline (`/aso track baseline`) before shipping changes. Re-measure after 2–4 weeks.

## Routing to subagents
Specialist agents live in `${CLAUDE_PLUGIN_ROOT}/agents/`. When they're available, delegate in parallel (one message with multiple Agent calls). Otherwise run their instructions inline, one after another.

| Agent | Scope |
|---|---|
| `aso-keyword-strategist` | keyword universe, scoring, placement, iOS field packing, cross-locale overflow |
| `aso-ios-metadata` | App Store name, subtitle, keywords, promotional text, description, What's New, IAP and event names, policy |
| `aso-play-metadata` | Play title, short and full description, tags, policy, density, AI-surface readiness |
| `aso-competitor-intel` | top competitors per keyword, gap analysis, positioning, creative teardown |
| `aso-creative-director` | icon, screenshots, video, feature graphic, CPP/CSL creative, captions, specs |
| `aso-ratings-reviews` | rating health, review themes, reply drafts, prompt code |
| `aso-localization` | markets, per-locale keywords, cross-localization, localized assets |
| `aso-technical-quality` | vitals, target SDK, size, crash reporting, accessibility, deep links, release cadence |
| `aso-growth-levers` | CPP/CSL plans, A/B tests, in-app events, promotional content, featuring |
| `aso-offstore` | landing page, structured data, smart banner, AI discovery, paid/PR/social pointers |
| `aso-verifier` | adversarial check of every proposal against policy, limits and evidence |

## Reference index
- `ios-app-store.md`: Apple fields, limits, rules, screenshots, CPP/PPO, events, reviews, featuring
- `google-play.md`: Play fields, metadata policy, assets, CSL/experiments, LiveOps, vitals, analytics, AI surfaces
- `ranking-and-keywords.md`: ranking factors, keyword rules, research workflow, cadence, myths
- `conversion-creatives.md`: user behavior, icon, screenshot framework, captions, video, copy, benchmarks
- `ratings-reviews.md`: targets, prompt rules and trigger design, review analysis, replies
- `localization.md`: Apple storefront table, cross-localization, market prioritization
- `experiments-liveops.md`: A/B methodology, CPP/CSL mapping, events, seasonal calendar, featuring
- `offstore-ai-discovery.md`: GEO for apps, web → app, paid halo, pre-launch, social and PR
- `policy-guardrails.md`: what must never be recommended
- `fix-recipes.md`: code and file recipes for auto-fixes
- `scoring-rubric.md`: categories, weights, severity, finding schema
- `data-sources.md`: public endpoints, official APIs, exports

## Scripts
| Script | Purpose |
|---|---|
| `store_fetch.py` | iOS lookup, page (rating, promo text, IAPs, privacy/accessibility labels, versions, events, screenshots per device), listing, locales (live vs fallback), search, suggest, reviews and charts; Play details, listing, search and suggest; rank checks; merged competitor sets |
| `metadata_lint.py` | limits, policy and best-practice lint for JSON listings or fastlane dirs (`--keywords`, `--competitors`, `--brand`; `--role overflow`, `--kind event\|cpp\|promo-content`, `--extra-keywords` / `--extra-listing`, `--has-subscriptions`) |
| `keywords.py` | `pack` (iOS 100-byte field + phrase-aware overflow locales), `coverage` (`--ranks`), `density`, `extract` (competitor gap), `combos`, `score` (exclude / defend buckets), `estimate` (documented popularity/difficulty estimates) |
| `reviews_analyze.py` | themes, versions by date, monthly trend, regressions, policy signals, user language, reply queue (JSON or console CSV; `--max-rating N`) |
| `assets_check.py` | icon, screenshot and feature-graphic specs (iOS and Play); `--manifest` checks a live listing's sets without local files |
| `repo_scan.py` | project type, metadata sources, review-prompt correctness, deep links, web tags, target SDK, size config, localization |
| `metadata_apply.py` | write lint-clean proposals into fastlane or EAS metadata files (with diff, `--dry-run`; rejects invalid locale codes, skips `_` keys) |
| `report.py` | merge findings → ASO-REPORT.md, ACTION-PLAN.md, aso-report.html, audit-data.json (`--validate-only` to schema-check findings first) |
| `web_check.py` | marketing site: H1, Smart App Banner, JSON-LD types and ratings, badge links and campaign params, FAQ, AASA / assetlinks status, redirects and content type (static HTML, no JS) |

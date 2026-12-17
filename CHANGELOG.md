# Changelog

## 1.2.0 (2026-12-17)
Verified the remaining storefront and custom product page (CPP) data against Apple's pages, added installs for OpenAI Codex CLI and Google Gemini CLI, and rewrote the README.

**Data verification**
- `aso_common.IOS_STOREFRONT_LANGS` now covers all 175 App Store storefronts, taken from Apple's "App Store localizations" page (App Store Connect Help, Last-Modified 2026-12-11; 50 localizations). Every row was compared with Apple's table: 0 differences.
- Corrections: Egypt adds French (`en-GB`, `ar`, `fr-FR`); Uruguay defaults to English (UK) with Spanish (Mexico) as the additional language, as does Belize. The Vietnam and Arabic-only rows, formerly `[Unverified]`, match Apple's table.
- Norwegian: apps.apple.com uses `nb`; `web_to_asc_locale` maps it to the App Store Connect locale `no`.
- All 175 storefront IDs in `APPLE_STOREFRONTS` checked against Apple's store server (`meta.storefront` echoes the country for a valid ID and falls back to the US for an invalid one); all were already correct.
- `references/localization.md` §1: full table instead of the `[Unverified]` rows; corrected the overflow note (in PL, CZ, DK, FI, HU, RO, SK, SI, GR and HR, English (UK) is the default and the local language is the additional slot); the differences of the live apps.apple.com language menus are noted as observed, not official.
- CPP: Apple's 2.5-percentage-point / 156% / 1.6% sentence is now quoted verbatim in all three references and `docs/research`, without our earlier "referral and paid traffic, not search" reading (Apple gives no period or traffic mix). The 70-page limit, keyword assignment "from your latest approved app version", the five-first-time-downloads analytics threshold and the WWDC26 per-keyword tailored asset are labeled [Official] with URLs; "keyword-field terms only" stays [Industry]. CBS Sports (20%) and State of Survival (33% conversion, 14% cost per install, shown without a sign by Apple) are restated as Apple prints them.
- CPP keyword search placement is dated Oct 29, 2025 (Apple news), not July 2025 (third-party reports).
- New `tests/test_data_verification.py` locks in the storefront IDs, the language table and its agreement with `localization.md`.

**Multi-platform install**
- `install.sh --target claude|codex|gemini|all` (default `claude`, as before) and a matching `uninstall.sh`. Each target copies the skills and the shared `scripts/`, `references/`, `examples/` and `agents/` into the `aso` skill folder and replaces `${CLAUDE_PLUGIN_ROOT}` with that absolute path.
- Codex CLI: skills in `~/.agents/skills` (`CODEX_SKILLS_DIR`), specialists as agent role files `~/.codex/agents/aso-*.toml` (`CODEX_HOME`) with `name`, `description` and `developer_instructions`.
- Gemini CLI: skills in `~/.gemini/skills`, specialists in `~/.gemini/agents` without the Claude-only `tools:` line, and a `/aso` command (`GEMINI_CLI_HOME`). New `gemini-extension.json` and `GEMINI.md` for `gemini extensions install`; the extension gives you the skills but not the subagents.
- New `tests/test_install.py` installs into temporary homes for each target, runs an installed script, and checks re-install and uninstall.

**README**
- Rewritten for people installing on Claude Code, Codex CLI or Gemini CLI: compatibility table, a quick start per platform with one command per code block, usage per platform (plugin installs namespace commands as `/claude-aso:aso ...`), skill and agent tables, data, privacy, scoring and standalone tools.

## 1.1.0 (2026-12-16)
Fixes from an end-to-end test on two real apps (an iOS store-only audit and an Android repo audit).

**Data collection (`store_fetch.py`, `aso_common.py`)**
- Apple 403/429 responses are retried with backoff (10/20/40 s, `Retry-After` honored, `ASO_BACKOFF_BASE`); CLI errors print `{"error", "status": "error"}` JSON with exit code 2 instead of a traceback.
- `rank` rows always have the same keys (`term, rank, not_ranked_in_top, results_checked, top5, status, error?`), so a failed request is no longer confused with "not ranked".
- `--out` writes the file and prints a one-line summary (no 500 reviews dumped into the agent's context).
- `ios-page` parses the 2025+ page data: rating and histogram, promotional text, IAPs, privacy and accessibility labels, age rating, chart rank, version history, developer links, in-app events, screenshots per `mediaType` (+ video); category-as-subtitle returns `subtitle: null, subtitle_is_category: true`; `--lang` adds `?l=`.
- New `ios-locales` (live listing vs. fallback per storefront language) and `ios-listing` / `play-listing` (store-built listings marked `_source: "store"`, `_unavailable`).
- `ios-lookup` adds seller and developer URLs, de-duplicates `languages` and notes that they are UI languages and that current-version rating fields mirror all-time values.
- `competitors --terms --min-terms --exclude-id --with-subtitle` returns a merged set with `_terms {term: rank}`; `ios-suggest` warns on unknown storefronts; `ios-reviews` defaults to 10 pages.
- Tokenizer drops contractions and URLs; extended stopwords; `CATEGORY_WORDS`, `IOS_LOCALES`, `PLAY_LOCALES`, `valid_locale()`, diacritic-folding `fold()`.

**Keywords (`keywords.py`)**
- `extract` drops your own app (`--mine`, `--exclude-id`), counts iOS coverage from title/subtitle/keywords only (`you_cover_description` separate), strips URLs, warns when most competitor subtitles are missing.
- `coverage` reports `UNKNOWN` (not `MISSING`) when the keyword field wasn't provided, and `INDEXED` with `--ranks`.
- `pack` gets its second pass, phrase-aware overflow (`completes_phrases`), `--category` (category words dropped), singular forms, and overflow fields with `locale: null` + `candidate_locales` instead of invented locale strings (`--storefront`, `--exclude-locales`).
- `score`: one CSV schema `keyword,popularity,difficulty,relevance,source[,current_rank]`; `exclude` bucket for relevance ≤ 2, `defend` bucket for terms ranked #1-3. New `estimate` command with documented popularity/difficulty estimates.

**Lint, apply, assets, reviews, report**
- `metadata_lint.py`: store-built listings no longer get a false critical "keywords missing" (info instead); diacritic-insensitive target matching, English plural stemming only for `en-*`; `--extra-keywords` / `--extra-listing`, `--role overflow`, `--kind event|cpp|promo-content`, `--has-subscriptions`; promo text checked for prices, ranking terms and ALL CAPS; heuristics for unsubstantiated user counts and health claims; no `keywords.too_short` false positives for CJK/Hangul.
- `metadata_apply.py` rejects invalid locale codes and ignores `_`-prefixed keys.
- `assets_check.py`: fixed reference paths; iPhone-only "first 3 in search" rule, iPad and Watch wording; `--manifest` for store-only audits.
- `reviews_analyze.py`: versions ordered by review date, monthly buckets, regression flags; word-boundary theme regexes; praise no longer counted as negative; `review_prompt_spam` theme and `policy_signals`; `--max-rating N`; reply queue sorted by date with a note that RSS has no reply status.
- `report.py`: the verifier never contributes a score and only adds findings not already present; optional finding `key` de-duplicates across agents (owner wins); category score comes from the owner agent (keywords → keyword strategist); `--validate-only`.

**New tool**
- `scripts/web_check.py URL [--json] [--html-file] [--no-wellknown]`: H1, Smart App Banner, JSON-LD `@type`s and `aggregateRating`, store badge links with `pt`/`ct`/`ppid`/`referrer`, FAQ presence, and `/.well-known/apple-app-site-association` + `assetlinks.json` status, redirects and content type. Stdlib, no JavaScript. Replaces free-form WebFetch for these checks in `aso-offstore`.

**Docs, skills and agents**
- `localization.md`: removed the contradiction that sent English overflow into a live es-MX listing; es-MX is a real Spanish listing (and the fallback for Spain); overflow goes to a US-indexed locale the app doesn't serve (e.g. vi, ar); decision table (live locale → native keywords only; empty locale with no UI → overflow); Vietnam and Arabic storefront rows; overflow keyword fields exempt from the "no English leftovers" rule; rank-check before changing a live locale.
- `aso-keywords` / keyword strategist: run `ios-locales` first, pick overflow slots that aren't live, `--locales N` up to the storefront's additional-locale count; incumbent branch (>~10k ratings: defend #1-3, one indexed field per release, target #2-10); one CSV schema; documented estimates; `keyword-plan.json` gains `ios.options[]`, `current.keywords: "unknown"`, `rank_baseline`, `measurement_plan`; CPP byte reservation.
- `ranking-and-keywords.md` §4.6: iTunes Search API order only approximates App Store order.
- `aso-audit`: default `meta.unavailable` is only the private keyword field and console analytics (promotional text is public); network preflight of store hosts and image CDNs (`curl -L`, since product URLs redirect); `ios-page`/`ios-locales`/`ios-listing` in Stage 0; ownership table; `report.py --validate-only` then the report, always.
- `data-sources.md`: Store images row (mzstatic, play-lh), preflight and rate-limit notes, `curl -L`, ownership table, new commands.
- `ios-app-store.md` / `conversion-creatives.md`: 6.5" set accepted as the iPhone fallback (missing 6.9" = medium/low, not critical); public page `mediaType` keys (`iphone_6_5`, `iphone_d73`, `iphone_d74`, `ipadPro_2018`, …); one CPP figure in all three references (+2.5 percentage points, 156% over a 1.6% referral baseline, sourced); 3.1.2 subscription checklist; top IAPs vs. promoted IAPs; 200 MB cellular prompt and App Thinning Size Report; PPO release freeze.
- `scoring-rubric.md`: scores set by judgment (formula is only the fallback); not-assessable rule with coverage % and a 50% default credit below 50% coverage; creatives sub-weights (icon 20, first-3 narrative 30, specs 15, dark/large 10, video 10, localization 10, CPP 5); keyword strategist owns the keywords score; optional `key`, `assessable`, `coverage`.
- `aso-technical-quality`: iOS store-only checklist (Accessibility Nutrition Label, `mediaType` coverage, Crash Data label, version cadence, review themes, ASC crash benchmark, AASA probe via `web_check.py`, What's New workaround text, 200 MB).
- `aso-reviews` / ratings agent / `fix-recipes.md` / `ratings-reviews.md`: 10 pages fetched by the orchestrator and never overwritten; current-version lookup fields mirror all-time; store-only `review-prompt.spec.md` (high, critical only when code confirms gating); Swift recipe supports iOS 15 (`#available(iOS 16, *)` with `SKStoreReviewController.requestReview(in:)` fallback) and records successes in the success action, not on appear; written reviews skew negative (sample 3.83★ vs store 4.79★): store aggregate for health, sample for themes and trend.
- `aso-competitors`: one merged `competitors --terms` call, rankability thresholds (realistic ≥ top-10 median ratings, stretch ≥ 25%, adjusted for current rank), image columns optional and handed to creatives, `--max-rating 2` for competitor 1-2★ themes.
- `aso-creatives` / creative director: owns the competitor creative grid (`raw/creative-grid.json`), screenshot localization check across storefronts, larger renders from page templates, CPP keyword check against `keyword-plan.json`.
- `aso-experiments` / growth agent: k = 16 means 95% confidence and 80% power (k ≈ 12.4 for 90%), n is per arm, each treatment adds n; n table and weeks formula when traffic is unknown; "no events" upgraded near seasonal peaks or when competitors run events; unobservable levers scored "not evidenced".
- `aso-ios-metadata`: adopts the keyword plan's name/subtitle, alternatives in `listing-options.*.json`, reads IAP/privacy/age/promo from `ios-page`. `aso-localization`: per-country rank check, risk and rollback trigger before changing a live locale. `aso-offstore` writes only web artifacts.
- `aso-verifier` never writes a score and adds only live-listing issues not already reported; `aso-competitor-intel` omits its score.
- `policy-guardrails.md`: health and medical claims row (no diagnosis or measurement-accuracy claims; trend wording; Apple Health in plain text, no Apple logos); 3.1.2 pointer.

## 1.0.0 (2026-12-16)
- Initial release: 13 skills, 11 specialist subagents (including an adversarial verifier) and 8 stdlib Python tools (store_fetch, metadata_lint, keywords, reviews_analyze, assets_check, repo_scan, metadata_apply, report).
- References current to December 2026:
  - App Store: CPP keyword assignment and the 70-page limit, App Store Tags, creative assets / Guideline 2.3.14, iPhone Duo screenshots, review summaries, SKStoreReviewController deprecation, new age ratings.
  - Google Play: CTR replacing conversion rate (July 2026), Ask Play and Play in Gemini, foldable screenshots and Tier-3 adaptive quality (April 2027), target API 36, vitals and memory thresholds.

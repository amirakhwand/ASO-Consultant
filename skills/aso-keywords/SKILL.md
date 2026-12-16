---
name: aso-keywords
description: "App Store / Google Play keyword research and placement: seed generation, App Store and Play autocomplete mining, competitor keyword gap, relevance/popularity/difficulty scoring, long-tail ladder, iOS 100-byte keyword field packing with cross-localization overflow, Play description density, rank tracking set. Use for 'what keywords should my app target', 'optimize my keyword field', '/aso keywords'."
user-invocable: true
argument-hint: "<app id | package | repo | seed terms> [market]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.1.0"
  category: marketing
---

# ASO Keyword Research

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `ranking-and-keywords.md` first. For iOS packing rules also read `ios-app-store.md` §2; for overflow locales read `localization.md`.

## Steps
1. **Understand the app**: core job, features, audience, differentiators (from listing, repo README, screenshots, reviews). Write a 1-sentence positioning. Note the rating count: it decides the branch in step 5.
2. **Seeds (20-50)**: job/problem words, features, audience, verb+noun and noun+noun forms, synonyms, misspellings, localized terms. Add user language from reviews: `reviews_analyze.py raw/ios-reviews.json --json` → `user_language_*`.
3. **Expand**:
   - Autocomplete: `store_fetch.py ios-suggest --term "<seed>"` (returns hints in popularity order: `position`; `priority` when Apple still sends it) and `play-suggest --term "<seed>"`; also seed + space + a…e for the top seeds. Space calls ~3 s apart; on Apple 403/429 the script backs off (10/20/40 s) by itself, so don't hammer it with retries.
   - Competitors: `store_fetch.py competitors --platform ios --terms "<t1>,<t2>,<t3>" --min-terms 2 --exclude-id <your id> --limit 10 --out raw/comp.json`, then `keywords.py extract --competitors raw/comp.json --mine <listing> [--exclude-id <your id>] --top 40`. On iOS `you_cover` counts only title, subtitle and keyword field; description-only words are reported separately (`you_cover_description`) and are **not** covered.
   - Current ranks: `store_fetch.py rank --platform ios --app <id> --terms "<candidates>" --out raw/ranks-<cc>-<date>.json`. Rows always carry `status`; `rank: null` with `status: ok` means not in the top `results_checked`, `status: error` means the request failed (don't read it as "not ranked").
   - If the user has Apple Ads: Apple Ads Platform API search popularity (see `data-sources.md`); Play Console search terms report.
4. **Score** each candidate into **one CSV schema** (the same one the keyword strategist agent uses):
   `keyword,popularity,difficulty,relevance,source[,current_rank]` → `proposals/keywords-scored.csv`
   - relevance 1-5 (be strict: would this searcher be delighted by this app?). Relevance ≤ 2 is bucketed `exclude` whatever its popularity.
   - popularity 0-100: Apple Ads popularity or a console export when available. Otherwise **estimate it the documented way** and say so in `source`: `keywords.py estimate --terms "<t1>,<t2>" --app <id> --country <cc> --out-csv raw/estimates.csv` gives `popularity_est` = autocomplete position *p* of the exact term under a short prefix → max(10, 90 − 8·(p−1)), not suggested → 5; `difficulty_est` = 18·log10(median ratings of the top 10 + 1) + 2 × exact-phrase titles in the top 10; and `current_rank`. Fill in relevance yourself. Don't invent other formulas.
   - difficulty 0-100: the estimate above, adjusted after inspecting the top 10 (`store_fetch.py ios-search --term`): rating counts, big brands, exact-match titles.
   - current_rank (optional): from the rank file. Terms ranked #1-3 land in the `defend` bucket.
   - `keywords.py score --csv proposals/keywords-scored.csv` → priority + bucket (`exclude` / `defend` / `quick-win` / `head-term` / `long-tail`).
5. **Choose targets** with the keyword ladder: 1 primary phrase (title), 2-3 secondary clusters (subtitle/short description), 10-30 supporting terms.
   - **Small or new app** (under ~1k ratings): prefer quick wins and long-tail phrases.
   - **Incumbent** (more than ~10k ratings, or already #1-3 on head terms): protect what ranks. Keep every word of a term ranked #1-3 in the field where it is now (`defend` bucket). Change **one indexed field per release** (name, subtitle or keyword field), so a rank drop can be traced and rolled back. Target terms ranked #2-10, where a better field placement can move them into the top 3. Head terms are realistic here; don't apply the small-app ladder.
   - CPPs: reserve keyword-field bytes for the terms planned custom product pages need (CPP keywords must come from the default locale's keyword field), even if a word duplicates the subtitle. Overflow-locale words can't be assigned to an en-US CPP.
6. **Place**:
   - iOS: primary phrase in the name (`Brand: Primary Phrase`), secondary in the subtitle.
   - **Overflow:** run `store_fetch.py ios-locales --id <id> --country <cc>` first. Overflow slots are the additional locales with `is_fallback: true` (no live listing); never put English overflow into a live real-market listing such as a live es-MX (`localization.md` decision table). Then `keywords.py pack --title ... --subtitle ... --candidates ranked.txt --category "<primary genre>,<secondary genre>" --locales N --storefront <cc> --exclude-locales <live locales>`, with N up to 1 + the storefront's additional-locale count. Field 1 is the default locale; overflow fields come back with `locale: null` and `candidate_locales`: pick one and write it into the plan. Candidates may be phrases; the packer keeps each phrase's words in one field and reports `completes_phrases`.
   - Check `keywords.py coverage --listing <listing> --targets "<targets>" --ranks raw/ranks-<cc>-<date>.json`: every target must be `OK` (rankable from the fields) or `INDEXED` ("indexed (ranks #N)" from the rank file). `UNKNOWN` means the keyword field wasn't provided (store-only audit); it is not a gap.
   - Lint the proposal: `metadata_lint.py <proposal> --keywords "<targets>" --extra-listing <overflow listing>`; lint the overflow listing with `--role overflow`.
   - Play: title → short description → full-description plan (core phrase in first 2 sentences, 3-5 natural mentions; `keywords.py density` to check).
7. **Rank baseline**: `store_fetch.py rank --platform ios --app <id> --terms "<targets>" --out raw/ranks-<cc>-<date>.json` (and android). For a live locale whose name/subtitle may change, also rank its native terms in its home storefront (`--country mx`) and in the storefront it is an additional locale of. iTunes Search API order only approximates App Store search order (`ranking-and-keywords.md` §4).

## Output
`proposals/keyword-plan.json`:
```json
{"positioning": "...", "primary": "habit tracker",
 "secondary": ["daily planner", "routine builder"],
 "supporting": ["streak", "reminder", "..."],
 "ios": {"title": "...", "subtitle": "...",
         "keywords": {"en-US": "...", "vi": "..."},
         "overflow_locales": {"vi": "fallback locale, no listing or UI (ios-locales 2026-12-16)"},
         "options": [{"label": "A (recommended first)", "title": "...", "subtitle": "...",
                      "keywords": {"en-US": "...", "vi": "..."}, "bytes": {"en-US": 98, "vi": 97},
                      "release_order": 1, "rationale": "..."}]},
 "android": {"title": "...", "short_description": "...", "description_targets": {"habit tracker": 4}},
 "current": {"title": "...", "subtitle": "...", "keywords": "unknown"},
 "scores_csv": "proposals/keywords-scored.csv",
 "rank_baseline": ["raw/ranks-us-2026-12-16.json"],
 "tracking_set": ["..."],
 "measurement_plan": {"recheck_after_days": [14, 28], "metrics": ["rank per tracking term", "impressions from search", "conversion by source"],
                      "rollback_trigger": "a defended #1-3 term drops below #5 for 7 days"},
 "sources": ["..."]}
```
- `ios.title/subtitle/keywords` = the recommended option. `ios.options[]` holds every option with its byte counts and the order to ship them (one indexed field per release for incumbents). The metadata agent adopts the recommended option and lists the others as staged tests.
- `current.keywords` is `"unknown"` when the live keyword field wasn't provided.
- Every key in `ios.keywords` must be a real locale code (`en-US`, `vi`, …), never a description such as "overflow".

Plus findings in `findings/aso-keyword-strategist.json` (category `keywords`; this agent owns the category score). Tell the user: chosen targets with why, current vs proposed fields with byte/char counts, rankability gaps, and the 4-week measurement plan.

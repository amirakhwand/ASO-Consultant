---
name: aso-keywords
description: "App Store / Google Play keyword research and placement: seed generation, App Store and Play autocomplete mining, competitor keyword gap, relevance/popularity/difficulty scoring, long-tail ladder, iOS 100-byte keyword field packing with cross-localization overflow, Play description density, rank tracking set. Use for 'what keywords should my app target', 'optimize my keyword field', '/aso keywords'."
user-invocable: true
argument-hint: "<app id | package | repo | seed terms> [market]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# ASO Keyword Research

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `ranking-and-keywords.md` first. For iOS packing rules also read `ios-app-store.md` §2; for overflow locales read `localization.md`.

## Steps
1. **Understand the app**: core job, features, audience, differentiators (from listing, repo README, screenshots, reviews). Write a 1-sentence positioning.
2. **Seeds (20-50)**: job/problem words, features, audience, verb+noun and noun+noun forms, synonyms, misspellings, localized terms. Add user language from reviews: `reviews_analyze.py raw/ios-reviews.json --json` → `user_language_*`.
3. **Expand**:
   - Autocomplete: `store_fetch.py ios-suggest --term "<seed>"` (returns hints in popularity order: `position`; `priority` when Apple still sends it) and `play-suggest --term "<seed>"`; also seed + space + a…e for the top seeds. Respect rate limits (sleep ~3s).
   - Competitors: `store_fetch.py competitors --platform ios|android --term "<core term>" --limit 10 --out raw/comp.json`, then `keywords.py extract --competitors raw/comp.json --mine <listing> --top 40`.
   - If the user has Apple Ads: Apple Ads Platform API search popularity (see `data-sources.md`); Play Console search terms report.
4. **Score** each candidate into a CSV `keyword,popularity,difficulty,relevance`:
   - relevance 1-5 (be strict: would this searcher be delighted by this app?)
   - popularity: Apple Ads popularity / autocomplete position (and depth: does the term appear after 1-2 letters?) / user export — state the source and mark estimates as estimates
   - difficulty: inspect the current top 10 (`store_fetch.py ios-search --term`): rating counts, big brands, exact-match titles → 0-100 estimate
   - `keywords.py score --csv candidates.csv` → priority + bucket (quick-win / head-term / long-tail)
5. **Choose targets** with the keyword ladder: 1 primary phrase (title), 2-3 secondary clusters (subtitle/short description), 10-30 supporting terms; prefer quick wins for apps with < ~1k ratings.
6. **Place**:
   - iOS: primary phrase in the name (`Brand: Primary Phrase`), secondary in subtitle, then `keywords.py pack --title ... --subtitle ... --candidates ranked.txt --locales 2` → field 1 for the default locale, field 2 for the cross-localization locale (e.g. es-MX for US). Check `keywords.py coverage` that every target phrase is rankable.
   - Play: title → short description → full-description plan (core phrase in first 2 sentences, 3-5 natural mentions; `keywords.py density` to check).
7. **Rank baseline**: `store_fetch.py rank --platform ios --app <id> --terms "<targets>" > raw/ranks-<date>.json` (and android).

## Output
`proposals/keyword-plan.json`:
```json
{"positioning": "...", "primary": "habit tracker",
 "secondary": ["daily planner", "routine builder"],
 "supporting": ["streak", "reminder", "..."],
 "ios": {"title": "...", "subtitle": "...", "keywords": {"en-US": "...", "es-MX": "..."}},
 "android": {"title": "...", "short_description": "...", "description_targets": {"habit tracker": 4}},
 "scores_csv": "proposals/keywords-scored.csv", "tracking_set": ["..."], "sources": ["..."]}
```
Plus findings in `findings/aso-keyword-strategist.json` (category `keywords`). Tell the user: chosen targets with why, current vs proposed fields with byte/char counts, rankability gaps, and the 4-week measurement plan.

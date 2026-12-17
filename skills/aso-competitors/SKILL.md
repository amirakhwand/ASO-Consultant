---
name: aso-competitors
description: "Competitor analysis for app store optimization: identify who ranks for your target keywords on iOS and Google Play, compare their titles/subtitles/descriptions/ratings/update cadence/creatives, find keyword gaps and positioning white space. Use for 'who are my competitors', 'why does X outrank me', '/aso competitors'."
user-invocable: true
argument-hint: "<target or keyword> [platform] [market]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.1.0"
  category: marketing
---

# Competitor Intelligence

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

## Steps
1. One call for all core keywords (2-5): `store_fetch.py competitors --platform ios --terms "<kw1>,<kw2>,<kw3>" --min-terms 2 --exclude-id <your id> --with-subtitle --limit 10 --out raw/competitors-ios.json` (and `--platform android`). The output is already merged: each app carries `_terms {term: rank}`, apps found for fewer than `--min-terms` terms are dropped, your own app is excluded, and `--with-subtitle` fills iOS subtitles from `ios-page`. Add user-named competitors by id. iTunes can return fewer than `--limit` results for a term; say so rather than padding.
2. Table per competitor: title, subtitle/short desc, rating & count, last update, size, price model, primary keyword phrasing, `_terms` ranks.
   - Screenshot message and icon style/color columns are **optional**: fill them only if you can view the images (image CDN reachable). Otherwise leave them out and point to the creative director, who owns the competitor creative grid (`raw/creative-grid.json`).
3. `keywords.py extract --competitors raw/competitors-ios.json --mine <listing> [--exclude-id <your id>] --platform ios --top 50` → shared terms & gaps. On iOS `you_cover` counts only title, subtitle and keyword field; terms only in your description are listed separately and are still gaps.
4. Positioning map: what every competitor claims (crowded), what nobody claims (white space), what users complain about in their reviews: `store_fetch.py ios-reviews --id <competitor> --out raw/comp-reviews/<id>.json` → `reviews_analyze.py raw/comp-reviews/<id>.json --max-rating 2 --json`. Their 1-2★ themes are your differentiators.
5. Rankability per target keyword: compare your rating count with the **median rating count of the current top 10** for that term (`ios-search`, or the `_terms` data):
   - **realistic**: yours ≥ the top-10 median;
   - **stretch**: yours ≥ 25% of the median;
   - **unrealistic**: below 25%.
   Adjust for current rank: already in the top 10 → realistic (defend or push to top 3); ranked 11-30 → one level better than the count alone says. State the numbers you compared.

Output `findings/aso-competitor-intel.json` (category `keywords`, mostly info/medium, **no `score`**: the keyword strategist owns the keywords score) and `proposals/competitor-matrix.md`. Never recommend using competitor names in metadata (policy) — gaps are generic terms and differentiators.

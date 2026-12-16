---
name: aso-competitors
description: "Competitor analysis for app store optimization: identify who ranks for your target keywords on iOS and Google Play, compare their titles/subtitles/descriptions/ratings/update cadence/creatives, find keyword gaps and positioning white space. Use for 'who are my competitors', 'why does X outrank me', '/aso competitors'."
user-invocable: true
argument-hint: "<target or keyword> [platform] [market]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# Competitor Intelligence

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

## Steps
1. For each core keyword (2-5): `store_fetch.py competitors --platform ios --term "<kw>" --limit 10 --out raw/comp-ios-<kw>.json` (and `--platform android`). Merge; keep apps that appear for ≥2 terms plus user-named competitors.
2. Table per competitor: title, subtitle/short desc, rating & count, last update, size, price model, primary keyword phrasing, first screenshot message, icon style/color. iOS subtitle via `ios-page`.
3. `keywords.py extract --competitors <merged.json> --mine <listing> --top 50` → shared terms & gaps.
4. Positioning map: what every competitor claims (crowded), what nobody claims (white space), what users complain about in their reviews (`store_fetch.py ios-reviews --id <competitor>` → `reviews_analyze.py`) — their 1★ themes are your differentiators.
5. Rankability: for each target keyword, compare your rating count/velocity to the top 10 → realistic / stretch / unrealistic.

Output `findings/aso-competitor-intel.json` (category `keywords`, mostly info/medium) and `proposals/competitor-matrix.md`. Never recommend using competitor names in metadata (policy) — gaps are generic terms and differentiators.

# ASO Health Score: Rubric

`report.py` merges each agent's `findings/<agent>.json`. The overall score is the weighted average of the categories that were audited.

## How a category score is set
1. **Judgment first.** The owner agent sets `score` by judgment against the "What earns full marks" column below (and the sub-weights where given). Explain the score in one line of the `.md` summary.
2. **Formula only as a fallback.** When no owner gives a score, `report.py` uses 100 minus severity penalties (critical 25, high 12, medium 5, low 2), floored at 0. That formula ignores what is done well, so don't tune findings to hit a number with it.
3. **One owner per category.** The owner agent's score is the category score; other agents' scores are used only when the owner gave none. `aso-verifier` never writes a score, and `aso-competitor-intel` omits it (its keyword findings feed the strategist's category).
4. **Not-assessable criteria.** When a criterion can't be checked (the iOS keyword field is private, images can't be viewed because the CDN is blocked, PPO/CPP/experiment history isn't public, no console analytics):
   - score from the assessable criteria only (re-weight them to 100); don't penalize the unknown ones and don't award them;
   - write one `info` finding listing what couldn't be assessed and the coverage, e.g. "coverage 55%: icon and screenshot content not viewable (image CDN blocked)"; set the block's optional `coverage` field (0-100) and mark findings about unknowns with `"assessable": false` or `status: "not_assessable"` (no penalty);
   - exception: when coverage is below 50%, give each unknown criterion a stated **default credit of 50%** ("not evidenced"), so a score doesn't rest on one or two criteria. Say so in the info finding. This is typical for `growth` in a store-only audit.

| Category key | Weight | Owner agent | What earns full marks |
|---|---:|---|---|
| `keywords` | 20 | aso-keyword-strategist (owns the score; aso-competitor-intel adds findings without a score) | Target set researched (relevance, popularity, difficulty); #1 term in title; all target phrases rankable; iOS keyword field 95–100 bytes with zero waste; cross-locale fields used; ranks tracked |
| `metadata` | 15 | aso-ios-metadata, aso-play-metadata | All fields filled to near their limits; zero policy violations; benefit-led subtitle or short description; strong description fold; specific What's New; promotional text in use (iOS) |
| `creatives` | 20 | aso-creative-director | Sub-weights: **icon 20** (distinct from the category grid, reads at small size); **first-3 narrative and captions 30** (value → differentiator → proof, readable at ~120 px); **specs and counts 15**; **dark-mode / large-screen sets 10**; **video 10** (tested, or deliberately absent); **screenshot localization 10**; **CPP/CSL creative 5**. Play: the feature graphic counts within specs. When images can't be viewed, icon and narrative are not assessable (see rule 4) |
| `ratings` | 15 | aso-ratings-reviews | ≥4.5★ (4.0 minimum), healthy recent volume; native prompt at success moments with no gating; top negative theme being fixed; replies to low-star reviews |
| `localization` | 10 | aso-localization | Listings for the top markets by opportunity; keyword research per locale; cross-localization slots filled; localized screenshots |
| `quality` | 10 | aso-technical-quality | Vitals under thresholds; target SDK current; size optimized; crash reporting; accessibility labels; regular releases |
| `growth` | 5 | aso-growth-levers | CPPs/CSLs mapped to keyword clusters or audiences; an A/B test running or planned; in-app events or promotional content cadence; featuring nomination plan |
| `offstore` | 5 | aso-offstore | Landing page with app JSON-LD and Smart App Banner; universal and app links; consistent facts across web and store; outreach plan |

## Grades
A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 55, F < 55.

## Severity definitions
- **critical:** policy violation or hard-limit breach, i.e. it will be rejected, removed or hidden. Also a missing required field, or vitals over threshold.
- **high:** large visibility or conversion loss. Examples: #1 keyword missing from the title, keyword field under 90 bytes or wasted, no review prompt, rating below 4.0, fewer than 4 Play screenshots, first screenshot with no clear value.
- **medium:** clear improvement with moderate impact.
- **low:** polish.
- **info:** context, no penalty.

## Finding fields (required)
`title`, `severity`, `platform`, `evidence` (quote the actual metadata, number or file), `recommendation` (the exact change; give the new text when it's copy), `impact` (visibility / conversion / both), `effort` (low / medium / high), `owner` (auto-fixed / code / store-console / design / marketing / product), `status` (fixed / proposed / manual / not_assessable).

Optional: `key` (a stable id such as `"metadata.privacy_note_contradiction"`; findings with the same key are merged, the owner's version wins and the others become cross-refs), `assessable` (false = could not be checked, no penalty). Block-level optional fields: `coverage` (0-100), `data_gaps` (list). Check files with `report.py --audit-dir <dir> --validate-only` before building the report.

**Evidence rule:** no finding without evidence. If data was unavailable (e.g. the store fetch was blocked), say so in `evidence` and set severity to `info`. Don't guess.

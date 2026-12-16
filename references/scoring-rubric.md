# ASO Health Score: Rubric

`report.py` merges each agent's `findings/<agent>.json`. If an agent gives no score, its category score is 100 minus severity penalties (critical 25, high 12, medium 5, low 2), floored at 0. The overall score is the weighted average of the categories that were audited.

| Category key | Weight | Owner agent | What earns full marks |
|---|---:|---|---|
| `keywords` | 20 | aso-keyword-strategist | Target set researched (relevance, popularity, difficulty); #1 term in title; all target phrases rankable; iOS keyword field 95–100 bytes with zero waste; cross-locale fields used; ranks tracked |
| `metadata` | 15 | aso-ios-metadata, aso-play-metadata | All fields filled to near their limits; zero policy violations; benefit-led subtitle or short description; strong description fold; specific What's New; promotional text in use (iOS) |
| `creatives` | 20 | aso-creative-director | Distinct icon that reads at small size; first 3 screenshots tell value → differentiator → proof with readable captions; correct specs and counts; dark-mode or large-screen sets; feature graphic (Play); video tested or deliberately absent |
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
`title`, `severity`, `platform`, `evidence` (quote the actual metadata, number or file), `recommendation` (the exact change; give the new text when it's copy), `impact` (visibility / conversion / both), `effort` (low / medium / high), `owner` (auto-fixed / code / store-console / design / marketing / product), `status` (fixed / proposed / manual).

**Evidence rule:** no finding without evidence. If data was unavailable (e.g. the store fetch was blocked), say so in `evidence` and set severity to `info`. Don't guess.

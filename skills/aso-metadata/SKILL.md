---
name: aso-metadata
description: "Rewrite and fix App Store and Google Play listing text — app name/title, subtitle, iOS keyword field, promotional text, short description, full description, What's New, IAP and in-app event names — to rank for target keywords and convert, fully policy-compliant, then write it into the repo's fastlane/EAS metadata files. Use for 'rewrite my app description', 'improve my title', 'fix my listing', '/aso metadata'."
user-invocable: true
argument-hint: "<target> [ios|android] [locale]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# ASO Metadata Rewrite

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `ios-app-store.md` and/or `google-play.md`, `policy-guardrails.md`, and `conversion-creatives.md` §5.

## Steps
1. Load the current listing (repo metadata via `load_listing`, store fetch, or user paste). Lint it: `metadata_lint.py <listing> --keywords "<targets>" --competitors "<names>" --brand "<brand>"`.
2. Get targets from `proposals/keyword-plan.json`, or run the `aso-keywords` workflow briefly.
3. Write **3 options** for the title and subtitle/short description (different trade-offs: keyword-max, benefit-max, balanced). Recommend one.
4. Write the full set of fields:
   - **iOS**: name (≤30), subtitle (≤30, no word repeated from name), keywords (`keywords.py pack`), promotional text (≤170, timely hook), description (first sentence = value + who it's for; feature bullets by benefit; proof; accolades at end; no prices; no other platforms), What's New (specific, benefit-first).
   - **Play**: title (≤30, no emoji/caps/claims), short description (≤80, keyword + benefit, no emoji/!!!), full description (2,500-4,000 chars; core phrase in first 2 sentences and 3-5 natural mentions; explicit use cases, pricing model, offline/platforms, privacy — Ask Play/Gemini read this; no keyword lists, no anonymous testimonials), release notes.
5. Validate: save as `proposals/listing.<platform>.<locale>.json` → `metadata_lint.py` must show **0 critical, 0 high** (explain any remaining medium) → `keywords.py coverage` shows targets rankable.
6. Show the user a table: field | current | proposed | chars/bytes | why.
7. Apply when the user agrees (or invoked with "fix"/"apply"): `metadata_apply.py --proposal ... --target <repo>/fastlane/metadata [--dry-run first]`. No metadata files in repo? Offer to scaffold (`fix-recipes.md` §1). Then tell them how it ships: iOS → new version submission (promotional text can change any time); Play → `fastlane supply` or Console, live after review in hours.

Never push to the stores yourself. Never include competitor names, prices (iOS), or ranking claims.

---
name: aso-creatives
description: "Audit and plan app store creatives for conversion: app icon, screenshot sets (first-3 rule, captions readable at thumbnail size, narrative order), app preview video, Google Play feature graphic and promo video, iOS creative assets, CPP/CSL creative variants, spec compliance (sizes, counts, alpha), and a slot-by-slot design brief with caption copy. Use for 'improve my screenshots', 'is my icon good', '/aso creatives'."
user-invocable: true
argument-hint: "<target> [screenshots dir]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# ASO Creatives

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `conversion-creatives.md`, and the asset sections of `ios-app-store.md` / `google-play.md`.

## Steps
1. **Collect**: screenshot/icon URLs from `raw/ios-lookup.json` / `raw/play-details.json`; local assets from `fastlane/screenshots`, `fastlane/metadata/android/*/images`, design exports. View images when your environment allows (Read tool on downloaded files). If you cannot view images, say so and audit from specs + captions provided by the user.
2. **Spec check**: `assets_check.py --platform ios --dir <dir> [--icon AppIcon1024.png]` and `--platform android --dir fastlane/metadata/android/<locale>/images`.
3. **Competitor grid**: icons and first screenshots of the top 5-10 apps for the primary keyword (from `aso-competitor-intel` or `store_fetch.py ios-search`). Note dominant colors, styles, claims — find the white space.
4. **Evaluate** against the framework: icon (distinct, legible at 40-60px, no text, consistent across appearances); first 3 screenshots (value → differentiator → proof), captions (3-7 words, readable at ~120px, benefit-led, keyword-aligned), image proves the caption, dark-mode/large-screen coverage, video (first 3-5 s, poster frame, does it replace better screenshots in iOS search?), Play feature graphic (no text-heavy, no claims, safe zones).
5. **Write the brief** `proposals/creative-brief.md`: for each slot 1..N → caption (+ alternative), screen to capture (exact app state, realistic data), visual notes, localization notes; icon directions (2-3 concepts to PPO/SLE test); video storyboard (0-3 s hook, 3-15 s core loop, 15-30 s proof, end card) or "skip video, test it"; CPP/CSL variants per keyword cluster or audience (captions for slots 1-2).
6. **Findings** to `findings/aso-creative-director.json` (category `creatives`).

## What you can automate vs. point
Automate: spec checks, caption copy (all locales), brief, test plan, alt captions per CPP. Point: producing the final art/video (designer or tools), uploading, running PPO/SLE, shipping alternate icons in the binary for PPO.

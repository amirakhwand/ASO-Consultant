---
name: aso-creatives
description: "Audit and plan app store creatives for conversion: app icon, screenshot sets (first-3 rule, captions readable at thumbnail size, narrative order), app preview video, Google Play feature graphic and promo video, iOS creative assets, CPP/CSL creative variants, spec compliance (sizes, counts, alpha), and a slot-by-slot design brief with caption copy. Use for 'improve my screenshots', 'is my icon good', '/aso creatives'."
user-invocable: true
argument-hint: "<target> [screenshots dir]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.1.0"
  category: marketing
---

# ASO Creatives

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `conversion-creatives.md`, and the asset sections of `ios-app-store.md` / `google-play.md`.

## Steps
1. **Collect**: screenshot/icon URLs from `raw/ios-page.json` (`screenshots` per `mediaType`, with `url_template`, width, height, `has_video`) or `raw/ios-lookup.json`, and `raw/play-details.json`; local assets from `fastlane/screenshots`, `fastlane/metadata/android/*/images`, design exports.
   - **Prefer page templates over lookup URLs, and render them large enough to read captions:** fill the template's `{w}x{h}{c}.{f}` (e.g. `600x1300bb.jpg`; or replace `/392x696bb.jpg`-style suffixes in lookup URLs with `/600x1300bb.jpg`). Lookup thumbnails (~320×480) are too small to read captions. Play: append `=w720-h1280` to `play-lh.googleusercontent.com` URLs.
   - Download to `raw/images/` and view them (Read tool) when the environment allows. If the image CDN is blocked (preflight in `meta.json`), say so in one `info` finding, and audit from specs, counts and captions the user provides; icon and narrative criteria are then not assessable (`scoring-rubric.md`).
2. **Spec check**: `assets_check.py --platform ios --dir <dir> [--icon AppIcon1024.png]` and `--platform android --dir fastlane/metadata/android/<locale>/images`. Store-only audit (no local files): `assets_check.py --platform ios --manifest raw/ios-page.json` checks the live sets' sizes and counts per device (6.5" is an accepted fallback: `ios-app-store.md` §3).
3. **Competitor grid (this skill owns it)**: for the top 5-10 apps for the primary keyword (from `raw/competitors-*.json` or `store_fetch.py ios-search`), write `raw/creative-grid.json`: per app `{id, title, icon_dominant_color, first3_dominant_colors, light_or_dark, has_video, screenshot_count, orientation, caption_themes: [...], first_caption}`. `aso-competitor-intel` links to this file instead of building its own. Note crowded colors, styles and claims, and find the white space.
   - **Screenshot localization check:** fetch `ios-page --country <cc>` for 2-3 key non-English storefronts (e.g. jp, de, br) and compare their screenshot URL sets with the US page. Identical URLs = screenshots not localized in that market (finding: medium if the captions contain text and the market is a target).
4. **Evaluate** against the framework: icon (distinct, legible at 40-60px, no text, consistent across appearances); first 3 screenshots (value → differentiator → proof), captions (3-7 words, readable at ~120px, benefit-led, keyword-aligned), image proves the caption, dark-mode/large-screen coverage, video (first 3-5 s, poster frame, does it replace better screenshots in iOS search?), Play feature graphic (no text-heavy, no claims, safe zones).
5. **Write the brief** `proposals/creative-brief.md`: for each slot 1..N → caption (+ alternative), screen to capture (exact app state, realistic data), visual notes, localization notes; icon directions (2-3 concepts to PPO/SLE test); video storyboard (0-3 s hook, 3-15 s core loop, 15-30 s proof, end card) or "skip video, test it"; CPP/CSL variants per keyword cluster or audience (captions for slots 1-2).
   - **CPP keyword check:** for each proposed iOS CPP, list the keywords it should be assigned and confirm each one is in `proposals/keyword-plan.json` → `ios.keywords.<same locale>` (a word only in the subtitle or only in an overflow locale can't be assigned). Flag missing ones to the keyword strategist in a finding (`key: "keywords.cpp_terms_missing"`).
6. **Findings** to `findings/aso-creative-director.json` (category `creatives`).

## What you can automate vs. point
Automate: spec checks, caption copy (all locales), brief, test plan, alt captions per CPP. Point: producing the final art/video (designer or tools), uploading, running PPO/SLE, shipping alternate icons in the binary for PPO.

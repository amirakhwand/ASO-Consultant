---
name: aso-localize
description: "Localization for app store optimization: prioritize markets, per-locale keyword research (not literal translation), iOS cross-localization (extra keyword fields the storefront also indexes, in locales the app does not serve as real listings), localized titles/subtitles/descriptions/captions, Google Play localized listings and experiments. Use for 'localize my app listing', 'expand to new markets', '/aso localize'."
user-invocable: true
argument-hint: "<target> [markets]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.1.0"
  category: marketing
---

# ASO Localization

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `localization.md`.

## Steps
1. Inventory: current store localizations (`store_fetch.py ios-locales --id <id> --country <cc>` per key storefront: `is_fallback: false` = live listing; repo `fastlane/metadata/*`), app UI localizations (`repo_scan.py` → localizations, or the lookup `languages`, which lists UI languages, not store listings).
2. Prioritize markets (opportunity × competition × app readiness × cost); state assumptions.
3. **iOS cross-localization**: for each target storefront list its additional languages (table), decide which slots carry overflow keywords using the decision table in `localization.md`: only fallback locales with no UI support take English overflow; never damage a real market's listing (es-MX also serves Mexico/LatAm and is the fallback for Spain). Before changing a live locale's name or subtitle, check its ranks in its home storefront and in the storefront that indexes it (`store_fetch.py rank --country <cc>`), and state a rollback trigger.
4. **Per-locale keyword research**: seeds in the target language (native search phrasing), autocomplete with `--country <cc>` (and Play `--lang`), competitor extract per country.
5. Write localized metadata per locale (same structure as `aso-metadata`), lint each (`metadata_lint.py`, byte limits matter for CJK; overflow-only locales with `--role overflow`), caption translations for screenshots. Locale keys must be real codes (`metadata_apply.py` rejects anything else).
6. Apply with `metadata_apply.py` (one proposal file can contain a list of locales).

Output `findings/aso-localization.json` (category `localization`) + `proposals/listing.*.<locale>.json`. Point (manual): native review of translations, localized screenshot production, Play Gemini CSV localization import, app UI translation.

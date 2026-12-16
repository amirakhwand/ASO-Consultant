# Data Sources: What the Skill Can Read

All public endpoints are **undocumented or loosely documented**. Probe each one at runtime and fall back gracefully: `store_fetch.py`, then WebFetch of the public page, then ask the user for console exports. Never invent data.

## Public, no auth (`scripts/store_fetch.py`)
| Need | Command | Endpoint | Notes |
|---|---|---|---|
| iOS app metadata | `ios-lookup --id` / `--bundle` | `itunes.apple.com/lookup` | No subtitle or keywords. ~20 req/min/IP |
| iOS subtitle | `ios-page --id` | `apps.apple.com/{cc}/app/id{id}` | HTML parse. WebFetch as fallback |
| iOS search ranking | `ios-search --term`, `rank` | `itunes.apple.com/search` (≤200 results) | Approximates the store's order; personalized store results can differ |
| iOS autocomplete | `ios-suggest --term` | `search.itunes.apple.com/.../MZSearchHints.woa/wa/hints` with `X-Apple-Store-Front` | Ordered by popularity (`position` 1 = most searched). The old `priority` (0–10000) is usually absent since 2026. Verified live Dec 2026 |
| iOS reviews | `ios-reviews --id --pages 10` | `itunes.apple.com/{cc}/rss/customerreviews/page=N/id=ID/sortby=mostrecent/json` | ≤500 per country |
| iOS charts | `ios-top --chart --genre` | `rss.marketingtools.apple.com/api/v2/...` (no genre); legacy `itunes.apple.com/{cc}/rss/topfreeapplications/limit=200/genre=ID/json` | Legacy may break |
| Play listing | `play-details --id` | `play.google.com/store/apps/details?id=&hl=&gl=` | JSON-LD + og:description = short description (≤80); `data-g-id="description"` = full description; screenshots via alt="Screenshot N of M". Verified live Dec 2026 |
| Play search ranking | `play-search --term`, `rank` | `play.google.com/store/search?q=&c=apps` | Mixed with AI modules since 2026 |
| Play autocomplete | `play-suggest --term` | `play.google.com/_/PlayStoreUi/data/batchexecute?rpcids=IJ4APc` | Fragile |
| Competitor set | `competitors --platform --term --limit` | search + details | Feeds `keywords.py extract` |

**Network:** a sandboxed environment may block these hosts. Tell the user which host is blocked, and continue with what's available (repo files, user-provided exports).

## Authenticated (the user's own app; only with keys the user provides)
- **App Store Connect API:**
  - `appInfoLocalizations` (name, subtitle) and `appStoreVersionLocalizations` (description, keywords, promotionalText, whatsNew) to read and write metadata
  - `customerReviews` / `customerReviewResponses`
  - `appCustomProductPages`
  - `GET /v1/nominations`
  - Analytics Reports API
  - Auth: ES256 JWT from a .p8 key.
- **Apple Ads Platform API** (Aug 2026): `POST /v1/insights/apps/search-term-popularity/query` returns official popularity (1–100 and 1–5) by country and genre, plus keyword and phrase suggestions. Needs an Apple Ads account.
- **Google Play Developer API v3:**
  - `edits` → `listings/{lang}` (title, shortDescription, fullDescription), images, `:commit`
  - `reviews` (last 7 days) / `reviews:reply`
  - CSLs and experiments are Console-only.
- **Play Console exports:** reviews CSV, store performance (CTR by source and search term), Android vitals.
- **App Store Connect exports:** App Analytics (impressions, page views, conversion by source, peer benchmarks).

## Open-source equivalents (if the user prefers Node or Python libraries)
- `app-store-scraper` and `google-play-scraper` (Node, facundoolano)
- `aso` (Node, keyword difficulty heuristics)
- Python `google-play-scraper` / `play-store-scraper-ng`

## Privacy
- Only send the app's own public identifiers and generic keywords to Apple or Google endpoints.
- Never send user data, credentials or private repo content to third-party services.

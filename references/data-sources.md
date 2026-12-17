# Data Sources: What the Skill Can Read

All public endpoints are **undocumented or loosely documented**. Probe each one at runtime and fall back gracefully: `store_fetch.py`, then WebFetch of the public page, then ask the user for console exports. Never invent data.

## Public, no auth (`scripts/store_fetch.py`)
| Need | Command | Endpoint | Notes |
|---|---|---|---|
| iOS app metadata | `ios-lookup --id` / `--bundle` | `itunes.apple.com/lookup` | No subtitle or keywords. ~20 req/min/IP |
| iOS product page | `ios-page --id [--lang es-MX]` | `apps.apple.com/{cc}/app/id{id}[?l=]` | HTML parse of the embedded page data: subtitle (null + `subtitle_is_category` when the page shows the category), rating + histogram, promotional text, IAPs, privacy and accessibility labels, age rating, version history, developer links, events, screenshots per `mediaType`. `apps.apple.com/<cc>/app/id<N>` **redirects** to the slugged URL: with curl use `-L`. WebFetch as fallback |
| iOS localizations | `ios-locales --id --country` | the product page per `?l=` language | Which additional languages have a live listing (`is_fallback`) |
| iOS listing for lint | `ios-listing --id --country` | lookup + page | `raw/listing.ios.<locale>.json` with `_source: "store"`, `_unavailable` |
| iOS search ranking | `ios-search --term`, `rank` | `itunes.apple.com/search` (≤200 results) | Approximates the store's order; personalized store results and ads differ. `rank` rows: `status` ok/error, `rank: null` + `not_ranked_in_top` when absent |
| iOS autocomplete | `ios-suggest --term` | `search.itunes.apple.com/.../MZSearchHints.woa/wa/hints` with `X-Apple-Store-Front` | Ordered by popularity (`position` 1 = most searched). The old `priority` (0–10000) is usually absent since 2026. Verified live Dec 2026 |
| iOS reviews | `ios-reviews --id --pages 10` | `itunes.apple.com/{cc}/rss/customerreviews/page=N/id=ID/sortby=mostrecent/json` | ≤500 per country |
| iOS charts | `ios-top --chart --genre` | `rss.marketingtools.apple.com/api/v2/...` (no genre); legacy `itunes.apple.com/{cc}/rss/topfreeapplications/limit=200/genre=ID/json` | Legacy may break |
| Play listing | `play-details --id` | `play.google.com/store/apps/details?id=&hl=&gl=` | JSON-LD + og:description = short description (≤80); `data-g-id="description"` = full description; screenshots via alt="Screenshot N of M". Verified live Dec 2026 |
| Play search ranking | `play-search --term`, `rank` | `play.google.com/store/search?q=&c=apps` | Mixed with AI modules since 2026 |
| Play autocomplete | `play-suggest --term` | `play.google.com/_/PlayStoreUi/data/batchexecute?rpcids=IJ4APc` | Fragile |
| Competitor set | `competitors --platform --term/--terms --limit [--min-terms N --exclude-id X --with-subtitle]` | search + details | Merged list with `_terms {term: rank}`; iTunes can return fewer than `--limit`. Feeds `keywords.py extract` |
| Store images | direct image URLs | `is1-ssl.mzstatic.com` … `is5-ssl.mzstatic.com` (App Store), `play-lh.googleusercontent.com` (Play) | Needed to *view* icons and screenshots. Often blocked by sandbox proxies even when the store hosts work. App Store templates take a size: `{w}x{h}{c}.{f}` → e.g. `600x1300bb.jpg` |
| Marketing website | `web_check.py <url> [--json]` | the developer's site + `/.well-known/` | H1, Smart App Banner, JSON-LD, badge links and params, FAQ, AASA / assetlinks status, redirects and content type. Static HTML only |

**Network:** a sandboxed environment may block these hosts. Tell the user which host is blocked, and continue with what's available (repo files, user-provided exports).

**Preflight (once, at the start of an audit):** probe each host the audit needs, store hosts and image CDNs, e.g.
`curl -sI -L -o /dev/null -w '%{http_code}\n' "https://apps.apple.com/us/app/id<ID>"` and the same for one `is*-ssl.mzstatic.com` image URL from the lookup. `-L` matters: product page URLs redirect. Record blocked hosts in `meta.json` → `unavailable` and write an `info` finding before the agents start, so no agent burns time rediscovering it and scores stay "not assessable" rather than penalized.

**Rate limits:** Apple's hosts answer bursts with 403 or 429. `store_fetch.py` retries those with backoff (10, 20, 40 s; `ASO_BACKOFF_BASE` changes the base) and honors `Retry-After`. Keep ~3 s between calls anyway.

### Who reads which data (ownership)
| Data / topic | Owner agent | Others |
|---|---|---|
| Keyword field, ranks, keyword score | aso-keyword-strategist | competitor-intel: findings without score |
| Live listing text and its policy issues | aso-ios-metadata / aso-play-metadata | verifier cross-refs only |
| Screenshot content, captions, competitor creative grid | aso-creative-director | competitor-intel links to it |
| Accessibility labels, device-set coverage (`mediaType`), crash data, cadence | aso-technical-quality | — |
| Version regressions seen in reviews | aso-ratings-reviews | quality: crash data only |
| Web artifacts (`proposals/web/`) | aso-offstore | — (no listing proposals) |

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

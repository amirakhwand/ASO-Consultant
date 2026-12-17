# ASO Research: Recent Changes (2024 to Dec 2026) and Off-Store Factors

Compiled 2026-12-16 for the open-source ASO skill.

## Confidence legend

- **[P] Primary, confirmed**: read this session on an official Apple or Google page (developer.apple.com, developer.android.com, the Android Developers blog mirror on developer.android.com, or official API docs).
- **[R] Reported**: from search summaries of press or vendor coverage. Multiple sources agree, but the primary page was not opened.
- **[R-weak] Weak report**: from a single vendor or blog, or contradicted elsewhere.
- **[K] Prior knowledge**: long-stable facts from my training data that I could not re-verify this session. Re-check before hard-coding.

## Network note for the skill builder

This sandbox could NOT reach these hosts: itunes.apple.com, rss.marketingtools.apple.com, play.google.com, support.google.com, suggestqueries.google.com, www.apple.com, performance-partners.apple.com, apptweak.com, phiture.com, android-developers.googleblog.com.

As a result, **none of the public store endpoints in section 6 were live-tested here.** Their formats come from library source code (read on raw.githubusercontent.com) and from docs. The skill should probe each endpoint at runtime and degrade gracefully when one fails.

---

## 1. Apple App Store changes, 2024 to 2026

### 1.1 Search and metadata (how ranking inputs changed)

- **Apple's official ranking inputs [P].** Apple names two groups of factors:
  - Text relevance: title, subtitle, keywords, and primary category.
  - User behavior: "downloads, ratings and reviews, and more."
  - Apple also states that ratings and reviews "can influence search ranking."
  - Source: https://developer.apple.com/app-store/search/
- **Apple's keyword field rules [P].** Still 100 characters, comma-separated with no spaces.
  - Don't repeat words already in the name, subtitle, or category.
  - Don't add plurals of words you already use.
  - Skip "app" and "game," filler words, special characters, trademarks, competitor names, and celebrity names.
  - Promotional text does NOT affect search.
  - Source: same page.
  - A 2025 rumor of a 107-character field came from WWDC demo screenshots and was never confirmed [R-weak]. Treat the limit as 100.
- **App Store Tags (WWDC25, June 2025) [P]/[R].**
  - LLMs generate the tags "from the metadata you provide in App Store Connect" [P: developer.apple.com/app-store/search].
  - Tags appear in search results and beside categories. Tapping one opens a curated collection of similar apps [R: TechCrunch https://techcrunch.com/2025/06/11/at-wwdc-apple-says-it-will-use-ai-to-tag-apps-to-improve-discoverability-on-the-app-store].
  - Human reviewers check the tags. Developers can see them and deselect them under App Information in App Store Connect [R].
  - **Skill implication:** descriptions and screenshots now feed the tags, so plain, feature-explicit language matters even in fields that are not indexed for keywords.
- **Screenshot caption text indexing [R-weak / unconfirmed by Apple].**
  - Appfigures (2025) claimed Apple extracts screenshot caption text and treats it like keyword metadata: https://appfigures.com/resources/guides/app-store-algorithm-update-2025
  - Apple has made no statement. Vendors treat captions as a secondary signal.
  - **Skill guidance:** write captions as readable, keyword-relevant benefit statements (no stuffing). This is low risk and also helps conversion.
- **Custom product pages (CPPs) in search results (announced Oct 29, 2025) [P].**
  - Up to **70** CPPs per app.
  - Each CPP can vary screenshots, app previews, and promotional text per localization.
  - You can **assign keywords** so the CPP replaces the default page for those searches. Each keyword combination must be unique to one page. The CPP must be approved and visible before it is searchable.
  - CPPs can also appear in editorial stories.
  - **Deep links per CPP**: iOS/iPadOS 18 and later. The link only changes the "Open" button destination.
  - Apple: "Developers see a 2.5 percentage point increase on average when referring people to a custom product page. This is a 156% increase compared to the 1.6% average conversion rate on default product pages." [Official, https://developer.apple.com/app-store/custom-product-pages/, verified 2026-12-17]
  - Sources: https://developer.apple.com/app-store/custom-product-pages/ and https://developer.apple.com/help/app-store-connect/create-custom-product-pages/configure-multiple-product-page-versions
  - [R] Third-party reports say only keywords from your keyword field (not the title or subtitle) can be assigned. Some third parties date the rollout to July 2025; Apple's announcement is dated Oct 29, 2025 (https://developer.apple.com/news/?id=gf6mgrs6).
- **Apple Ads Platform API: official search popularity data (Aug 2026) [P] + [R].**
  - Endpoint: `POST /v1/insights/apps/search-term-popularity/query`
  - Filters: `countryOrRegion`, `genre` (15 genres: BUSINESS, EDUCATION, ENTERTAINMENT, FINANCE, FOOD_DRINK, GAMES, HEALTH_FITNESS, LIFESTYLE, NEW_PUBLICATION, PHOTO_VIDEO, PRODUCTIVITY_UTILITIES, SHOPPING, SOCIAL_NETWORKING, SPORTS, TRAVEL), `searchTerm` (EQUALS / IN / CONTAINS / STARTS_WITH), `rankInGenre`, `searchPopularityInGenre`, `searchPopularity1to100`, `searchPopularity1to5`.
  - Granularity is `WEEKLY_SUN_SAT` or `MONTHLY`.
  - Doc: https://developer.apple.com/documentation/apple-ads-platform-api/query-app-search-term-popularity-data
  - [R] It replaced the Campaign Management API, which reportedly shuts down **Jan 26, 2027**. Reading popularity data is free but needs an Apple Ads account in good standing. Data reportedly covers only about the top 500 terms per genre. There are also "query keyword suggestions" and "query phrase suggestions" endpoints in the same API.
  - Sources: https://adapty.io/blog/apple-ads-platform-api/ and https://respectaso.com/blog/apple-ads-official-api-popularity/
  - **This is the only first-party source of App Store keyword volume.** The skill should support it optionally, for users who supply Apple Ads credentials.

### 1.2 Product page and conversion surfaces

- **Review summaries [P].**
  - LLM-generated summaries of user reviews launched with iOS 18.4 (US, spring 2025).
  - They expanded in a phased rollout to 8 more English storefronts: AU, CA, IN, IE, NZ, SG, ZA, UK.
  - Refreshed regularly (at least weekly per Apple ML blog [R]). Users can report a summary, and developers can report via App Store Connect.
  - Sources: https://developer.apple.com/app-store/whats-new/ and https://machinelearning.apple.com/research/app-store-review
  - **Implication:** recurring complaint themes now surface at the top of the page, so fixing them directly lifts conversion.
- **Accessibility Nutrition Labels (WWDC25) [P].**
  - Per-device declarations (VoiceOver, Larger Text, captions, and so on) shown on the product page in all storefronts.
  - The section shows "not indicated" when left empty. Once published it can't be unpublished. An optional accessibility URL can be added.
  - Voluntary for now. Apple says they will become mandatory later, with "ample time" given.
  - Source: https://developer.apple.com/help/app-store-connect/manage-app-accessibility/overview-of-accessibility-nutrition-labels
- **Age ratings overhaul [P].**
  - New tiers 4+, 9+, **13+, 16+, 18+**. The 12+ and 17+ tiers are retired.
  - Developers had to answer the new questionnaire by **Jan 31, 2026** or be blocked from submitting updates.
  - Sources: https://developer.apple.com/news/?id=ks775ehf and https://developer.apple.com/support/upcoming-requirements/requirement-20260131a
  - Added July/Sept 2026: a **Social Media capability** question. Social apps get a minimum 13+ rating, a "Social Media" content descriptor on the product page, and fall under the Social Media category of the new iOS 27 **Time Allowances** parental controls. Entertainment and Games limits key off the primary or secondary category.
  - Source: https://developer.apple.com/wwdc26/guides/app-store/
  - **Implication:** your category choice now also decides which parental time bucket the app lands in.
- **Featuring Nominations (since late 2024) [P]/[R].**
  - Found in App Store Connect under Featuring > Nominations. Types are App Launch, New Content, and App Enhancements. Up to 50 nominations at once via CSV. There is also an API: `GET /v1/nominations`.
  - Sources: https://developer.apple.com/news/?id=nx3eotat and https://developer.apple.com/help/app-store-connect/manage-featuring-nominations/nominate-your-app-for-featuring
  - **2026:** In-App Event badges in the Apple Games app: "In-Game Offer," "Now On Sale," and "Try Before You Buy." They become selectable after editorial picks a nomination (US first) [P].
- **WWDC26 (June 2026) creative assets [P].** Most items are "Now available" as of the Oct 5, 2026 developer news post.
  - **Product page headers**: new creative assets at the top of the product page.
  - **Search result assets**: creative assets in App Store and Apple Games search results.
  - **Asset Library** in App Store Connect: upload and pre-approve images and videos independently of a build, then reuse them across CPPs, In-App Events, and PPO tests.
  - **Product page preview** tool (Dark Mode, devices, iPhone Duo).
  - Creative assets are usable on CPPs and testable with product page optimization (PPO).
  - Apple Ads creative assets are "coming soon."
  - **iPhone Duo screenshots required starting April 2027.**
  - Sources: https://developer.apple.com/app-store/whats-new/ and https://developer.apple.com/news/
  - [R] Assets require iOS 27 or later.
- **Personalized Collections + "App Notes" (WWDC26) [P]/[R].**
  - Interest-based collections on the Apps, Games, and Search tabs. Each app carries an explanation of why it was recommended.
  - Based on usage, downloads, and other App Store signals.
  - Started US English, limited apps.
  - Placement factors are undocumented.
  - Sources: https://developer.apple.com/app-store/whats-new/ and https://macrumors.com/2026/06/15/app-store-gains-personalized-recommendations/
- **App Store on the web (Nov 3, 2025) [R].**
  - apps.apple.com became a browsable, searchable web store with categories and a Today tab. It is read-only (no installs from the browser).
  - **Implication:** product pages are crawlable web pages that web search and LLMs can cite.
  - Source: https://www.macrumors.com/2025/11/03/apple-launches-app-store-for-the-web/
- **App Replacement (Dec 14, 2026; iOS 27.2) [P/R].**
  - Migrates existing users to a new app from the same developer account with substantively the same purpose. Requires an entitlement request.
  - Useful when re-launching under a new bundle ID without losing the installed base.
  - Source: https://developer.apple.com/news/migrate-users-with-app-replacement
- **Liquid Glass icons (iOS 26, 2025) [P]/[R].**
  - Icon Composer makes layered icons for iOS, iPadOS, macOS, and watchOS. Apps not rebuilt got an automatic glass treatment.
  - Forum reports describe submission errors (ITMS-90022) when legacy PNG fallbacks are missing.
  - **Skill pointer:** check that the icon still reads at small sizes in clear, tinted, and dark modes.
  - Sources: https://developer.apple.com/icon-composer/ and https://developer.apple.com/design/human-interface-guidelines/app-icons

### 1.3 Analytics and monetization levers that affect ASO

- **Analytics overhaul (Mar 25, 2026) [P].**
  - 100+ new metrics, cohorts by download date, source, and offer, plus peer benchmarks (download-to-paid conversion, proceeds per download).
  - 2 subscription reports exportable via the Analytics Reports API. Up to 7 filters at once.
  - Source: https://developer.apple.com/news/?id=hh6v4b55
- **Offer codes for all IAP types [P, undated whats-new item; R: WWDC25]** (consumables, non-consumables, non-renewing subscriptions).
- **Retention Messaging [P]** (Nov 2026): a custom message or offer shown at cancel time.
- **Other new options [P]:** Group Purchases, Subscription Bundles and Suites, and monthly-with-12-month-commitment plans (not available in US or SG).
- **Apple Intelligence [P]:** Apple Foundation Models on Private Cloud Compute are free for Small Business Program apps with fewer than 2M first-time downloads.
  - Source: https://developer.apple.com/wwdc26/guides/app-store/

### 1.4 Apple Ads (formerly Apple Search Ads)

- **More ad slots in search results (2026) [R, multiple outlets].**
  - Announced Dec 2025. Extra ads began **Mar 3, 2026** in the UK and Japan, then all markets by end of March.
  - Ads can show at the top or further down the results. Advertisers can't choose the slot. Pricing stays CPT/CPI, and existing campaigns were eligible automatically.
  - **Implication:** organic rank 1 sits lower on screen for competitive terms, so conversion assets (icon, first screenshots, rating) matter more.
  - Sources: https://searchengineland.com/apple-ads-adds-more-ad-slots-to-app-store-search-results-467905 and https://www.macrumors.com/2026/01/23/more-app-store-ads-coming-soon/
- **Deep links in Apple Ads creatives [R-weak]**, reported for fall 2026 (Adjust): https://help.adjust.com/en/article/apple-ads-deep-links
- **Rebrand [R]:** Apple Search Ads is now "Apple Ads" (ads.apple.com).

### 1.5 Regulatory changes that affect conversion and monetization

- **US: Epic v. Apple [R, court documents].**
  - The Apr 30, 2025 injunction forced Apple to allow buttons and external purchase links on the US storefront with no commission.
  - The Ninth Circuit (Dec 11, 2025) largely upheld it, but allows a cost-based commission and parity rules on link placement. The case went back to the district court.
  - Apple petitioned the Supreme Court (May 2026). Cert was reportedly granted (June 2026). A stay was denied Aug 11, 2026.
  - **Status Dec 2026:** link-outs are allowed in the US, and final commission terms are pending.
  - Sources: https://law.justia.com/cases/federal/appellate-courts/ca9/25-2935/25-2935-2025-12-11.html and https://ipwatchdog.com/2026/06/30/high-court-grants-cert-in-apples-challenge-to-ninth-circuit-contempt-ruling-in-app-store-dispute/
- **EU DMA [R].**
  - Apple moves all EU developers to a single business model effective **Oct 1, 2026**.
  - The Core Technology Fee is replaced by a 5% Core Technology Commission (for apps outside the App Store).
  - IAP is 26%, or 15% for small business and for subscriptions after year 1. Alternative payment processing is 20%. Link-out is 15% (10% in programs).
  - IAP can now sit alongside alternative payments. Your payment-option choice is locked for 12 months.
  - No link-outs for users under 13.
  - Alternative marketplace and web-distribution eligibility was broadened, and notarization still applies.
  - Source: https://apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union and https://thenextweb.com/news/apple-eu-app-store-fees-dma-core-technology-commission
  - [R] The EC fined Apple €500M (Apr 2025) over anti-steering. Apple appealed.

---

## 2. Google Play changes, 2024 to 2026

### 2.1 Discovery surfaces

- **AI review summaries (Oct to Nov 2025) [R].**
  - Shown under "Users are saying," labeled "Summarized by Google AI," with tappable theme chips. Only for apps with enough reviews.
  - Source: https://www.gsmarena.com/google_play_store_now_has_ai_review_summaries-news-70121.php
- **AI Q&A, then Ask Play (I/O May 19, 2026) [P].**
  - "AI-powered Q&A ... already answers 95% of user queries."
  - Ask Play is a conversational overlay that recommends apps. "Ask Play highlights" summarize complex searches at the top of the results page.
  - Oct 13, 2026: Ask Play can generate **side-by-side app comparisons** that "summarize your store listing and user reviews."
  - Sources: https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play and https://developer.android.com/blog/posts/google-play-discovery-engagement-growth
  - [R-weak] Vendors observe that organic results start at around position 4, or after 2 to 3 screens of AI content, for broad conversational queries: https://www.yellowhead.com/blog/ask-play-gemini-google-io-2026-aso-strategy/
- **Play in Gemini (2026) [P].**
  - App discovery inside the Gemini app on Android and web. "Gemini matches their request to your store listing and key features" for one-tap install.
  - Drove 6M+ installs in 2 months. Now also via Gemini Live voice. Gemini has 1B+ MAU.
  - **This is first-party proof that the Play listing text is the input to LLM recommendations.**
  - Source: https://developer.android.com/blog/posts/google-play-discovery-engagement-growth
- **Play Shorts (2026) [P].**
  - A full-screen vertical video feed on the store, rolling out to US users and select developers first.
  - [R] Shorts can be shared as links that work on the web.
  - **Implication:** vertical video creatives become a store asset.
- **Game finder [P]** (Oct 2026, US English): explains *why* a game is recommended, based on "Gamer DNA."
- **You tab [P].** A personalized hub with 250M+ MAU showing content and offers from apps you use. Fed by Engage SDK and Play Console engagement tools (Promotional content / LiveOps).
- **Spotlight, curated spaces, topic browse pages [P]** (2024 to 2025): locally relevant content feeds on Apps Home, such as cricket in India and comics in Japan.
  - Source: https://developer.android.com/blog/posts/notes-from-google-play-a-look-back-at-the-tools-that-powered-your-growth-in-2025
- **Engage SDK / Collections [P].**
  - Personalized continuation content on the home-screen Collections widget, tablet Entertainment Space, and Play Store (Apps Home, You tab). Since mid-2026 it also shows on **store listings** for existing users.
  - 80+ markets, 9 verticals (Watch, Listen, Read, Shopping, Food, Social, Travel, Health & Fitness, Other). Adds less than 50 KB to the APK. Requires an interest form.
  - Sources: https://developer.android.com/guide/playcore/engage and the I/O 2026 post.

### 2.2 Play Console tools

- **Custom store listings (CSLs) [P]/[R].**
  - Up to 50, targeted by country, pre-registration state, user/buyer state, or **search keyword**.
  - Store listing groups let you override individual assets from a base listing.
  - **I/O 2026 [P]:** "When you click a keyword recommendation on your Grow overview page, Gemini creates a new custom store listing automatically tailored to that keyword."
  - [R-weak] Keyword CSLs reportedly don't change keyword ranking. They change what the user sees (conversion).
- **Gemini localization [P].**
  - Upload a CSV or Google Sheet and Gemini pre-populates listings across languages for review (2026).
  - **Free Gemini translation of app strings** (2025).
  - Free machine translation of store listings into ~29 languages has existed for years.
  - Sources: the I/O 2026 post and https://support.google.com/googleplay/android-developer/answer/9844778
- **Asset library [P]** (2025): upload from Drive, tag, and crop.
- **Metrics (2026) [P].** A new **reach** metric (total visibility on Play), "indirect value" of store listings, **traffic source breakdowns** tied to downstream engagement, retention, and monetization, cart conversion rate, churn reasons, and Gemini Q&A over stats.
- **Deep link emulator in Play Console [P]** (2026). Google's checklist for AI discovery:
  1. Keep listings, tags, and events fresh.
  2. Upload high-resolution media.
  3. Validate deep links.
  4. Integrate Engage SDK.
  - Source: the Oct 13, 2026 post.
- **[R-weak] Store Listing Experiments with Gemini variant suggestions** (late 2026). Not corroborated.

### 2.3 Quality and retention signals (ranking-relevant, official)

- **Quality signals Google names [P].** Play evaluates quality using "uninstalls (user loss rate), DAUs and MAUs," plus ad load, usability, performance, and content depth compared with peers.
  - **User-metric thresholds for "quality treatments" (beta):** user loss rate **under 5%**, DAU/MAU **over 8%**, measured over 24 of 30 days. Compare in Play Console > Statistics > "Compare to peers."
  - Source: https://developer.android.com/quality/core-value/user-metrics
- **Android vitals bad-behavior thresholds [P].**
  - User-perceived crash rate **1.09%** overall, 8% per phone model.
  - User-perceived ANR rate **0.47%** overall, 8% per phone model.
  - Watch thresholds: 4% crash, 5% ANR.
  - Exceeding them means Play "may reduce the visibility" (globally, or per device model) and may show a **warning on the store listing**.
  - New in 2025 to 2026: low-memory-kill, excessive partial wake lock, and memory (RSS+swap) metrics.
  - Source: https://developer.android.com/games/optimize/vitals
- **Fee incentives tied to quality [P].**
  - "Apps Experience" (apps) and "Level Up" (games) programs give reduced service fees from Sept 30, 2026 (AU, JP, EEA, UK, US; Korea by end of 2026).
  - Level Up titles also get You tab placement, featuring, and Play Points boosts.
  - Sources: https://developer.android.com/blog/posts/expanded-billing-choice-and-lower-fees-on-google-play and the Oct 2026 post.

### 2.4 Policy and platform

- **Metadata policy [P via Google policy page summaries; rules from 2021, still current].**
  - Title must be 30 characters or less.
  - No emojis, emoticons, or repeated special characters in the title, icon, or developer name. No ALL CAPS unless it's the brand.
  - No store-performance or ranking claims ("#1," "Best," "Top," "App of the year," "Popular," award badges) or price or promo text in the title, icon, or developer name.
  - Short description is 80 characters and must not include ranking claims.
  - The rules apply to all translations.
  - Source: https://support.google.com/googleplay/android-developer/answer/9898842 and https://support.google.com/googleplay/android-developer/answer/13393723
  - No evidence found of a 2024 to 2026 change in how the short description is displayed. It is still visible on mobile and believed to be indexed [R].
- **Android developer verification [P].**
  - Effective **Sept 30, 2026**: protections apply to installs from participating stores (Google Play, Galaxy Store, OPPO, and others [R]) in **Brazil, Indonesia, Singapore, Thailand** on certified devices running Android 8+.
  - Global rollout in **2027**. Google Play auto-registers about 99% of apps.
  - Limited-distribution accounts (50 devices) are available. An "advanced flow" lets power users sideload unverified apps.
  - Source: https://developer.android.com/developer-verification
- **Billing choice and fees (2026) [P].**
  - Service fee separated from the billing fee starting June 30, 2026 (US/EEA/UK).
  - Service fee is 10% on the first $1M and on auto-renewing subscriptions. The Play Billing fee is 5%. External links and alternative billing are allowed.
  - [R] US Epic v. Google: the injunction is in force. The proposed Nov 2025 settlement was later withdrawn. "Registered App Stores" are proceeding globally.
- **Pre-registration [P/R].**
  - A 90-day window per country, after which you must launch.
  - Optional rewards, but if offered they must be delivered.
  - Auto-install on launch (Android M+, Play 19.2+, Wi-Fi only if over 200MB).
  - Source: https://support.google.com/googleplay/android-developer/answer/9859047
- **Featuring on Google Play [R].**
  - New-launch featuring form: rating ≥ 3.0, launch within 4 months: https://support.google.com/googleplay/contact/featuring_review
  - **Promotional content (LiveOps)**: all games, and apps that meet premium-growth-tool eligibility. Per quarter, games get 4 broad + 2 targeted featuring requests and apps up to 6 broad + 2 targeted. Submit at least 14 days before start. Must be new or noteworthy (no evergreen content).
  - Source: https://support.google.com/googleplay/android-developer/answer/12932541
- **Google Play Points / Quests [P]:** Play Games Rewards are GA (2026), and Quests now include in-game rewards. These are re-engagement levers mainly for games.

---

## 3. LLM and AI-assistant discovery ("GEO for apps")

### 3.1 What is confirmed

- **Google Gemini [P].** It recommends apps by matching the user's need "to your store listing and key features." Ask Play answers and comparisons "summarize your store listing and user reviews."
  - **Conclusion:** the Play listing (full description and feature wording) and review content are the primary inputs. Write descriptions that answer explicit "use cases / who it's for / how it compares / offline? / pricing model?" questions, because comparisons pull exactly those attributes.
  - Sources: https://developer.android.com/blog/posts/google-play-discovery-engagement-growth and https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play
- **Apple [P].** Tags and Personalized Collections with "App Notes" are LLM- and signal-driven explanations built from App Store Connect metadata.
  - For Siri and Apple Intelligence, the developer hook is **App Intents / App Schemas** (WWDC26 sessions 343 and 240). This governs actions for *installed* apps.
  - I found no Apple statement that Siri recommends uninstalled apps [R].
  - Sources: https://developer.apple.com/documentation/appintents/apple-intelligence-and-siri-ai and https://developer.apple.com/videos/play/wwdc2026/240/
- **ChatGPT [R].**
  - The "Apps in ChatGPT" directory (Apps SDK) opened to submissions around Dec 2025, at chatgpt.com/apps. It is a separate channel: you'd build an MCP-based ChatGPT app.
  - For ordinary app recommendations, ChatGPT and Perplexity rely on web search plus training data. There is no app-store feed.
  - Sources: https://help.openai.com/en/articles/20001040 and https://openai.com/index/introducing-apps-in-chatgpt/
- **Research [R].**
  - arXiv 2510.18364 ("Understanding Mobile App Recommendation Dynamics in General-Purpose LLMs") finds:
    - LLMs use a broad, inconsistent set of criteria (16 identified) beyond classic ASO metrics.
    - Proprietary models are more stable than open models.
    - Recommendations can be steered by criteria in the prompt.
  - A vendor study (growthbykev, 2026) found visibility differs sharply per assistant, with about 4 apps recommended per answer.
  - Sources: https://arxiv.org/abs/2510.18364 and https://www.growthbykev.com/blog/generative-engine-optimization-mobile-apps

### 3.2 What the skill can check or fix automatically (web side)

1. **Landing page exists and is crawlable.** It should have server-rendered text with the app name, a one-line category descriptor, features, use cases, pricing model, platforms, FAQ, and store links. LLMs cite web pages and reviews, so consistency between the website and the store listing matters.
2. **Smart App Banner [P].** Place `<meta name="apple-itunes-app" content="app-id=123456789, app-argument=https://example.com/path">` in `<head>`.
   - `app-id` is required (the numeric Apple ID). `app-argument` is optional and should be a valid URL for deep context.
   - Safari on iOS only. Not shown inside frames or in the Simulator. Hidden automatically if the app is unavailable in the user's region.
   - Source: https://developer.apple.com/documentation/webkit/promoting-apps-with-smart-app-banners
3. **apple-app-site-association (Universal Links) [P].**
   - Served at `https://<domain>/.well-known/apple-app-site-association` with no file extension, over HTTPS with a valid cert and **no redirects**.
   - JSON uses `applinks.details[].appIDs` (`TEAMID.bundle.id`) and `components` (keys `/`, `?`, `#`, `exclude`, `comment`), plus optional `webcredentials` and `appclips`.
   - Each subdomain needs its own file.
   - Since iOS 14, Apple's CDN fetches the file within 24h, and devices re-check about weekly.
   - Entitlement format: `applinks:example.com`
   - Source: https://developer.apple.com/documentation/xcode/supporting-associated-domains
4. **Android App Links: assetlinks.json [P].**
   - Served at `https://<host>/.well-known/assetlinks.json`.
   - The manifest intent-filter needs `android:autoVerify="true"`, action VIEW, categories BROWSABLE + DEFAULT, and an http/https scheme.
   - On Android 15+, devices re-verify periodically (up to 7 days to propagate). On 14 and lower, only on install or update.
   - Test with `adb shell pm verify-app-links --re-verify PKG` and `adb shell pm get-app-links PKG`.
   - Source: https://developer.android.com/training/app-links/verify-android-applinks
   - [K] File format: `[{"relation":["delegate_permission/common.handle_all_urls"],"target":{"namespace":"android_app","package_name":"com.example","sha256_cert_fingerprints":["AA:BB:..."]}}]`, served as `application/json`. Use the **Play App Signing** certificate fingerprint, not the upload key.
5. **Structured data [R]/[K].**
   - Use schema.org `SoftwareApplication` / `MobileApplication`.
   - Google rich-result requirements: `name`, plus `offers.price` (0 if free), plus `aggregateRating` or `review`.
   - Recommended: `applicationCategory` (for example `GameApplication`, `HealthApplication`) and `operatingSystem`.
   - Also useful: `downloadUrl` / `installUrl`, `sameAs` (store URLs), `screenshot`, and `author`.
   - Validate with the Rich Results Test.
   - Source: https://developers.google.com/search/docs/appearance/structured-data/software-app
   - **Warning:** ratings in the markup must be real and visible on the page.
6. **Google web search "App Packs" [R].** Mobile web results show app carousels (separate for Android and iOS). Ranking is reportedly driven by title and description keywords plus rating.
   - Source: https://mobilemoxie.com/learn/glossary/app-pack/
   - Also, apps.apple.com pages are now a full web store and are indexable.
7. **Firebase App Indexing [K]** is deprecated. Use App Links plus Engage SDK plus web pages instead.

---

## 4. Off-store factors that drive store visibility

These items need human action. The skill should give pointers, not try to automate them.

- **Paid user acquisition raises organic installs (the "halo").**
  - arXiv 2504.16151 (2025) studied a natural experiment: shutting off ads at a large US game developer cut organic installs by about 20 to 30%. The mechanism is **paid installs raising category-chart rank**, which raises organic visibility. Every $100 of spend brought roughly 32 to 37 paid installs plus 2.2 to 2.8 organic.
  - Older industry figures (TUNE/Branch, about 1.5 organic per paid install) are weaker.
  - Counter-evidence: in search ads, organic traffic often **substitutes** for paid (37% to 99.5%). So brand-keyword ads on your own name give little incremental lift.
  - Sources: https://arxiv.org/abs/2504.16151v1 and https://www.revenuecat.com/blog/growth/how-paid-campaigns-affect-your-apps-organic-traffic
  - **Pointer:** concentrate paid bursts so install velocity spikes, for example at launch or around updates and events. Measure the organic baseline before and after.
- **Apple Ads.** Search results ads (now multiple slots), Search tab ads, Today tab ads, and product page ads. CPP variants exist per ad group. The Apple Ads Platform API offers keyword popularity (see 1.1).
- **Google App Campaigns** (inside Google Ads): automated across Search, Play, YouTube, Display, and Discover. App campaigns for pre-registration exist.
  - Source: https://support.google.com/google-ads/answer/9441344
  - Ad-targeted Play CSLs show only on AdMob.
- **Pre-launch demand.** Apple pre-orders can be 2 to 180 days for new apps, or 2 to 365 days for existing apps entering new regions. Apple doesn't notify buyers of date changes.
  - Source: https://developer.apple.com/app-store/pre-orders
  - Google pre-registration: 90 days per country, with an auto-install and rewards option.
- **Featuring outreach.**
  - Apple: Featuring Nominations in App Store Connect (submit at least about 3 weeks ahead for launches [K]). In-App Events and Apple Games offer badges.
  - Google: the new-launch featuring form plus Promotional content.
  - Both stores' editors favor platform-native tech: Apple's Liquid Glass, widgets, App Intents, Live Activities, and accessibility; Google's large-screen quality, Engage SDK, and Level Up guidelines [R/K].
- **In-store events and content.** Apple In-App Events appear in search results and on product pages, and are indexed in search per Apple's search page [P]. Google Promotional content (LiveOps) feeds Apps Home and the You tab.
- **Web landing page SEO and deep links.** Rank for "best X app" and "X app for Y" queries, because that content also feeds LLM answers. Include Smart App Banners and store badges. Use universal and app links so shared content opens in-app (good for retention), and deferred deep links via an MMP for attribution.
- **Social, UGC, and creators.** TikTok, Reels, and Shorts drive brand searches, and branded search volume plus install velocity lift rank [K/industry consensus]. Play Shorts now exist on-store.
  - **Pointer:** reuse creator-style vertical video as a Play Shorts asset or App Preview, and track it with CPP or CSL URLs plus campaign parameters.
- **Referral programs and K-factor.** In-app invites with deep links (universal/app links) and attribution (Apple's CPP URL with `ppid=`, Play `referrer=` parameter [K]).
- **PR and reviews on third-party sites.** These are cited by LLMs (Perplexity and ChatGPT browse the web), so press coverage and comparison or listicle articles matter for GEO.
- **Cross-promotion.** Promote your own portfolio via `SKOverlay` / `SKStoreProductViewController` with a CPP ID (iOS) [P: CPP page], and "More by developer" on Play.
- **Ratings prompts.** Use `SKStoreReviewController` / `requestReview` (iOS, at most 3 prompts a year [K]) and the Play In-App Review API. Respond to reviews: App Store Connect API `customerReviewResponses` [P] and the Play Developer Reply to Reviews API [K]. Review text now feeds AI summaries and comparisons on both stores, so replying and fixing recurring issues has a double payoff.

---

## 5. Retention and quality: why they matter for ranking

- **Google (explicit) [P].** Uninstalls (user loss rate), DAU/MAU, and returning users decide eligibility for "quality treatments." Android vitals breaches can reduce visibility and add listing warnings. Fee discounts (Apps Experience, Level Up) reward quality. Google's search policy says Play may use how users respond to results for a given query [R: Play search policy page].
- **Apple (implicit) [P].** "User behavior: downloads, ratings and reviews, and more." Personalized Collections use usage and downloads. Retention is not documented as a factor, but ratings and review summaries reflect it [P/R].
- **Industry consensus [R].** Install-to-retention (day 1, 7, 30), uninstall rate, and the conversion rate on a keyword's results page act as relevance feedback. A spike of installs that quickly uninstall can be demoted. A February 2025 claim that Google rewarded 60-day retention is unverified.
- **Pointer for the skill:** flag Android vitals over threshold, a rating under 4.0, and recurring negative review themes (by scraping the most recent reviews). Recommend fixing those before any metadata change.

---

## 6. Free tools and APIs an automated skill can use

None of these were live-tested from this sandbox (hosts blocked). Formats come from library source code and docs. The skill should probe each endpoint at runtime.

### 6.1 Apple: public, no auth

| Purpose | Endpoint | Notes |
|---|---|---|
| Search | `https://itunes.apple.com/search?term={q}&country={cc}&entity=software&limit={1-200}&lang={en_us}` | Entities: `software`, `iPadSoftware`, `macSoftware`, `tvSoftware` [R]. |
| Lookup | `https://itunes.apple.com/lookup?id={trackId[,id2]}&country={cc}&entity=software` or `?bundleId={bundle}` | Batch with comma-separated IDs [P: app-store-scraper common.js]. Add `country` for new apps [R]. |
| Rate limit | about **20 calls/min per IP** | Over that returns 403. Cache and back off [R: https://developer.apple.com/forums/thread/66399]. |
| Search hints (autocomplete) | `https://search.itunes.apple.com/WebObjects/MZSearchHints.woa/wa/hints?clientApplication=Software&term={q}` with header `X-Apple-Store-Front: {storefrontId},29` (US = 143441) | Returns up to 50 hints with a `priority` value (0 to 10000, a rough traffic proxy) [P: https://raw.githubusercontent.com/facundoolano/app-store-scraper/master/lib/suggest.js]. Undocumented. |
| Customer reviews | `https://itunes.apple.com/{cc}/rss/customerreviews/page={1-10}/id={trackId}/sortby={mostrecent\|mosthelpful}/json` | Max 10 pages × 50 = 500 reviews per country. Page 11 returns HTTP 400. Still working in 2026 per scraper vendors [R]. Undocumented. |
| Top charts (v2) | `https://rss.marketingtools.apple.com/api/v2/{cc}/apps/{top-free\|top-paid}/{10\|25\|50\|100}/apps.json` | No genre filter [R/K]. Legacy: `https://itunes.apple.com/{cc}/rss/topfreeapplications/limit=200/genre={genreId}/json` (also topgrossingapplications, toppaidapplications) [K, status uncertain]. |
| Product page HTML | `https://apps.apple.com/{cc}/app/id{trackId}` | Full web store since Nov 2025 [R]. Has subtitle, rating histogram, and so on. Scrape politely. |

- **Lookup/search result fields [K, stable]:** `trackId`, `trackName`, `bundleId`, `sellerName`, `artistName`, `artistId`, `description`, `releaseNotes`, `version`, `currentVersionReleaseDate`, `releaseDate`, `averageUserRating`, `userRatingCount`, `averageUserRatingForCurrentVersion`, `userRatingCountForCurrentVersion`, `screenshotUrls`, `ipadScreenshotUrls`, `appletvScreenshotUrls`, `artworkUrl60/100/512`, `primaryGenreName`, `primaryGenreId`, `genres`, `genreIds`, `price`, `formattedPrice`, `currency`, `contentAdvisoryRating`, `trackContentRating`, `minimumOsVersion`, `fileSizeBytes`, `languageCodesISO2A`, `supportedDevices`, `features`, `advisories`, `isGameCenterEnabled`, `sellerUrl`, `trackViewUrl`.
  - **The subtitle and keyword field are NOT returned.** Get the subtitle by scraping apps.apple.com. Keywords are private.

### 6.2 Apple: authenticated (the user's own app)

- **App Store Connect API [P/K].**
  - Auth: an ES256 JWT, `aud: appstoreconnect-v1`, 20-minute max lifetime, signed with a .p8 key.
  - Main endpoints:
    - `GET /v1/apps?filter[bundleId]=...`
    - `GET /v1/apps/{id}/appInfos`, then `GET /v1/appInfos/{id}/appInfoLocalizations` and `PATCH /v1/appInfoLocalizations/{id}`. Attributes: `name` (30), `subtitle` (30), `privacyPolicyUrl`, `privacyChoicesUrl`, `privacyPolicyText`.
    - `GET /v1/apps/{id}/appStoreVersions?filter[appStoreState]=PREPARE_FOR_SUBMISSION`, then `GET /v1/appStoreVersions/{id}/appStoreVersionLocalizations` and `PATCH /v1/appStoreVersionLocalizations/{id}`. Attributes: `description` (4000), `keywords` (100), `promotionalText` (170, editable live), `whatsNew` (4000), `marketingUrl`, `supportUrl`.
    - `POST /v1/appStoreVersionLocalizations` for new locales.
  - Screenshots: `appScreenshotSets` / `appScreenshots`, a reserve-then-upload-then-commit flow.
  - CPPs: `appCustomProductPages` and related versions and localizations. Nominations: `GET /v1/nominations` [P].
  - Reviews: `GET /v1/apps/{id}/customerReviews` and `POST /v1/customerReviewResponses`. The key needs the Admin or Customer Support role, and some reports say Customer Support returns 403 on POST [P/R].
  - Analytics: Analytics Reports API.
  - Docs: https://developer.apple.com/documentation/appstoreconnectapi
- **Apple Ads Platform API.** Keyword popularity (see 1.1).

### 6.3 Google Play: public, no auth

| Purpose | Endpoint | Notes |
|---|---|---|
| Listing page | `https://play.google.com/store/apps/details?id={pkg}&hl={lang}&gl={cc}` | Parse the `AF_initDataCallback` JSON blobs (google-play-scraper does this). Has title, short description (in meta/JSON), full description, rating, ratings count, installs bucket, screenshots, video, updated date, and "What's new." |
| Search | `https://play.google.com/store/search?q={q}&c=apps&hl=&gl=` | Results are now interleaved with Ask Play and AI modules [R]. |
| Autocomplete | `POST https://play.google.com/_/PlayStoreUi/data/batchexecute?rpcids=IJ4APc&hl={lang}&gl={cc}&...` with form body `f.req=[[["IJ4APc","[[null,[\"{term}\"],[10],[2],4]]"]]]` | Up to about 5 suggestions [P: https://raw.githubusercontent.com/facundoolano/google-play-scraper/main/lib/suggest.js]. Fragile and undocumented. |
| Web autocomplete fallback | `https://suggestqueries.google.com/complete/search?client=chrome&ds=and&q={q}`? | Unverified. Treat as experimental. |

### 6.4 Google Play: authenticated (the user's own app)

- **Google Play Developer (Publishing) API v3 [K, stable].**
  - Base: `https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{packageName}`
  - Auth: a service account linked in Play Console.
  - Flow:
    1. `POST /edits` returns an `editId`.
    2. `GET|PUT|PATCH /edits/{editId}/listings/{language}` with body `{language, title (30), shortDescription (80), fullDescription (4000), video}`.
    3. Optionally `POST /edits/{editId}/listings/{language}/{imageType}` (image upload; types phoneScreenshots, sevenInchScreenshots, tenInchScreenshots, tvScreenshots, wearScreenshots, icon, featureGraphic, tvBanner).
    4. `PUT /edits/{editId}/details` for `defaultLanguage`, `contactEmail`, `contactWebsite`.
    5. `POST /edits/{editId}:commit`.
  - Reviews: `GET /reviews` (last 7 days only [K]) and `POST /reviews/{reviewId}:reply`.
  - Custom store listings and experiments are NOT in the API [K]; they're Console-only.
  - Docs: https://developers.google.com/android-publisher

### 6.5 fastlane (pushing metadata from files) [P: fastlane source on GitHub]

**iOS (`deliver` / `upload_to_app_store`).** Files live at `fastlane/metadata/{locale}/`:

- Per-locale version values: `description.txt`, `keywords.txt`, `release_notes.txt`, `support_url.txt`, `marketing_url.txt`, `promotional_text.txt`.
- Per-locale app values: `name.txt`, `subtitle.txt`, `privacy_url.txt`, `apple_tv_privacy_policy.txt`.
- Root (non-localized): `copyright.txt`, `primary_category.txt`, `secondary_category.txt`, `primary_first_sub_category.txt`, and so on.
- `review_information/{first_name,last_name,phone_number,email_address,demo_user,demo_password,notes}.txt`
- `fastlane/metadata/default/` supplies fallback values for every locale.
- Screenshots go in `fastlane/screenshots/{locale}/`.
- Live-editable without a new version: description, release_notes, support_url, marketing_url, promotional_text, privacy_url, copyright.
- Source: https://raw.githubusercontent.com/fastlane/fastlane/master/deliver/lib/deliver/upload_metadata.rb

**Android (`supply` / `upload_to_play_store`).** Files live at `fastlane/metadata/android/{locale}/`:

- `title.txt`, `short_description.txt`, `full_description.txt`, `video.txt`
- `changelogs/{versionCode}.txt` (or `default.txt`)
- `images/{icon,featureGraphic,tvBanner}.png`
- `images/{phoneScreenshots,sevenInchScreenshots,tenInchScreenshots,tvScreenshots,wearScreenshots}/*.png|jpg`
- Source: https://raw.githubusercontent.com/fastlane/fastlane/master/supply/lib/supply.rb

**Skill recommendation:** read and write this exact directory layout. It doubles as the "fix" output format, which users can push with `fastlane deliver` / `fastlane supply`, or the skill can call the APIs directly.

### 6.6 Open-source libraries [R]

- **Node `app-store-scraper`** (facundoolano). Methods: app, list, search, developer, privacy (US only), suggest (up to 50, with priority), similar, reviews (10 pages, RECENT or HELPFUL), ratings (histogram), versionHistory, plus a memoized wrapper.
  - The repo was last pushed around Jan 2025, so maintenance is uncertain.
  - https://github.com/facundoolano/app-store-scraper
- **Node `google-play-scraper`** (facundoolano). Methods: app, list, search, suggest (up to 5), reviews (40 per page, paginated), similar, developer, permissions, datasafety, categories. v10.1.x released Nov 2025.
  - https://github.com/facundoolano/google-play-scraper
- **Node `aso`** (facundoolano): keyword difficulty and traffic heuristics built on the two scrapers. Old, but the heuristics are reusable.
  - https://github.com/facundoolano/aso
- **Python `google-play-scraper`** (JoMingyu): last release 1.2.7 (June 2024), possibly stale.
  - Newer alternatives: `play-store-scraper-ng` (Dec 2025, Python 3.11+, includes suggestions) and `gplay-scraper` (late 2025).
  - https://pypi.org/project/google-play-scraper and https://pypi.org/project/play-store-scraper-ng/
- **Python for Apple:** call iTunes Search/Lookup directly with `requests`. `app-store-scraper` (PyPI, cowboy-bebug) scrapes reviews but is old [K].

---

## 7. Checklist for the skill: what changed and what to tell users

| Area | Automatable check or fix | Manual pointer |
|---|---|---|
| Apple keywords | Dedupe against name and subtitle, strip spaces after commas, no plurals or duplicates, fill all 100 characters, per-locale use (including cross-localization, e.g. en-GB and es-MX on the US store [K]) | Pull popularity via the Apple Ads API if the user has an account |
| Apple CPP | Propose CPP keyword clusters (keyword field only) and CPP screenshot themes | Create the CPPs and assign keywords in App Store Connect, then submit for review |
| Apple tags | Make sure the description and screenshots state the core features explicitly | Review and deselect wrong tags in App Information |
| Screenshot captions | Lint for benefit plus keyword phrases, readability, and the first-3 rule | Produce new assets, including iPhone Duo screenshots by Apr 2027 and Liquid Glass icon checks |
| Review summaries (both stores) | Cluster recent reviews, find negative themes, draft replies | Fix the product issues and reply to reviews |
| Accessibility labels | Remind the user to fill them, and audit code for VoiceOver and Dynamic Type support | Publish the labels in App Store Connect |
| Age ratings | Check the category vs. the Time Allowances bucket and the social-media declaration | Answer the questionnaire |
| Google listing | Title ≤ 30 characters with no emojis or "#1/Best," short description ≤ 80 characters, full description with natural keyword density (about 2 to 3% [K]) and explicit use cases or comparisons for Ask Play and Gemini | Gemini keyword CSLs, Gemini localization, Play Shorts video |
| Google quality | Read the vitals thresholds and DAU/MAU targets | Fix crashes and ANRs, and enroll in Apps Experience or Level Up |
| Web and GEO | Generate the Smart App Banner tag, AASA, assetlinks.json, SoftwareApplication JSON-LD, and landing page copy with FAQ | Host the files, and do PR and comparison-article outreach |
| Featuring | Draft the nomination text (Apple) and promotional content plan (Google) | Submit at least 2 to 3 weeks ahead |
| Paid | None | Use bursts at launch and around events. Watch for brand-ad cannibalization |

## Open questions and uncertainties

- Whether Apple indexes screenshot captions for search (unconfirmed by Apple).
- The exact Apple keyword-field length (assume 100).
- Whether keyword CSLs on Google Play affect ranking (believed not to).
- Current status of the legacy iTunes RSS chart endpoints with genre filters, and the Google Play web autocomplete endpoint.
- Final US commission terms for Apple link-outs (Supreme Court case pending); US status of Google's settlement (withdrawn).
- Whether Siri or Apple Intelligence recommends uninstalled apps (no evidence).

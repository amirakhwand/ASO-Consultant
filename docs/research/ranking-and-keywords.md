# App Store Search Ranking & Keyword Optimization: Research Notes (iOS + Google Play)

Compiled 2026-12-16 for an open-source ASO skill.

**How this was researched:** WebFetch could not reach external hosts from this session (DNS blocked for appfigures.com, phiture.com, consultmyapp, and others), so everything here comes from WebSearch result synthesis, which includes snippets of the pages listed. Each claim has a source URL. Before putting a hard number into the skill, open the official pages directly (developer.apple.com, support.google.com).

**Confidence labels used:**
- **[Official]**: Apple or Google documentation, policy, or an Apple/Google research paper.
- **[Consensus]**: Strong industry consensus. Several independent ASO platforms agree, or it is long-standing practitioner knowledge.
- **[Single-source]**: One vendor or blog, unverified, or contested.
- **[Outdated?]**: The claim may no longer hold.

---

## 0. TL;DR rules for the skill

1. **iOS text relevance comes from the app name, subtitle, keyword field, primary category, and developer/company name. The description is NOT indexed. Promotional text is NOT indexed.** [Official]
2. **iOS combines words across name + subtitle + keyword field within the same localization**, so put each word in only one place, write single words separated by commas with no spaces, and skip plurals, "app", category names, and your company name. [Official, plus Consensus for the combination behaviour]
3. **Field weight on iOS is roughly name > subtitle > keyword field.** Put the most valuable term in the name. [Consensus]
4. **On iOS, each storefront indexes more than one locale**, for example US = English (US) + Spanish (Mexico) + others. Filling those secondary locales roughly doubles or triples the keyword space. Words are NOT combined across locales. [Official table exists; Consensus on the tactic]
5. **Google Play indexes the title (30 characters), short description (80), full description (4,000), and developer name, plus weak package-name signals.** It reads the full description semantically. Practitioner guidance is about 2–3% density for core terms (roughly 3–5 natural mentions), but Google's own policy forbids repetitive or keyword-list text. [Official for the fields and the policy; Consensus for the density heuristic]
6. **Behaviour signals decide which of the textually relevant apps wins.** These are downloads and velocity, conversion from search, ratings (average, volume, recency), retention and uninstalls, and on Play, Android vitals. Play officially may reduce visibility above a 1.09% user-perceived crash rate or a 0.47% ANR rate. [Official for vitals and Apple's "user behavior"; Consensus for the rest]
7. **Keyword strategy for new apps:** start with relevant long-tail, low-difficulty keywords you can realistically reach the top 10 for, then move toward head terms as downloads build. [Consensus]
8. **Measure in 2–4 week windows.** Change one group of fields at a time. iOS changes go out with a new app version. Play listing changes go live in hours but rankings take 3–21 days to settle. [Consensus]
9. **Never use competitor or trademarked names in metadata** (Apple 2.3.7 / 4.1, Play metadata policy), keyword stuffing, fake or incentivized reviews, or incentivized installs. [Official]
10. **2025–2026 changes:** custom product pages with assigned keywords can appear in search results (since Oct 29, 2025 per Apple news; third parties report July 2025). LLM-generated App Store tags exist (iOS 26). Apple Search Ads was renamed Apple Ads (April 2025). Screenshot-caption OCR indexing is contested and unconfirmed by Apple.

---

## 1. iOS App Store indexing

### 1.1 Indexed fields

| Field | Limit | Indexed? | Confidence | Notes |
|---|---|---|---|---|
| App name (title) | 30 chars | Yes, highest weight | Official / Consensus | Apple: search results weigh "text relevance (matches for your app's title, subtitle, keywords, and primary category)". https://developer.apple.com/app-store/search |
| Subtitle | 30 chars | Yes, 2nd weight | Official / Consensus | Same page. App Store Connect Help: "searchable … by app name, app subtitle, keywords, and your company name". https://developer.apple.com/help/app-store-connect/reference/app-information/app-information |
| Keyword field | 100 chars, comma-separated | Yes, 3rd weight, hidden | Official | "Keywords are limited to 100 characters total, with terms separated by commas and no spaces." https://developer.apple.com/app-store/product-page |
| Developer / company name | — | Yes, low weight | Official (company name searchable) / Consensus (low weight) | https://developer.apple.com/help/app-store-connect/reference/app-information/app-information ; https://appfollow.io/blog/best-practices-of-aso-search |
| Primary category | — | Yes | Official | "Your primary category and optional secondary category are indexed by our search algorithm." https://developer.apple.com/app-store/search |
| Secondary category | — | Yes, per Apple's wording | Official | Same page |
| In-app purchase display names (promoted IAPs) | Name 30 / description 45 | Name yes (mostly exact or partial match); IAP description no | Consensus (vendor tests) | IAP cards can show in search under the app. https://asodesk.com/blog/do-in-app-purchases-affect-aso-for-app-store/ ; https://appfollow.io/blog/advanced-app-store-optimization-how-to-use-in-app-purchases-to-gain-more-app-visibility ; https://asomobile.net/en/blog/in-app-purchases-as-an-aso-tool-monetization-visibility-and-app-growth/ |
| In-App Events (name + short description) | Name 30 / short desc 50 | Event cards appear in search; event metadata decides where | Official (appear in search) / Single-source (keyword-level indexing) | "In-App Events appear in App Store … search results." Up to 15 approved and 10 published at once. Not discoverable after the event ends. https://developer.apple.com/app-store/in-app-events ; https://www.apptweak.com/en/aso-blog/what-are-in-app-events-how-do-they-impact-aso |
| Custom product pages (CPP) | up to 70 CPPs | Since Oct 29, 2025 (Apple news; third parties report July 2025) a CPP can show in organic search for keywords you assign. The keywords must already be in your keyword field | Official (feature) / Consensus (details) | https://developer.apple.com/app-store/custom-product-pages ; https://www.mobileaction.co/blog/custom-product-pages-meet-organic-search/ ; https://adapty.io/blog/custom-product-pages-app-store ; https://www.apptweak.com/en/aso-blog/guide-to-custom-product-pages-cpp |
| Description | 4,000 | **No** | Official (not listed) / Consensus | Apple's text-relevance list leaves it out. Appfigures' CEO (June 2025): "fairly certain descriptions are not being indexed." https://x.com/arielmichaeli/status/1933614317045493848 |
| Promotional text | 170 | **No** | Official | "Promotional text doesn't affect your app's search ranking." https://developer.apple.com/app-store/product-page |
| Screenshot captions (OCR) | — | **Contested** (see 1.2) | Single-source / Contested | — |
| Reviews text | — | Not confirmed | Single-source | Some blogs claim it. An Apple patent exists on using reviews for app search (https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10437894), but a patent is not proof it is used. |
| LLM-generated App Store tags (iOS 26) | — | Generated from your metadata. Developers can deselect them. Effect on ranking is unknown | Official (they exist) / unknown impact | Apple: tags "generated using large language models (LLMs) based on the metadata you've provided". https://developer.apple.com/app-store/search ; https://techcrunch.com/2025/06/14/the-app-stores-new-ai-generated-tags-are-live-in-the-beta ; https://www.apptweak.com/en/aso-blog/apple-wwdc-2025-recap |

**Total indexable text per locale:** 30 + 30 + 100 = 160 characters, plus the developer name, category, IAP names, and events. [Consensus] https://studio.adalo.com/blog/app-store-keywords-field

### 1.2 Screenshot caption indexing (claimed June 2025): evidence check

- **The claim.** Ariel Michaeli (Appfigures CEO) reverse-engineered a June 2025 ranking shake-up, with anomalies clustered around June 5–9, 2025. He looked at apps that rose or fell abruptly and concluded "Apple's extracting keywords from screenshots." Appfigures published "The Biggest App Store Algorithm Change is Here". No dataset was released. https://x.com/arielmichaeli/status/1933614317045493848 ; https://appfigures.com/resources/guides/app-store-algorithm-update-2025
- **Counter-evidence.** ConsultMyApp ran a controlled check on June 16, 2025: 64 screenshot phrases across 8 apps. 36 did not rank, 27 were already explained by existing metadata, and 1 was an unexplained anomaly. Verdict: "no strong evidence Apple is broadly indexing screenshot titles." https://consultmyapp.squarespace.com/blog/-is-apple-now-indexing-screenshot-titles-on-the-app-store (via search snippet)
- Phiture's "ASO trends in 2026" reportedly says Apple has denied it, and AppTweak echoed that position. https://phiture.com/blog/aso-trends-in-2026/ ; https://www.apptweak.com/en/aso-blog/ai-reshaping-app-store-relevance . AppsOps says Apple has consistently declined to confirm it. https://appsops.store/news/custom-product-pages-organic-search-caption-ranking-2026
- Most "yes, it's indexed" articles come from vendors that sell screenshot or caption tools (appscreenshotstudio, stora.sh, shotlingo, and others). Treat these as biased.
- **Verdict: [Contested / Unconfirmed].** The skill should NOT tell users that captions are a ranking factor. It SHOULD tell users to write captions with keywords that match their target terms, because that is low-risk and clearly helps conversion. Users skim screenshots, not descriptions. Any indexing benefit would be a bonus.

### 1.3 Word combination behaviour

- Apple's algorithm builds search phrases from individual words found anywhere in the name, subtitle, and keyword field **of the same localization**. Example: name "Sleep Sounds" plus keywords "rain,meditation" can rank for "rain sounds" and "sleep meditation". **[Consensus]** https://www.apptweak.com/en/aso-blog/how-to-optimize-your-ios-keyword-field ; https://splitmetrics.com/blog/app-store-keyword-optimization/ ; https://dev.to/asoplaybook/how-to-use-the-app-store-keyword-field-without-wasting-100-characters-488h
- So use single words, not phrases, in the keyword field. Never repeat a word that is already in the name or subtitle. **[Official + Consensus]** Apple says to avoid "duplicate words".
- **Words are NOT combined across localizations.** "kids" in Spanish (MX) and "coloring" in English (US) will not form "kids coloring" in the US. **[Consensus]** https://www.apptweak.com/en/aso-blog/how-to-benefit-from-cross-localization-on-the-app-store ; https://appfigures.com/resources/aso/extend-keyword-list
- **Exact phrases and word order:** practitioners widely believe an exact phrase in the title ranks better than a phrase assembled from words in different fields, and that words placed next to each other in the name or subtitle get a proximity bonus. No public controlled study was found. **[Single-source / practitioner belief]**

### 1.4 Formatting rules for the keyword field

| Rule | Confidence | Source |
|---|---|---|
| Separate with commas and **no spaces** (spaces waste characters) | Official | https://developer.apple.com/app-store/product-page |
| Don't add plurals of words you already have in singular | Official (Apple says avoid them) | Same. AppTweak says English plurals are covered automatically. MobileAction says singular and plural sometimes rank differently. So: skip plurals by default and test only for high-value terms. https://www.mobileaction.co/blog/keyword-optimization-aso-app-store |
| Don't include category names or the word "app" | Official | https://developer.apple.com/app-store/product-page |
| Don't repeat your name, subtitle, or company name | Official ("duplicate words") / Consensus | https://www.mobileaction.co/?p=10849 |
| Stop words ("the", "a", "of", "with", "and", "app") are ignored, so leave them out | Consensus | https://buildfire.com/optimize-app-store-keywords/ ; https://www.apptweak.com/en/aso-blog/how-to-optimize-your-ios-keyword-field |
| Use numerals ("3d", "2", "5k") instead of spelled-out numbers to save characters | Consensus | practitioner standard (AppTweak / Appfigures keyword-field guides) |
| No competitor brands or trademarks | Official (Guideline 2.3.7 / 4.1) | https://developer.apple.com/app-store/review/guidelines/ |
| Changing the name, subtitle, or keywords requires submitting a new app version | Official / Consensus | https://splitmetrics.com/blog/app-store-keyword-optimization/ |
| Character waste check: an Appfigures example saved 7 characters just by removing spaces | Single-source | https://appfigures.com/resources/guides/keyword-optimization-app-store-connect |

### 1.5 Field weight hierarchy

- **Name > subtitle > keyword field > (developer name, IAP names).** **[Consensus]** across AppTweak, MobileAction, AppFollow, vmobify, and Semnexus. Apple publishes no weights. https://www.apptweak.com/en/aso-blog/app-store-ranking-factors ; https://vmobify.com/blog/aso-optimization-complete-guide
- Practical consequence: put the single most valuable non-brand keyword in the name, for example "Brand: Core Keyword Phrase". The subtitle holds the second cluster plus a benefit. The keyword field holds everything else.

### 1.6 Multi-locale cross-indexing (secondary localizations)

- Apple's official per-storefront table (App Store Connect Help → Reference → App Store localizations) lists each country's default localization and its "additional" localizations: https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations/ **[Official]**. Apple added 11 new languages on March 31, 2026, bringing the total to 50 localizations. India now has English (UK) as default plus Bangla, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu, and Urdu (12 in total). https://asoworld.com/en/blog/app-store-now-supports-11-new-languages-aso-localization-guide/ ; https://www.businessworld.in/article/apple-app-store-adds-10-indian-languages-in-massive-update-600616
- **Most-cited third-party table:** AppTweak's "App Store Localization: Primary and Secondary Languages", built from fake-keyword tests. https://www.apptweak.com/en/aso-blog/how-to-benefit-from-cross-localization-on-the-app-store . Its US row: **English (US) + Spanish (Mexico), Russian, Chinese (Simplified), Arabic, French, Portuguese (Brazil), Chinese (Traditional), Vietnamese, Korean.** asoagency says Apple lists 10 localizations for the US. **[Official: Apple's table lists English (US) plus these 9 additional languages, verified 2026-12-17 at https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations]**
- Other commonly cited rows (AppTweak / MobileAction / aso.dev):
  - UK: English (UK) (+ English (Australia) per AppTweak; asoagency disputes this and says Apple lists none)
  - Canada: English (Canada) + French (Canada)
  - Australia: English (Australia) + English (UK)
  - Most of continental Europe (e.g. Germany): local language + English (UK)
  - Most of Latin America (e.g. Colombia, Panama): Spanish (Mexico) + English (UK)
  - Sources: https://www.mobileaction.co/blog/app-store-cross-localization/ ; https://aso.dev/metadata/cross-localization/ ; https://asoagency.io/blogs/app-store-cross-localization
- **Each extra locale adds a full set of name, subtitle, and keyword fields (160 characters)**, of which 100 are keyword-field characters. Appfigures counts it as "100 new characters", ASOMobile as "+160". **[Consensus]** https://appfigures.com/resources/aso/extend-keyword-list
- **Caution:** the name and subtitle of a secondary locale are user-visible to anyone whose device language matches it. Keep them sensible, typically a translated or alternate brand + keyword, and use the keyword field for the bulk of the expansion. Words are not combined across locales.
- **Skill action:** build the locale table from Apple's official page each run if possible. Treat vendor tables as fallbacks.

### 1.7 Apple ranking system (official research)

- Apple's 2026 paper "Scaling Search Relevance: Augmenting App Store Ranking with LLM-Generated Judgments" (arXiv 2602.23234) describes two objectives: **behavioral relevance** (what users tap or download) and **textual relevance** (semantic fit to the query). A worldwide A/B test of the LLM-augmented ranker gave a +0.24% conversion lift, with the biggest gains on **tail queries**. **[Official, Apple research]** https://arxiv.org/pdf/2602.23234
- Implication: Apple search is becoming semantic. Exact-match stuffing matters less over time, and clear, descriptive metadata matters more. AppTweak's WWDC 2026 recap describes the same move from exact keyword matching toward semantic interpretation. https://www.apptweak.com/en/aso-blog/apple-wwdc-2026-recap

---

## 2. Google Play indexing

| Field | Limit | Indexed? | Confidence | Notes |
|---|---|---|---|---|
| App title | 30 chars (cut from 50 in 2021) | Yes, highest weight | Official (limit) / Consensus (weight) | https://support.google.com/googleplay/android-developer/answer/9898842 ; https://www.apptweak.com/en/aso-blog/how-to-prepare-for-new-google-metadata-policy-changes |
| Short description | 80 chars | Yes, 2nd. Also the main conversion field | Official (limit) / Consensus | https://support.google.com/googleplay/android-developer/answer/13393723 ; a 2017 Yellowhead test found the short description weak for ranking https://www.yellowhead.com/blog/google-play-short-description/ [Outdated?]. AppRadar cites "84.2% of successful improvements correlated with adding the target keyword to the short description" https://appradar.com/academy/app-store-ranking-and-keywords [Single-source] |
| Full description | 4,000 chars | Yes, the main long-tail and semantic field | Consensus | https://www.mobileaction.co/blog/google-play-store-ranking-factors/ |
| Developer name | 50 chars? | Yes, low weight. Editable in account settings | Consensus | https://www.mobileaction.co/guide/android-google-play-aso-guide/ |
| Package name (applicationId) | — | Weak signal. Cannot be changed after publishing, so choose it with keywords at creation time | Single-source / Consensus (weak) | https://medium.com/@DanielPeris/google-play-aso-url-package-search-ranking-factor-35c4ce938bdc |
| Category + up to 5 tags | — | Used for discovery and categorisation. Tags must be obviously relevant. Changes take up to 24 hours | Official | https://support.google.com/googleplay/android-developer/answer/113475 ; https://support.google.com/googleplay/android-developer/answer/9859673 |
| Review text | — | **Unconfirmed** | Single-source | Appalize says yes, most others are silent. https://www.appalize.com/blog/aso-strategies/google-play-aso-complete-optimization-guide |
| In-app product names | — | No evidence they are indexed | — | — |
| Promotional content (LiveOps) | — | Cards appear in Play surfaces. Search impact is undocumented | — | — |
| Backlinks / web signals | — | Claimed to matter (Google owns web search). They help indirectly through installs and web "App Pack" visibility | Single-source / Consensus (indirect) | https://businessofapps.com/?p=89141 ; https://tms-outsource.com/blog/posts/google-play-stores-ranking-algorithm/ |

### 2.1 Keyword density and frequency in the full description

- **AppTweak:** primary keywords at about 2–3% density (also stated as 2.5–3%), secondary at 1–2%. Repeat important terms but "avoid keyword stuffing". **[Consensus heuristic, not official]** https://www.apptweak.com/en/aso-blog/aso-for-google-play-app-store-optimization-guide-for-android ; https://apptweak.com/aso-blog/how-to-add-keywords-to-apps-on-google-play
- In practice, on a 2,500–4,000 character description, that works out to the core keyword about 3–5 times, plus synonyms and variants. Also place the core keyword in the first 1–2 sentences, which are visible above "About this app" and widely believed to carry more weight. **[Consensus]**
- **Google says:** there is no published density figure. "Text blocks or lists that contain repetitive or unrelated keywords or references violate our Store Listing and Promotion policy." "Excessive length, detail, improper formatting, or repetition can result in a violation." Google also says to "give an overview … using everyday language, not a list of keywords." **[Official]** https://android-developers.googleblog.com/2020/10/developer-tips-and-guides-common-policy.html ; https://support.google.com/googleplay/android-developer/answer/9898842 ; https://support.google.com/googleplay/android-developer/answer/13393723
- **Semantic understanding:** Play relies more and more on ML/NLP entity understanding rather than raw frequency. Use synonyms, related entities, and natural feature descriptions. **[Consensus]** https://neilpatel.com/blog/leverage-google-natural-language-aso/ ; https://tms-outsource.com/blog/posts/google-play-stores-ranking-algorithm/

### 2.2 Google Play metadata policy (rules the skill should lint for) [Official]

From https://support.google.com/googleplay/android-developer/answer/9898842 and /13393723:
- Title is 30 characters or fewer.
- No emojis, emoticons, or repeated special characters in the title, icon, or developer name.
- No ALL CAPS unless it is part of the brand.
- No text that implies store performance or ranking ("#1", "Best", "Top", "App of the year", "Best of Play 20XX", "Popular", award icons). The store listing best-practices page also discourages "New", "Free", "Discount", "Sale", "Million downloads" in the short description and graphics.
- Short description: no special characters, line breaks, emojis, or repeated punctuation.
- No misleading references to other apps or brands, and no keyword lists.

---

## 3. Ranking factors beyond text

### 3.1 Apple (official framing)
Apple: search results consider **text relevance** and **user behavior** (downloads, ratings and reviews), plus the primary category. "Ratings and reviews can affect ranking." **[Official]** https://developer.apple.com/app-store/search . Apple publishes no weights.

### 3.2 Google (official framing)
Google's consumer and developer help describes ranking in terms of relevance to the search, app quality / in-app experience, and user engagement. Some summaries also list editorial value and ads. A 2026 UK government submission names three criteria: **user relevance, app quality, user experience**. **[Official, quoted secondhand]** https://asogauge.com/blog/google-play-algorithm/ ; https://asoagency.io/blogs/google-play-ranking-factors

### 3.3 Factor-by-factor

| Factor | Store | Evidence | Confidence |
|---|---|---|---|
| **Download volume & velocity** (recent installs, especially from search for that keyword) | Both | Apple names downloads as user behavior. Vendors call velocity the main driver of keyword rank and charts. https://www.apptweak.com/en/aso-blog/how-search-ads-can-boost-your-apps-organic-keyword-rankings | Official (downloads) / Consensus (velocity) |
| **Conversion from search** (tap-through rate and install rate for a query) | Both | Apple's ranker uses "behavioral relevance" (clicks and downloads per query). https://arxiv.org/pdf/2602.23234 . Vendors believe Play measures per-keyword conversion. https://semnexus.com/google-play-vs-app-store-indexing-timelines-after-metadata-updates/ | Official (Apple paper) / Consensus |
| **Ratings average** | Both | Apple: ratings can affect ranking (official). Conversion by rating, using 5★ = 1.00 as the index: 4.5★ ≈ 0.96, 4★ ≈ 0.83 (NP Digital, 2024, 49 companies). https://neilpatel.com/marketing-stats/app-downloads-vs-ratings/ . 3★→4★ gives up to +89–92% conversion (Alchemer/AppsFlyer, vendor). https://www.appsflyer.com/blog/tips-strategy/app-ratings-reviews . The common belief that 4.0★ is a minimum threshold is unverified. | Official (affects ranking) / Single-source (numbers) |
| **Ratings volume & recency** | Both | Alchemer 2022: "review recency matters more than ever." https://www.alchemer.com/resources/blog/mobile-app-ratings-and-reviews-2022-benchmarks/ . Play shows ratings per country and per device type, weighted toward recent ones. | Consensus |
| **Retention / engagement / uninstall rate** | Play mostly, likely Apple too | Google stresses quality and engagement. Vendors list retention and uninstalls. No public study measures the weight. Claims that Play has used retention directly since late 2025 are unverified (https://appdrift.co/blog/app-retention-ranking-factor-2026). https://www.apptweak.com/en/aso-blog/google-play-ranking-factors | Consensus (factor exists) / Single-source (specifics) |
| **Android vitals (crashes, ANRs)** | Play | **Thresholds: overall user-perceived crash rate 1.09%, user-perceived ANR rate 0.47%, per-phone-model 8%.** "If your app or game exceeds a bad behavior threshold, Play may reduce the visibility of your title" and may show a warning on the listing. Measured as a 28-day rolling average. https://developer.android.com/topic/performance/vitals ; https://support.google.com/googleplay/android-developer/answer/9844486 ; https://android-developers.googleblog.com/2022/10/raising-bar-on-technical-quality-on-google-play.html | **Official** |
| **Update frequency / freshness** | Both | Practitioners see that regularly updated apps rank better. On iOS, each update is also the only chance to change keywords. Direct proof is weak. | Consensus (weak) |
| **Apple Ads (formerly Apple Search Ads) → organic** | iOS | The old automatic "launch boost" into roughly positions 8–10 no longer happens. Indirect effects remain: paid installs raise velocity and per-keyword conversion signals. Bidding on keywords where you already rank #1 risks cannibalization. No controlled study was found. https://www.apptweak.com/en/aso-blog/how-search-ads-can-boost-your-apps-organic-keyword-rankings ; renamed Apple Ads on April 14, 2025: https://ads.apple.com/news ; https://9to5mac.com/2025/04/14/apple-rebrands-search-ads-business-as-apple-ads | Consensus (indirect) / Single-source (magnitude) |
| **Google Ads App Campaigns → Play organic** | Play | Same indirect velocity logic | Consensus (indirect) |
| **Brand search volume** | Both | Off-store marketing (PR, social, web) creates branded searches, which bring high-converting installs and velocity. Brand terms are usually the biggest organic search source. | Consensus |
| **Backlinks / web presence** | Play | Indirect through Google web search App Packs and installs | Single-source |
| **CPP organic results** | iOS | Since Oct 29, 2025 (Apple news; third parties report July 2025), CPPs tailored to a keyword can lift conversion for that keyword, which in turn feeds behavioural relevance | Official (feature) / Consensus (effect) |

---

## 4. Keyword research methodology

### 4.1 Pipeline (consensus process across AppTweak, MobileAction, Appfigures, AppsFlyer)

1. **Seed list.** Describe the app's core job, features, use cases, audience, and problem terms in user language. Include synonyms, misspellings, and both "verb + noun" and "noun + noun" forms. Mine reviews of your app and competitors' apps for the words users use.
2. **Expand.**
   - App Store and Google Play **autocomplete** (type the seed plus each letter a–z). Free tools: AppTweak Keyword Suggest https://www.apptweak.com/en/free-aso-tools/keyword-auto-suggestions and AppFollow's free keyword tool https://appfollow.io/free-aso-tools/aso-keyword-tool . Open-source option: `aso-keyword-toolkit` on PyPI https://pypi.org/project/aso-keyword-toolkit/0.1.0/ . **Filter out competitor brand names that autocomplete returns.**
   - **Competitor keyword gap.** Take the titles and subtitles of the top 10 apps for each seed, plus the terms they rank for (from a paid tool if available). https://apptweak.com/en/aso-blog/app-store-keyword-research-guide
   - **Apple Ads keyword recommendations and Search Match** (free with an Apple Ads account).
   - **Google Trends** with the "YouTube / web search" proxy for seasonality.
   - **Play Console → Store performance / acquisition → search terms** (the organic search terms report, since 2018). https://android-developers.googleblog.com/2018/08/new-organic-acquisition-insights-now.html [Official; UI names may have changed]
   - **App Store Connect Analytics** shows downloads by source (App Store Search vs Browse vs referrers) but **no keyword-level search terms**, even after the March 2026 overhaul that added 100+ metrics. Keyword-level data comes from Apple Ads reports. https://developer.apple.com/app-store-connect/analytics ; https://techcrunch.com/2026/03/25/apple-overhauls-its-app-developer-platform-with-100-new-metrics-more-tools/ **[Official]**
3. **Score each keyword.**
   - **Popularity / volume.** Apple's search popularity is shown as 1–5 in the Apple Ads UI (https://ads.apple.com/app-store/best-practices/recommendations [Official]). ASO tools expose the underlying 5–100 number. About 90% of keywords sit at the floor of 5, which means "below threshold", not equal volume. The score is relative, per storefront, and not search counts. https://www.mobileaction.co/blog/apple-search-popularity-decoded/ ; https://adapty.io/apple-ads/glossary/search-popularity/ **[Consensus]**. Note: aso.dev reports more US keywords scoring above 5 since October 23, 2026, after Apple changed the metric to track recent volume. https://aso.dev/blog/apple-ads-popularity-recovery/ [Single-source, recent]
   - **Difficulty.** Vendor-computed, 0–100, from the strength of the apps already ranking. Not an Apple metric.
   - **Relevance.** Does a searcher for this term want exactly this app? Low-relevance traffic converts badly and hurts behavioral relevance. Score it manually or with an LLM on a 1–5 scale.
   - **Chance / rankability.** Compare your app's strength (installs, ratings count) against the apps in the current top 10.
4. **Prioritise.** "You'd rather rank #1 on a relevant keyword with medium volume than #50 on a very popular keyword." Ranking #1 on a keyword with popularity 5 sends almost no traffic. https://apptweak.com/en/aso-blog/app-store-keyword-research-guide
5. **Place keywords** using the field rules above. On iOS: highest-value term in the name, second cluster in the subtitle, single words in the keyword field. Add extra-locale keyword fields for overflow. On Play: title, then short description, then natural repetition in the full description.
6. **Track** rankings for 30–100 target keywords per locale, weekly.

### 4.2 Long-tail → head-term funnel ("keyword ladder") [Consensus]
- New apps with few ratings or downloads cannot rank on head terms ("music", "vpn", "budget"). Target 3–4 word long-tail phrases with low difficulty but real popularity (above 5 on Apple's scale, ideally 20+).
- Rank in the top 5–10 on those, collect installs and ratings, and grow velocity. Then move up to mid-tail terms and eventually head terms. Head words often already sit inside the long-tail phrases. https://www.mobileaction.co/blog/aso-keyword-research/ ; https://apptweak.com/en/aso-blog/app-store-keyword-research-guide
- Through word combination, the long-tail words also build up relevance for the head word.

---

## 5. Category rankings & top charts

- **Charts are per country**, and free and paid are separate charts. Charts are driven mainly by **download volume and velocity over a recent window** (hours to days), along with other factors Apple does not document. Apple reportedly tested adding ratings as a chart factor in 2013. https://apptopia.com/en/insights/app-store-rank-explained-what-is-an-apps-apple-google-store-ranking-and-what-impacts-it/ ; https://techcrunch.com/2019/08/26/downloads-need-to-rank-no-1-on-app-store-is-down-30-since-2016-for-apps-up-47-for-games **[Consensus]**
- A vendor (MWM) says charts reward acceleration over roughly 2–7 days, and ranks decay within days without sustained installs. https://mwm.ai/glossary/download-velocity [Single-source]
- Old benchmark data on downloads needed: Sensor Tower 2019 said about 174k downloads a day for #1 overall in US games. Distimo 2013 said about 23k a day for the top 50 free. [Outdated?] Category charts need far fewer downloads than overall charts, which is why choosing a category matters.
- **Top Grossing:** Apple removed the Top Grossing chart from the iOS App Store UI. Google Play still shows Top Grossing. Grossing charts rank revenue velocity. https://apptopia.com/en/insights/app-store-rank-explained-what-is-an-apps-apple-google-store-ranking-and-what-impacts-it/ [Consensus]
- **Incentivized installs are filtered:** Google said it monitors and filters incentivized installs, including removing them from top charts. https://android-developers.googleblog.com/2017/06/google-plays-policy-on-incentivized.html [Official, 2017]
- **Category choice strategy [Consensus]:** among the categories that genuinely fit the app, pick the one where your expected daily downloads reach a visible chart position. Less competition gives a better chance of reaching top charts. Relevance comes first: misplacing the app hurts conversion and can be rejected. Use the iOS secondary category as an adjacent hedge. https://sensortower.com/blog/the-ios-developers-guide-to-apple-app-store-categories ; https://www.apptweak.com/en/aso-blog/how-to-choose-a-category-for-your-app-or-game ; https://developer.apple.com/app-store/categories/ . Apple says the primary category "is particularly important for discoverability" and the category name is indexed, so the category word is a free keyword. [Official]
- Changing category resets your chart position (category history). One vendor claims re-indexing takes 1–4 weeks. [Single-source]

---

## 6. Iteration cadence & measurement

| Item | iOS | Google Play | Confidence |
|---|---|---|---|
| How metadata changes ship | Name, subtitle, keywords, and description only change with a new app version (needs App Review). Promotional text, CPPs, and in-app events can change without a version. | Listing edits ship without a new APK/AAB. Policy review usually takes hours to about a day. Tag changes take up to 24 hours. | Official / Consensus |
| First ranking movement | 24–72 hours after release | 3–7 days to begin | Single-source (Semnexus) https://semnexus.com/app-store-keyword-indexing-lag-ios-vs-android-timelines/ |
| Stabilisation | About 2–4 weeks | About 14–21 days. AppTweak's Spotify example took 3 weeks to stabilise | Consensus https://www.apptweak.com/en/aso-blog/how-often-should-you-update-your-app-store-metadata ; https://www.apptweak.com/en/aso-blog/measuring-the-effects-of-app-updates-on-keyword-visibility |
| Recommended evaluation window | 3–4 weeks before judging (AppTweak). Minimum 14 days. | Same | Consensus |
| Recommended cadence | Keyword or metadata iteration roughly every 4–6 weeks, timed with releases. Ship app updates every 2–4 weeks anyway. | Every 4–6 weeks for text. Run store listing experiments continuously for creatives. | Consensus |

**Method rules [Consensus]:**
- Change one variable cluster at a time. For example, keep the name constant while testing keyword-field swaps. Changing the name, subtitle, and keyword field together hides causality.
- Record a baseline before each change: ranks for the tracked keyword set, impressions, and conversion rate from App Store Search (ASC) or search conversion (Play).
- Control for confounders: seasonality, featuring, paid campaigns, and daily download volume all move keyword rank.
- On iOS you cannot A/B test the keyword field directly. Product Page Optimization tests only creatives (icon, screenshots, previews). Test keyword sets sequentially, or through subtitle or CPP variants. https://splitmetrics.com/blog/app-store-keyword-optimization/
- Keep keywords that rank top 10 and convert. Replace terms that rank worse than 50 or bring irrelevant traffic.

---

## 7. Penalties & risks

| Risk | Rule / consequence | Confidence | Source |
|---|---|---|---|
| Competitor or trademarked names in metadata | Apple 2.3.7: "avoid packing metadata with trademarked terms or popular app names". 4.1 Copycats: no references to popular apps or trademarks in any metadata field. Rejections are documented for keyword-field and subtitle brand use. Apple "may modify inappropriate keywords at any time". Play prohibits misleading references to other apps. | Official | https://developer.apple.com/app-store/review/guidelines/ ; https://developer.apple.com/forums/thread/791158 ; https://developer.apple.com/forums/thread/111168 ; https://support.google.com/googleplay/android-developer/answer/9898842 |
| Keyword stuffing | Play: repetitive or unrelated keyword lists violate the Store Listing & Promotion policy, which can lead to rejection, suspension, or reduced visibility. Apple: misleading or irrelevant metadata leads to rejection, and Apple can strip keywords. Algorithmically, stuffed listings also convert worse, which hurts behavioural rank. | Official | https://android-developers.googleblog.com/2020/10/developer-tips-and-guides-common-policy.html |
| "#1 / Best / Free / Top" in title or icon (Play) | Policy violation | Official | https://support.google.com/googleplay/android-developer/answer/9898842 |
| Fake reviews, incentivized ratings, rating gating | Play prohibits "any manipulation of ratings, reviews, or install counts", including incentivizing feedback. Apple 5.6.3 / 3.2.2 forbid manipulating reviews or charts and can lead to removal from the Developer Program. Apple limits the in-app rating prompt (SKStoreReviewController / AppStore.requestReview) to 3 times per 365 days per user. Custom pre-prompts that gate unhappy users are discouraged. | Official (policies); Consensus (3/365 limit as commonly cited) | https://support.google.com/googleplay/android-developer/answer/9898684 ; https://developer.apple.com/app-store/review/guidelines/ ; https://developer.apple.com/documentation/storekit/requesting-app-store-reviews |
| Incentivized installs / install farms | Play filters them from charts and may remove apps. They also lower retention, which hurts quality signals. Apple bans chart manipulation (Guideline 5.6.3 "Discovery Fraud"). | Official | https://android-developers.googleblog.com/2017/06/google-plays-policy-on-incentivized.html |
| Bad vitals | Reduced visibility and a warning on the listing (Play) | Official | see §3.3 |
| Misleading category | Rejection or recategorisation, and poor conversion | Official / Consensus | https://developer.apple.com/app-store/categories/ |

---

## 8. Field checklist for an automated audit

**iOS (per locale):**
- [ ] Name ≤ 30 characters. Contains brand + the top non-brand keyword. No competitor or trademarked terms.
- [ ] Subtitle ≤ 30 characters. No words repeated from the name. Contains the 2nd keyword cluster + a benefit.
- [ ] Keyword field ≤ 100 characters (bytes may matter for CJK). Comma-separated, no spaces, no duplicates of name or subtitle words, no plurals of existing words, no "app", no category names, no company name, no stop words, numerals instead of spelled-out numbers. Use all 100 characters.
- [ ] Secondary locales indexed in each target storefront are filled (e.g. Spanish (MX) for the US, English (UK) for EU and LatAm countries).
- [ ] Primary and secondary category are relevant, and the category word is not wasted in the keyword field.
- [ ] Promoted IAP display names use keywords (30 characters).
- [ ] In-app events are scheduled with keyword-relevant names and short descriptions.
- [ ] CPPs are mapped to keyword clusters, using keywords from the keyword field.
- [ ] Screenshot captions mirror target keywords (for conversion; indexing is unproven).
- [ ] Description is written for conversion only (not indexed). Promotional text is used for timely messaging (not indexed).
- [ ] Rating prompt is placed after a "success moment". Rating ≥ 4.5 is the target.

**Google Play (per locale):**
- [ ] Title ≤ 30 characters. Brand + top keyword. No emoji, ALL CAPS, "#1", "Best", "Free", or "Top".
- [ ] Short description ≤ 80 characters. 1–2 core keywords plus a value proposition. No emoji or repeated punctuation.
- [ ] Full description ≤ 4,000 characters. Core keyword in the first 1–2 sentences. Core keyword about 3–5 times (2–3%), secondary 1–2%. Synonyms and related entities. No keyword lists. Readable structure.
- [ ] Developer name is clean and optionally carries a keyword.
- [ ] Category plus up to 5 relevant tags.
- [ ] Android vitals: crash rate < 1.09%, ANR rate < 0.47%, no device above 8%.
- [ ] Custom store listings or localized listings for key markets. Store listing experiments running.

---

## 9. Items to flag as outdated or myth

- "Apple Search Ads gives new apps an automatic organic boost into the top 10." Not true anymore. [Outdated]
- "Apple indexes the description." False for iOS. Google Play does index the description. [Official]
- "Screenshot captions are confirmed ranking factors." Unconfirmed and contested. [Contested]
- "Google Play title can be 50 characters." It has been 30 since 2021. [Outdated]
- "Keyword density of X% guarantees ranking on Play." This is a vendor heuristic, not anything Google has published. [Single-source heuristic]
- Hard download-to-chart thresholds from 2013 and 2019. [Outdated]
- "Up to 35 CPPs." It is now 70, and with assigned keywords CPPs can appear in search results since Oct 29, 2025 (Apple news; third parties report July 2025). [Outdated]
- "Apple Search Ads". The product has been called "Apple Ads" since April 14, 2025. Popularity is shown 1–5 in the Apple Ads UI and 5–100 in tools.
- In-app events: "max 5 published". Apple's current page says 10 published and 15 approved. [Outdated]

## 10. Prior art noted
- An existing open-source "aso-skills" repo (Eronred/aso-skills, listed on the tessl registry, including a "category-positioning" skill) turned up in search: https://tessl.io/registry/skills/github/Eronred/aso-skills/category-positioning . It is worth reviewing for overlap and differentiation.

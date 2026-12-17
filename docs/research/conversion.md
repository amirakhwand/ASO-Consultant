# App Store Conversion Rate Optimization (CRO) — Research Notes for an ASO Skill

Research date: 2026-12-16. Scope: iOS App Store and Google Play product pages — what makes a person who sees an app actually install it.

**Confidence labels**
- **[HIGH]**: first-party Apple/Google documentation, or several independent sources agree.
- **[MED]**: a reputable vendor (SplitMetrics, StoreMaven/Phiture, AppTweak, Sensor Tower), or a single Apple/Google case study.
- **[LOW]**: a secondary or unsourced blog, an old study (before 2020), or a widely repeated figure whose original source could not be verified.

**Method note.** Direct fetches worked only for developer.apple.com and developer.android.com. These hosts were blocked in this session's network policy: apptweak.com, splitmetrics.com, phiture.com, support.google.com, play.google.com and android-developers.googleblog.com. Figures from those sites come from web search snippets and summaries, not full-page reads. They are labelled accordingly. Before publishing the skill, re-verify any [MED] or [LOW] number that sits on a decision path.

---

## 0. TL;DR — the conversion levers, in priority order

1. **First impression ("above the fold" in search).** Icon, title, subtitle or short description, rating, and on iOS the first 1–3 screenshots or the video poster frame. Most visitors decide from this alone, and on iOS many tap GET straight from the search result. [HIGH directionally, MED on the exact numbers]
2. **The first 2–3 screenshots.** They are the highest-leverage creative asset. Lead with the core value proposition as a benefit, in short captions that can be read at thumbnail size. [HIGH]
3. **Rating.** Moving from below 4.0 to above 4.0 is a step change in conversion, and Apple uses ratings in search ranking. Use only the native prompt APIs, at success moments. Sentiment gating ("Do you like the app?" before the prompt) is explicitly disallowed by Google, and custom prompts are disallowed by Apple. [HIGH]
4. **Intent matching.** Use Custom Product Pages (iOS, up to 70, with search keyword assignment since Oct 29, 2025) and Custom Store Listings (Google Play, up to 50, including targeting by search keyword). Apple reports "a 2.5 percentage point increase on average when referring people to a custom product page", "a 156% increase compared to the 1.6% average conversion rate on default product pages" [Official, https://developer.apple.com/app-store/custom-product-pages/, verified 2026-12-17].
5. **Test everything with native A/B tools.** Use Apple PPO (90% confidence, up to 3 treatments, at most 90 days) and Google Play Store Listing Experiments (90% confidence by default, which gives 1-in-10 false positives). Run tests in 7-day multiples. [HIGH]
6. **Video is not automatically good.** Apple's own case study (Simply Piano) shows a no-video page beating the video page by about 3%. Test it. [HIGH that it can hurt; MED on how often]
7. **Seasonal and LiveOps content.** Use In-App Events on iOS and Promotional Content on Google Play. Google cites more than 2x explore acquisitions during featuring, and +3.6% revenue and +5.1% 28DAU. Apple cites CBS Sports at +20% CVR with a seasonal CPP. [MED/HIGH]

---

## 1. User behavior on the store

### 1.1 How users decide
- **Decisive vs. explorer visitors.** StoreMaven research, widely cited since about 2016, splits visitors into "decisive" visitors (about 60%, sometimes quoted up to 70%), who install or leave based on the first impression, and "explorers" (about 40%), who scroll the gallery or the page. [MED/LOW: the original is a StoreMaven deck; the split is repeated by Branch and ASO World.] https://www.branch.io/resources/blog/3-app-store-optimization-ab-tests-every-developer-must-run/ ; https://asoworld.com/aso-glossary/decisive-users/ ; https://www.slideshare.net/slideshow/gad-maor-storemaven/58956846
  - Branch: "the majority of your store visitors don't swipe past your first two screenshots on iOS or scroll down the page on Google Play." [MED]
- **Time to decide.** Commonly cited as about 3–7 seconds for decisive users, and up to about 12 seconds of exploration for explorers (StoreMaven deck). Phiture/AppAgent's "Why 7 seconds could make or break your mobile app" is the source of the "7 seconds" figure. [LOW/MED] https://phiture.com/asostack/why-7-seconds-could-make-or-break-your-mobile-app-f41000fb2a17/
- **Install directly from the search result (iOS).** On iOS, users can tap GET in search or browse results without opening the product page. Apple counts these as impressions, not page views, so App Store "conversion rates" can exceed 100% when computed per page view. [HIGH, Apple Analytics definitions via AppTweak/Adapty]
  - Gummicube's estimate: only about 3% of search-originated users visit the full listing, and about 95% of search-originated iOS downloads come from the GET button in search results. [LOW: vendor extrapolation] https://www.gummicube.com/blog/app-attribution-for-search
  - AppTweak 2025 (US App Store): the average **install rate** (impression → install without a page view) is about 3.8%. Highest: Medical, 7.8%. Lowest: Games – Board, 0.6%. [MED] https://www.apptweak.com/en/aso-blog/average-app-conversion-rate-per-category
- **Search share of downloads.** Sensor Tower (2017–18 sample): about 65% of App Store downloads came from search (69% for apps, 56% for games). ASOdesk (2022): 64.7%. These are older numbers, but the ratio is stable across years. [MED] https://sensortower.com/blog/app-store-download-sources ; https://medium.com/blog-asodesk-com/aso-index-2022-64-7-of-app-downloads-in-the-app-store-come-from-search-c60bca2c88aa
- **Implication for the skill.** Optimizing the *search result card* (icon + title + subtitle + rating + first screenshots or video) matters more than optimizing the description.

### 1.2 Screenshot scrolling
- Only about 9–13% of users scroll through screenshots, according to various StoreMaven-derived figures. The StoreMaven deck shows 33% vs. 17% gallery scroll for different segments. [LOW/MED: numbers vary by source and era] https://www.appsflyer.com/blog/tips-strategy/app-store-screenshots/
- SplitMetrics (2018): only **11% of users reach the 5th portrait screenshot**, against 15% for landscape sets. [MED, older] https://splitmetrics.com/blog/apple-screenshots-scroll-depth/
- A practitioner estimate (unverified): optimizing screenshot slots 1–3 yields 70–90% of the available screenshot-set CVR lift. [LOW]

### 1.3 Description reading
- **About 2% of visitors tap "more" / "read more"** on the description. Sources: StoreMaven deck (2% and 5% for different stores), SplitMetrics ("no more than 2–2.5%" across thousands of tests), AppAgent ("<1%"), Chartboost ("<2%"). [MED: consistent across vendors] https://splitmetrics.com/blog/app-store-description-guide ; https://www.chartboost.com/glossary/
- Apple: "The first sentence of your description is the most important — this is what users can read without having to tap to read more." [HIGH] https://developer.apple.com/app-store/product-page/
- **Fold length.** Apple documents no fixed character count. Practitioner figures are about 170 characters (Intuit content design guide, possibly confused with the 170-character Promotional Text limit) and about 252–255 characters (ASO guides). The cutoff depends on line wrapping (about 3 lines on iPhone). **Recommendation: put the full value proposition in the first ~150 characters.** [MED]
- **iOS Promotional Text** (170 characters) sits *above* the description, so it is the first thing in the visible fold. It can be updated at any time without a new build. It does **not** affect search ranking. [HIGH, Apple]

### 1.4 Search vs. browse traffic
- Search visitors arrive with intent. Their conversion is typically higher and driven by relevance between the query and the visible creative. Browse/explore visitors need more persuasion, so they lean more on screenshots and video. [MED: practitioner consensus]
- The Azur Games case shows the danger of blended results: an icon test projected about +100% view→install, yet **conversion from key search queries dropped**. Tests that blend traffic sources can mislead. [MED] https://azurgames.com/blog/tests-showed-a-projected-100-increase-in-conversion-to-installs-caused-by-changing-the-app-icon-what-really-happened
- The eSIM case (FoxData): +9.85% from screenshots and +6.15% from the icon in the test, but only +1.63% overall conversion in the Explore channel. Lift varies by channel. [LOW/MED] https://foxdata.com/en/blogs/how-an-esim-app-unlocked-a-125-conversion-boost-through-competitor-intelligence/
- Google Play's AppTweak analysis: Play experiments do not split by traffic source, so variant groups can have different traffic mixes, which is a major source of false positives. [MED] https://www.apptweak.com/en/aso-blog/improving-a-b-tests-reliability-in-google-play

### 1.5 iOS vs. Android surface differences

| Element | iOS App Store | Google Play |
|---|---|---|
| Search result card | Icon, name, subtitle, rating and count, plus the **first 1–3 screenshots** (3 portrait or 1 landscape) **or the app preview video** (autoplays muted). Apple: "the first one to three images will appear in search results when no app preview is available." [HIGH] | Typically icon, title, developer, rating, size/tags. Screenshots and video appear in some layouts (large top-result cards, games) but not consistently. Short description reportedly shown in some cards and app cards [MED/LOW]. Since Sept 2025, "Guided Search" sub-queries and AI "visual card attributes" generated from metadata *and reviews* [MED, AppTweak I/O 2026 recap] |
| Video | Up to 3 previews, max 30 s, **autoplay muted**. The poster frame shows when autoplay is off. In search, the video replaces the screenshots [HIGH] | One YouTube promo video. The user must tap play. The feature graphic (1024×500) acts as the thumbnail/poster [MED/HIGH] |
| Screenshots | Up to 10 | Up to 8 per device type [HIGH, Play Console spec, commonly cited] |
| Short pitch | Subtitle (30 chars, indexed) + Promotional Text (170, not indexed) | Short description (80 chars, indexed) |
| Description | 4,000 chars, **not indexed** for search | 4,000 chars, **indexed** |
| Icon processing | Apple masks corners. iOS 26 Liquid Glass layered icons (Icon Composer), with light/dark/tinted/clear variants; the updated icon flows to the product page [HIGH] | 512×512 32-bit PNG, full square. Play applies a **30% corner radius** and drop shadow. No ranking, deal or Play-program badges [HIGH] |
| Ratings shown | Per territory (storefront) | Per country **and** device type (since Nov 2021/2022), **weighted toward recent ratings** [HIGH] |
| A/B testing | PPO: icon, screenshots, previews only | Store Listing Experiments: icon, feature graphic, screenshots, video, short and full description |
| Audience pages | CPP: up to 70, keywords for organic search, deep links (iOS 18+) | Custom Store Listings: up to 50, by country, user/buyer state, pre-registration, **search keyword**, URL |

Sources: https://developer.apple.com/app-store/product-page/ ; https://developer.android.com/distribute/google-play/resources/icon-design-specifications ; https://developer.apple.com/videos/play/wwdc2025/220 ; https://www.apptweak.com/en/aso-blog/google-i-o-2026-aso-updates

---

## 2. App icon

### 2.1 Principles
- Apple: "Your app icon is one of the first elements of your app that users see… communicates your app's quality and purpose… To ensure the icon is legible in all sizes, avoid adding unnecessary visual details." Apple recommends testing different options. [HIGH] https://developer.apple.com/app-store/product-page/
- Google Play icon specification [HIGH] https://developer.android.com/distribute/google-play/resources/icon-design-specifications:
  - 512×512, 32-bit PNG, sRGB, max 1024 KB. Upload a full square with no rounded corners and no drop shadow; Play applies a 30% radius and the shadow.
  - **Don't** use text or graphics that indicate ranking, promote deals or incentivize installs, indicate participation in a Play program, or otherwise mislead users. These are policy violations.
  - Illustrated art works full-bleed. Logos sit on the keyline grid. Avoid transparency, which picks up the Play UI background.
- Google Metadata policy: **no emoji, emoticons or repeated special characters** in the title, icon or developer name. No store-performance claims ("#1", "App of the year", "Top", "Best"). [HIGH] https://support.google.com/googleplay/android-developer/answer/9898842
- Practitioner principles that agree across sources [MED]:
  - One focal element, a simple silhouette, recognizable at about 40–60 px.
  - High contrast against **both** light and dark store backgrounds (and on iOS 26, tinted and clear modes).
  - **No words.** Text is unreadable at small sizes. One-letter or monogram marks are acceptable.
  - **Differentiate from the category.** Screenshot the top 10 search results for your main keyword. If every competitor is blue, test a contrasting color.
  - Keep brand continuity for known brands. Spiegel Online's modernized monochrome icon **decreased installs** on Google Play, likely because it broke recognition of the brand mark. [HIGH, Google case study] https://developer.android.com/stories/apps/spiegel-online
  - Games: characters and faces with expressive emotion usually beat logos (practitioner consensus, with many vendor case studies). [MED/LOW]

### 2.2 Measured icon uplifts
| Case | Change | Result | Source / confidence |
|---|---|---|---|
| Peak Brain Training (Apple PPO) | 3 icon treatments, 44 days, ~154K impressions per arm | Brain icon **+8% CVR at >98% confidence**. Orange icon −2.9%. Robot icon (the team's favorite) −3.5% | Apple [HIGH] https://developer.apple.com/app-store/product-page-optimization/ |
| SGN Cookie Jam (Google Play) | Icon background color change | **+8% conversions** | Android Developers Blog, 2015 [MED, old] |
| Mytona (SplitMetrics) | Halloween pumpkin-head icon | **+9.3%** vs. control | SplitMetrics [MED] https://splitmetrics.com/customers/mytona-app-icons-halloween-update/ |
| Social Point, Dragon City | Christmas icon | **+40%** (holiday period) | SplitMetrics [MED/LOW] |
| Agency redesign | New icon | +14.2% downloads | Medium/IconDesignLAB [LOW] |
| Spiegel Online | Modernized monochrome icon | **Decrease** in installs | Google [HIGH] |
| Azur Games | Icon | Projected +~100% overall, but **search CVR dropped** | Azur blog [MED] |

**Takeaway for the skill:** icon changes routinely move CVR by ±3–10%, and seasonal icons sometimes much more. Effects are frequently counter to team intuition, so always test.

---

## 3. Screenshots

### 3.1 Apple and Google rules
- Apple 2.3.3: screenshots "should show the app in use, and not merely the title art, login page, or splash screen". Text and image overlays are allowed. [HIGH] https://developer.apple.com/app-store/review/guidelines/
- Apple 2.3.7: metadata, including screenshots and previews, "should not include prices, terms, or descriptions that are not specific to the metadata type". [HIGH]
- Apple 2.3.10: no names, icons or imagery of other mobile platforms (no Android devices). [HIGH]
- Apple 2.3.8: screenshots and previews must suit a 4+ rating even if the app is rated higher. [HIGH]
- Apple product page guidance: up to 10 screenshots. The first 1–3 appear in search when there is no preview, "so make sure these highlight the essence of your app". Each later screenshot should focus on "a main benefit or feature". **If the app supports Dark Mode, include at least one Dark Mode screenshot.** [HIGH]
- Apple CPP tech talk: "Customize at least the **first two screenshots**, since they're seen first." [HIGH] https://developer.apple.com/videos/play/tech-talks/110361/
- Apple: accolades go at the end of the description or in promotional text. Apple-designated recognitions such as "Editor's Choice" should not be used as screenshot claims, per practitioner reading of Apple's guidance. [MED]
- Specs: the 6.9" iPhone size is 1320×2868 (portrait) or 2868×1320 (landscape). App Store Connect scales the largest size down to smaller devices. [HIGH] https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
- Google Play best practice: screenshots containing text need a **localized set per language**. No text indicating store performance or ranking ("#1", "Popular") anywhere in the listing. [HIGH] https://support.google.com/googleplay/android-developer/answer/13393723
- **Screenshot text as a ranking factor (iOS, 2025).** Appfigures and SplitMetrics report that since mid-2025 Apple extracts caption text for search relevance. AppTweak says there is no conclusive proof; Phiture says Apple denied OCR indexing. Separately, Apple's **App Store Tags** (iOS 26, AI-generated and human-reviewed) explicitly draw on "descriptions, categories, metadata, or screenshots", and developers can deselect tags in App Store Connect. [MED: contested] https://appfigures.com/resources/guides/app-store-algorithm-update-2025 ; https://techcrunch.com/2025/06/14/the-app-stores-new-ai-generated-tags-are-live-in-the-beta
  - **Skill guidance:** write captions with natural, relevant keyword phrases. This is low-risk and helps conversion either way, and it may help relevance and Tags.

### 3.2 A framework for the screenshot set
Synthesized from Apple guidance, the Apple tech talks, AppTweak, SplitMetrics, and practitioner teardowns (Appfigures, Adalo). [MED/HIGH]

1. **Slot 1 = core value proposition (the outcome, not the feature).** Answer "what is this, and why should I care?" in one glance. One promise only. Shows the app's hero screen proving the claim.
2. **Slot 2 = the main differentiator or "aha" feature.** Why this app rather than the competitor next to it in the results.
3. **Slot 3 = the second key benefit, or social proof.** For example "4.8★ from 200K reviews", "Used by 10M people", or a named press quote. Social proof must be real and attributable (Google prohibits unattributed or anonymous testimonials in the description; the same spirit applies to screenshots).
4. **Slots 4–6+ = supporting features, objection handling, and personalization/breadth.** Examples: "Works offline", "No ads", "Syncs with Apple Watch", privacy, integrations.
5. **Last slot = a closing CTA or breadth summary** (optional). Examples: "Start your free plan today", a feature grid.

Design rules:
- **Captions: about 3–7 words, at most 2 lines.** Use a large, bold, high-contrast font and test readability at about 120 px width (the search-result thumbnail). Adalo: "if the caption is unreadable and the screen is a gray blur at that size, redesign it." [MED] https://studio.adalo.com/blog/how-to-make-app-store-screenshots
- **Benefit-led, active verbs, plain language.** For example "Track spending automatically", not "Automated expenditure tracking functionality". [MED]
- **The image must prove the caption.** Show the UI that delivers the promised outcome. Use real-looking content (realistic data, not lorem ipsum). [MED]
- **Spiegel Online lesson:** adding explanatory captions *underperformed*. Google's write-up attributes this to the font size being too small to separate text from the image. [HIGH] https://developer.android.com/stories/apps/spiegel-online
- **Consistent visual system.** Use one palette, one type style, and a story flow. Panoramic or connected backgrounds encourage swiping (a practitioner claim; this is a good test candidate). [MED/LOW]
- **Device frames:** there is no consistent evidence either way. Frameless, zoomed-in UI often improves legibility at thumbnail size. Test it. [LOW]
- **Orientation:** test it. Rovio (Angry Birds 2) found **portrait beat landscape by about 13%** (99.7% confidence), even though earlier Rovio tests had favored landscape. ZiMAD (Bubble Birds 4) found a **landscape variant won by 18.4%**. AppTweak notes landscape is harder to scan but is common for games. Remember that on iOS search, portrait shows 3 images while landscape shows 1. [MED] https://splitmetrics.com/customers/rovio-app-screenshots-a-b-testing/
- **Localize captions** (Google requires a localized set when screenshots contain text). Culturally adapt imagery for key markets. Apple PPO example ideas include "highlighting localized or culturally relevant features". [HIGH]
- **Dark mode:** include at least one dark-mode screenshot if the app supports it (Apple). [HIGH]

### 3.3 Caption copywriting formulas (for skill templates)
- **[Verb] + [desired outcome]**: "Sleep better tonight", "Save 3 hours a week".
- **[Outcome] + without + [pain]**: "Budget without spreadsheets".
- **[Number] + [specific result]**: "Learn 10 words a day", "500+ recipes under 20 min". Specificity beats vague superlatives.
- **[Feature] → [benefit]** (two-line): "Smart reminders" / "Never miss a dose".
- **Social proof**: "Loved by 2M+ runners", "4.8★ on 100K ratings". Use numbers you can substantiate. No "#1" or "best" claims on Google Play.
- **Objection handling**: "No account needed", "Works offline", "Private by design".
- **Identity/audience**: "Built for nurses", "For beginners & pros". This doubles as CPP segmentation.
- Avoid: generic claims ("World's best app", which Apple explicitly discourages for subtitles), prices (Apple 2.3.7), ranking claims (Google), and all caps or repeated punctuation.

### 3.4 What to test first (prioritized)
1. The **first screenshot's message** (value prop A vs. B, outcome-first vs. feature-first). Apple lists "reordering screenshots, especially the first screenshot" as a common test theme. [HIGH]
2. **Caption style** (benefit vs. feature; short vs. long; font size).
3. **Order** of slots 1–3.
4. **Social proof** in slot 2 or 3.
5. **Orientation / layout** (portrait vs. landscape; panoramic).
6. **Seasonal variants** (time-boxed).
7. **Video vs. no video.**

Measured screenshot uplifts:
- World of Warships: Legends: seasonal Christmas screenshots gave **+15% average iOS conversion** across 4 storefronts (Canada +31.45%). [MED, SplitMetrics]
- Angry Birds 2: portrait over landscape, +13%. [MED]
- Bubble Birds 4: redesign, +18.4% (and a separate +32% claim). [MED/LOW]
- Headspace (M&C Saatchi): **+34% organic CVR** period-over-period (Dec 2023–May 2024), attributed partly to social-proof screenshots. This is not a clean A/B test. [LOW/MED] https://www.mcsaatchiperformance.com/case-studies/aso-case-study-for-headspace-mc-saatchi-performance/
- Counterexample: Angry Birds 2's seasonal holiday first screenshot **lost to evergreen art by 1.5%** (Apple PPO, 20 days, ~2M impressions per arm, 100% confidence). Seasonal is not automatically better. [HIGH] https://developer.apple.com/videos/play/tech-talks/110349/

---

## 4. App preview videos

### 4.1 Platform facts
- iOS: up to 3 previews, **max 30 s**, on-device footage. They "**autoplay with muted audio**… so make sure the first few seconds of your video are visually compelling." The poster frame appears whenever the video does not autoplay. [HIGH] https://developer.apple.com/app-store/product-page/
- iOS 2.3.4: previews "may only use video screen captures of the app itself". Narration and video or text overlays are allowed. [HIGH]
- On iOS search results, **the video takes the place of the first screenshots**. A weak video, or a weak poster frame when autoplay is off (for example in Low Power Mode or with autoplay disabled), therefore replaces your best screenshots in the most important slot. [HIGH: Apple says screenshots appear in search "when no app preview is available"]
- Google Play: one YouTube promo video. The user must tap play (no autoplay on the listing). The feature graphic is the poster. The video does not affect ranking. [MED] https://appradar.com/academy/google-play-app-store-optimization/promo-video

### 4.2 Evidence on impact
- **Video can hurt.** Apple's own PPO case: Simply Piano tested preview vs. no preview (12 days, ~430K impressions per arm), and the **screenshot-only page won by about 3.3% at 100% confidence**, "contrary to the developer's hypothesis". [HIGH] https://developer.apple.com/videos/play/tech-talks/110349/
- **Video can help.** StoreMaven-derived figures: about +20% (iOS) and +35% (Google Play) lift for videos in A/B tests. SplitMetrics: optimized previews average **about +16%**, and older game slides show "3 videos vs. no video: 5–30%". Spiegel Online: the video had a positive (modest) effect. [MED/LOW: vendor figures, partly undated]
- **Watch behavior** (StoreMaven): average watch time of about **4–6.5 s**; about a 10% drop-off every 5 s; good videos reach 40–55% completion; 2016 data showed ~55% finishing on iOS against ~45% on Google Play. [LOW/MED]
- **Rules of thumb:**
  - Show the core value in the **first 3–5 seconds** (StoreMaven deck: "show value in the first 5–10 seconds").
  - Design for **muted** viewing with burned-in captions.
  - Open with the most compelling in-app moment, not a logo or splash screen.
  - Choose the poster frame deliberately, because it is a screenshot in its own right.
  - Keep it short (15–30 s).
- **When to skip video:** when the app's value is better told by static benefit statements (utilities, finance, productivity, where the UI is not visually exciting), when you cannot produce a high-quality capture, or when a test shows no lift. Games and visually dynamic apps are the most likely to benefit. [MED]

---

## 5. Copywriting: title, subtitle, short description, description

### 5.1 Fields and limits
| Field | iOS | Google Play |
|---|---|---|
| Name/title | 30 chars, indexed | 30 chars, indexed. No emoji, all caps (unless brand), or performance claims |
| Subtitle / short description | Subtitle 30 chars, indexed | Short description 80 chars, indexed |
| Promotional text | 170 chars, not indexed, update anytime | n/a (use Promotional Content / LiveOps) |
| Keywords field | 100 chars, hidden | n/a |
| Description | 4,000 chars, not indexed by Apple search (but may feed Tags) | 4,000 chars, indexed |

Sources: https://developer.apple.com/app-store/product-page/ ; https://support.google.com/googleplay/android-developer/answer/9898842 ; https://support.google.com/googleplay/android-developer/answer/13393723

### 5.2 Rules from the platforms
- **Apple name:** "simple, memorable… easy to spell and hints at what your app does. Be distinctive. Avoid names that use generic terms or are too similar to existing app names." [HIGH]
- **Apple subtitle:** "explain the value of your app in more detail than the name allows… Avoid generic descriptions such as 'world's best app.'" [HIGH]
- **Apple description:** "a concise, informative paragraph followed by a short list of main features". Don't add unnecessary keywords. Avoid specific prices. Accolades go at the end or in promotional text. [HIGH]
- **Apple promotional text:** use it for "limited-time sales or upcoming features". It can change without review of a new binary. [HIGH]
- **Google Play Metadata policy** [HIGH] https://support.google.com/googleplay/android-developer/answer/9898842:
  - No misleading, improperly formatted, non-descriptive, irrelevant, excessive or inappropriate metadata.
  - **No unattributed or anonymous user testimonials** in the description.
  - No repetitive or unrelated keywords.
  - No store-performance or ranking claims in the title, icon or developer name ("#1", "Top", "App of the year").
  - No price or promotion in the title, icon or developer name ("free", "% off", "new" in some enforcement reports).
  - No emoji or repeated special characters in the title, icon or developer name.
  - "Length, detail, improper formatting, or repetition can result in a violation."
  - Google recommends **succinct descriptions**, because shorter ones are a better experience on small screens.
  - Secondary reports (AppTweak) describe warnings for words like "best", "first", "hot", "bonus" and "new" in the **short description** too. Treat these as risky. [MED]
- **Emoji in the Google Play *full* description:** not explicitly banned there (the ban is on title, icon and developer name), but Google's best-practices page advises against emoji and "irrelevant special character sequences". Use sparingly (a few as bullet markers at most) or not at all. [MED/HIGH]

### 5.3 Copy best practices (synthesis) [MED]
- **Title:** Brand + the core keyword/benefit when the brand is not self-explanatory (e.g., "Calm: Sleep & Meditation"). Stay within 30 characters.
- **Subtitle / short description:** a benefit-led value proposition plus the primary keyword phrase. Concrete and specific: "Plan meals & cut grocery costs", not "The ultimate food app".
- **First 1–3 lines of the description (the fold):** restate the value proposition in plain language. Answer *who it's for*, *what it does*, and *why it's better*. Include social proof if it is attributable ("Featured in The New York Times"; Apple prefers accolades at the end, so on iOS put them in promotional text instead).
- **Body:** short paragraphs, with scannable feature bullets grouped by benefit. Address objections (pricing model, privacy, offline use). End with a soft CTA ("Download now and start your first workout in 2 minutes").
- **Subscription transparency:** if the app is subscription-based, a brief, honest statement of the trial and pricing model builds trust (both stores have disclosure requirements for auto-renewables in-app). Don't put specific prices in iOS metadata (2.3.7). [HIGH for the price rule]
- **Keyword integration without stuffing:** on Google Play, mention core keywords naturally about 3–5 times across the description. Practitioner consensus warns against densities beyond about 2–3%, and Google penalizes repetition. On iOS the description has no direct search value, so write purely for conversion.
- **Measured example:** Spiegel Online changed the Google Play short description from "Germany's most popular news app" to "News and analysis by SPIEGEL ONLINE: Germany's leading news app." This gave **more than 10% more daily installs** and improved download rank versus competitors. A clearer, descriptive value statement won. [HIGH, Google] https://developer.android.com/stories/apps/spiegel-online

---

## 6. Ratings and reviews

### 6.1 Impact on conversion
- **Apptentive (now Alchemer) 2015**, survey of 350 US smartphone owners plus 160M app interactions:
  - **2★→3★ ≈ +340% conversion**; **3★→4★ ≈ +89%**; 2★→4★ up to ~+680%.
  - 96% would consider downloading a 4★ app, 50% a 3★ app, and about 15% a 2★ app.
  - These are survey-based estimates, old, but still the most cited. [MED/LOW] https://martech.org/app-store-ratings-a-single-star-jump-can-mean-340-percent-more-downloads ; https://www.alchemer.com/resources/blog/mobile-app-ratings-and-reviews-2022-benchmarks/
- **Apple:** ratings "influence how your app ranks in search". The summary rating is per territory. [HIGH] https://developer.apple.com/app-store/product-page/
- **Google:** the displayed rating is **weighted toward recent ratings** and is country- and device-specific. Fixing issues therefore raises the visible rating relatively quickly. [HIGH] https://support.google.com/googleplay/android-developer/answer/138230
- **Practical threshold:** aim for **≥4.0** (visual "4-star" threshold, user filters, featuring eligibility) and ideally **≥4.5** in competitive categories. [MED: practitioner consensus]

### 6.2 Review prompt policy (critical for the skill's automated fixes)
- **Apple 5.6.1:** "Use the provided API to prompt users to review your app… **we will disallow custom review prompts**." [HIGH] https://developer.apple.com/app-store/review/guidelines/
- **Apple, introduction to Section 3 / 5.6.3:** attempting to "manipulate reviews, inflate your chart rankings with paid, incentivized, **filtered**, or fake feedback" can lead to expulsion. "Filtered" feedback is the closest Apple text to a ban on review gating. [HIGH]
- **Apple 3.2.2(x):** apps "must not force users to rate the app, review the app… in order to access functionality". [HIGH]
- **Apple frequency:** the system prompt (`SKStoreReviewController` / `AppStore.requestReview` / SwiftUI `requestReview`) shows **at most 3 times in 365 days** per user. The system may silently not show it. Don't call it from a button. [HIGH] https://developer.apple.com/app-store/product-page/
- **Google In-App Review API** (verbatim rules) [HIGH] https://developer.android.com/guide/playcore/in-app-review:
  - "Trigger the in-app review flow after a user has experienced enough of your app or game to provide useful feedback."
  - "Don't prompt the user excessively."
  - "**Your app shouldn't ask the user any questions before or while presenting the rating button or card, including questions about their opinion (such as 'Do you like the app?') or predictive questions (such as 'Would you rate this app 5 stars').**" In other words, **sentiment gating is explicitly prohibited on Google Play.**
  - Surface the card as-is (no overlays, no resizing). Don't programmatically dismiss it.
  - A time-bound quota applies (unpublished; calling more than once in less than a month may show nothing). **Don't put the API behind a CTA button.** For an explicit "Rate us" button, deep link to the Play Store listing instead.
- **Best-practice timing** [MED/HIGH]:
  - Ask after a **success moment**: task completed, level won, 3rd–5th successful session, streak reached, order delivered.
  - Never on first launch, during onboarding, mid-task, after an error or crash, or right after a paywall or purchase failure.
  - Gate on *engagement signals* (sessions, days active, no recent crash), **not** on stated sentiment. Engagement-based gating is fine; asking "Are you enjoying the app?" before the system prompt is not, on Google, and is risky ("filtered") on Apple.
  - A separate, *non-gating* in-app feedback channel (e.g., "Send feedback" in settings) is fine.

### 6.3 Responding to reviews
- **Google:** "responding to a negative review can increase that rating by an average of **+0.7 stars**". [HIGH, Google Play Console marketing page; cited by Appbot] https://appbot.co/blog/increase-app-ratings-and-improve-app-reviews/
- **Academic** (Hassan, Bezemer, Hassan et al., Google Play dialogue study; >2K apps, >4M reviews): users are **about 6× more likely to raise their rating** after a developer response. In 84% of rating increases the new rating is 4–5★. Top reasons: the developer guided the user to a fix without an update (34%), shipped an update (24%), or communicated outside the store (13%). [MED: slides, peer-reviewed paper not read] https://www.slideshare.net/slideshow/studying-the-dialogue-between-users-and-developers-of-free-apps-in-the-google-play-store/111951834
- **Apple:** when you respond, "the reviewer will be notified and will have the option to update their review". Keep responses targeted and free of personal info, spam or marketing (5.6.1). [HIGH]
- Apple 5.6.4: excessive negative reviews and refund requests may be considered under the Developer Code of Conduct. [HIGH]

---

## 7. Custom Product Pages (iOS) and Custom Store Listings (Google Play)

### 7.1 iOS Custom Product Pages (CPP)
- **Up to 70 per app** (raised from 35; the older tech talk says 35). Vary screenshots, previews and promotional text. Each has a unique URL. They are reviewed independently of binaries. [HIGH] https://developer.apple.com/help/app-store-connect/create-custom-product-pages/configure-multiple-product-page-versions
- **Search keywords** (announced Oct 29, 2025, https://developer.apple.com/news/?id=gf6mgrs6; third parties report a rollout from July 2025): assign keywords from the latest approved version to a CPP so it shows in search instead of the default page. Each keyword combination should be unique to one page. Third-party reports say only keyword-field terms qualify, not title or subtitle terms. [HIGH for the feature, MED for the field restriction]
- **Deep links** (iOS 18+): tapping Open on a CPP routes to a specific in-app destination. [HIGH]
- Analytics appear after **at least 5 first-time downloads**. Post-install retention and proceeds are available per page. [HIGH]
- **Measured:** Apple: "Developers see a 2.5 percentage point increase on average when referring people to a custom product page. This is a 156% increase compared to the 1.6% average conversion rate on default product pages." (no date, period or traffic mix given). CBS Sports: **20% conversion rate** (March Madness page vs. default; the +48% YoY signups figure is not on this page, check the developer story). State of Survival: **33% conversion rate, 14% cost per install** (shown without a sign; read as lower). [Official, https://developer.apple.com/app-store/custom-product-pages/, verified 2026-12-17] Search ads variations (not re-verified): Baidu +10% install rate, Otto +12%. [HIGH, first-party] https://developer.apple.com/app-store/custom-product-pages/ ; https://developer.apple.com/videos/play/tech-talks/110361/
- Third-party: MobileAction reports CPP CVR rising from 42.1% (2023) to 55.8% (2024). Adapty (more than 1M Apple Ads ad groups) reports post-tap conversion of 63.9%→70.1% (+9.6%). [MED]
- **Note:** PPO tests are **not available on CPPs**.

### 7.2 Google Play Custom Store Listings (CSL)
- **Up to 50**, targeted by **country, user or buyer state** (e.g., inactive or churned users, pre-registration), **search keyword**, or a unique URL (campaigns). Play Console can recommend keywords and generate a tailored listing with Gemini. [HIGH via Google's promotional pages, seen in search snippets] https://play.google.com/console/about/customstorelistings/
- AppTweak framework: target only keywords where the app **already ranks in the top 10**, since only those drive meaningful CVR impact. [MED] https://www.apptweak.com/en/aso-blog/custom-store-listings-framework

### 7.3 How to use them (skill guidance)
- Map **keyword-intent clusters** to pages. For example, a fitness app might have "yoga" → yoga-led screenshots and "weight loss" → results-led screenshots.
- Map **audience segments**: beginners vs. pros, students, a specific sport or league, a game character or genre (as State of Survival did for RPG players).
- Map **paid campaigns**: match ad creative to page creative (message match).
- Use **seasonal pages**: CBS Sports, holidays, back-to-school, New Year.
- Customize at least screenshots 1–2. Compare against the default page, and check retention and proceeds, not just CVR.

---

## 8. Seasonality and LiveOps

### 8.1 iOS In-App Events
Source for all points: https://developer.apple.com/app-store/in-app-events/ [HIGH]
- Up to 15 approved and **10 published** at once. Each lasts up to **31 days** and can be promoted up to **14 days** before start.
- Event cards appear in search (to *installed* users; non-installed users see screenshots), on the product page, in Today/Games/Apps editorial and personalized slots, and in event search.
- Card fields: name (30 chars, title case), short description (50 chars), long description (120 chars). Media: 16:9 card (1920×1080 min) and 9:16 details page. No text or logos on media.
- Badges: Challenge, Competition, Live Event, Major Update, New Season, Premiere, Special Event.
- Good candidates: challenges, competitions, content launches. Poor candidates: daily tasks or rewards, price promos without new content, general awareness.
- Copy rules: no all caps, no repeated punctuation, no "#1" or "best", no prices.
- Impact: Apple publishes no benchmark. Phiture's case found events raised impressions, CVR and first-time downloads during the live window, with effects that faded after. AppTweak's 2026 benchmarks: **51% of top games ran more than 5 events in a year, against 38% of apps**. [MED] https://phiture.com/asostack/in-app-events/

### 8.2 Google Play Promotional Content (LiveOps)
- Google (Nov 2022): titles using LiveOps saw **+3.6% revenue and +5.1% 28DAU** versus similar titles (more than 70 LiveOps vs. control groups). [HIGH/MED] https://android-developers.googleblog.com/2022/11/supporting-and-rewarding-great-apps-and-games-on-google-play.html
- Google's Promotional Content page: apps that submit content and request featuring can see **more than 2× explore acquisitions** during the featuring window (analysis of about 6K events from more than 2K titles, Nov 2023–Jan 2024). [MED: snippet] https://play.google.com/console/about/programs/liveopsbeta/

### 8.3 Seasonal creative
- Can win big: World of Warships +15% iOS (+31% CA), Dragon City icon +40%, Mytona +9.3%. [MED]
- Can lose: the Angry Birds 2 seasonal first screenshot lost by 1.5% to evergreen art (Apple, 2M impressions per arm). [HIGH]
- **Skill guidance:** keep a seasonal calendar (New Year resolutions for health, fitness and finance; Valentine's for dating; back-to-school for education and productivity; Black Friday for shopping; Halloween and Christmas for games). Pre-build seasonal CPP/CSL sets and test them. Use promotional text on iOS for time-limited messaging, which needs no review of a new build.

---

## 9. Benchmarks (conversion rate)

**Definitions matter.**
- **Page-view CVR** = installs ÷ product page views.
- **Impression CVR** = installs ÷ impressions.
- **Install rate** (AppTweak) = direct installs from search or browse ÷ impressions.
- On iOS, page-view CVR can exceed 100% because of GET-from-search installs.
- **Google Play changed its primary listing metric in June/July 2026:** "Click-through rate (CTR)" (unique users clicking Install, Open or Pre-register ÷ listing visitors) **replaces the legacy "Conversion rate"**. Old acquisition-based metrics remain in Statistics. Benchmarks from before mid-2026 are not directly comparable. [MED/HIGH] https://support.google.com/googleplay/android-developer/answer/9859173

| Source (period) | Store | Metric | Figure |
|---|---|---|---|
| AppTweak (2025, US) | App Store | Avg CVR (page views → installs) | **8.56%**. Highest: Food & Drink 52.8%. Lowest: Games – Trivia 5.2% |
| AppTweak (2025, US) | App Store | Avg install rate (impressions → direct installs) | **3.8%**. Medical 7.8% high; Games – Board 0.6% low |
| AppTweak (2025, US) | Google Play | Avg CVR | **16.15%**. Auto & Vehicles 62.3% high; Games – Strategy 6.6% low |
| AppTweak (H1 2024, US), via Adapty | App Store / Google Play | Avg CVR | 25% / 27.3% (different period and dataset; shows volatility) |
| Apple (CPP page) | App Store default product pages (Apple gives no population or period) | Avg CVR | **1.6%** default page; 2.5 percentage points (156%) higher when referring people to a CPP [Official, verified 2026-12-17] |
| SplitMetrics 2024 report (secondhand) | Utilities | Avg CVR | ~39% App Store / ~20% Google Play |
| SplitMetrics (2019 medians) | App Store | CVR | Games 4.47%, Health & Fitness 18.52%, Music 32.46%, overall avg 26.4% [old] |
| MobileAction | App Store CPP | CVR | 42.1% (2023) → 55.8% (2024) |
| SplitMetrics Apple Ads 2026 report (2025 data) | Apple Ads search results | TTR/CR | 6.3B impressions, 495.6M taps, 315.6M downloads → implied **TTR ≈ 7.9%**, **CR (taps→installs) ≈ 63.7%** (computed from the reported totals) [MED] |

Sources: https://www.apptweak.com/en/aso-blog/average-app-conversion-rate-per-category ; https://adapty.io/blog/app-store-conversion-rate/ ; https://developer.apple.com/app-store/custom-product-pages/ ; https://splitmetrics.com/apple-ads-search-results-benchmarks-2026/introduction ; https://splitmetrics.com/blog/whats-a-good-app-store-page-conversion-rate/

**Skill guidance:**
- Don't judge CVR against a global average. Compare against (a) the app's own history by traffic source, and (b) **Play Console peer benchmarks** (median and 25th/75th percentiles by curated peer group, or a custom group of 8–12 apps, filtered by traffic source and country).
- On iOS, use App Analytics conversion by source type (App Store Search vs. Browse vs. Web Referrer vs. App Referrer).
- Games convert far lower than utilities and brand-led categories, and branded search traffic inflates CVR.

---

## 10. A/B testing methodology

### 10.1 Apple Product Page Optimization (PPO)
Sources: https://developer.apple.com/app-store/product-page-optimization/ ; https://developer.apple.com/help/app-store-connect/create-product-page-optimization-tests/overview-of-product-page-optimization ; https://developer.apple.com/videos/play/tech-talks/110349/ [HIGH]
- Tests **only the icon, screenshots and previews**. It cannot test the name, subtitle, description or promotional text. Up to **3 treatments** against the original. You choose the traffic allocation, and a user sees the same variant throughout.
- **One test at a time.** Max **90 days**. It cannot be edited once started. Treatments are shown only on iOS/iPadOS 15+. **Not available for CPPs**, Apple Watch or iMessage pages.
- New metadata in treatments needs App Review. **Alternate icons must ship in the binary.** Releasing a version that changes tested assets may affect results. Applying a treatment ends the test.
- Confidence indicator at **≥90%**. Treatments are ranked by estimated lift.
- Apple's own advice:
  - **Run at least one week, in 7-day increments** (to capture weekday/weekend cycles).
  - **Test one asset at a time.**
  - Make the differences notable, since subtle changes take longer to reach confidence.
  - Fewer treatments mean faster tests.
  - "A control winning is also a valid outcome."
  - Check downstream engagement and purchases for the winner, as Peak did.
- Treatments are shown across Today/Games/Apps, search, and external referrals. Results are blended across sources, so consider segmenting the analysis by source where App Analytics allows.

### 10.2 Google Play Store Listing Experiments (SLE)
- Tests the icon, feature graphic, screenshots, promo video, and short and full descriptions. Experiments can be default-graphics or localized. The official help page says **up to 2 variants** plus control (some third parties say 3; verify in the console). Experiments auto-stop after **6 months**. [MED/HIGH] https://support.google.com/googleplay/android-developer/answer/12053285
- Configurable **target metric**: **retained first-time installers** (kept at least 1 day; recommended for established apps) or **first-time installers** (smaller sample needed; better for small apps). [MED/HIGH]
- Configurable **confidence level**. Google: at 90%, "one in ten experiments may report a false positive". Raising confidence lowers false positives but needs more traffic. Phiture treats 90% as the minimum. [HIGH]
- Configurable **minimum detectable effect (MDE)**: a smaller MDE needs a larger sample. A difference below the MDE is reported as a draw. [HIGH]
- **Pitfalls:**
  - **False positives** are common because Play does not stratify by traffic source, and short tests or low-volume locales add noise (AppTweak).
  - The recommended mitigation is an **A/B/B design** (duplicate the treatment). If the two identical B arms diverge materially, distrust the result. A/A tests calibrate noise. [MED] https://www.apptweak.com/en/aso-blog/improving-a-b-tests-reliability-in-google-play
  - **Don't stop at the first "significant" reading.** Results cross the threshold and back multiple times. Precompute the sample size per market and run at least a full week. [MED] https://medium.com/@mateuszw/how-to-make-sure-your-play-store-experiments-deliver-statistically-valid-results-aea3c94c09a4
  - Scaled install counts in Play's reporting can confuse readers. One agency ran control-vs-control to check this. [LOW]
  - Validate the winner post-rollout. Compare pre and post CVR by source for 2+ weeks, because projected lifts often shrink (Azur Games: a projected ~100% lift did not hold in search).

### 10.3 General statistical rules for the skill
- **Duration:** minimum 7 days, in whole weeks (7, 14, 21). Avoid holidays and feature or ad bursts unless that is what you are testing. Apple and Adjust both recommend at least 7 days. [HIGH]
- **Sample size:** estimate it from the baseline CVR and MDE with 80% power (two-proportion z-test). Vendor floors vary widely (SplitMetrics: about 500–1,500 visitors per variant for large effects; CleverTap: at least 50 installs per variant as a bare floor). At typical CVRs of 5–30% and an MDE of 3–5% relative, the requirement is tens of thousands of visitors per arm. **Small apps should test bold changes (big MDE), not tweaks.** SplitMetrics suggests a lift of at least 3–4% is needed to matter. [MED]
- **Confidence:** 90% is the platform default on both stores. Use 95% for irreversible or brand-level decisions (such as an icon rebrand) or when running many tests. Account for multiple comparisons when testing 3 treatments.
- **Sequential testing / peeking:** neither store exposes always-valid p-values. Use a fixed horizon and don't peek-and-stop, or apply a conservative threshold (e.g., 95–99%) if you must stop early.
- **One variable per test**, or test bold "concept" variants first, then iterate on details.
- **Measure downstream:** retention, trial start and revenue per variant (Apple CPP analytics and Play's retained-installer metric). A screenshot that over-promises can lift installs but hurt retention.
- **Localize tests** to large markets separately, since results differ by country (World of Warships: Canada +31% against a +15% average).

---

## 11. Psychology and persuasion principles

These are well-established in behavioral science (Kahneman and Tversky; processing-fluency research). App-store-specific uplift figures for them are mostly vendor claims. [MED for the principles, LOW for specific uplift numbers]

1. **Clarity over cleverness (cognitive fluency).** Easy-to-process messages are judged more true and more likable. Prefer plain category words with a concrete benefit to puns or abstract slogans. The Spiegel short-description win (a descriptive value statement) illustrates this.
2. **Specificity.** "Save 3 hours a week" beats "Save time". Numbers and concrete outcomes are more credible. Avoid unverifiable superlatives (also a policy issue).
3. **Social proof.** Star rating, rating count, user counts, named press, awards (iOS: put awards in promotional text or at the end of the description), and expert endorsements matched to the audience. It must be attributable (Google bans anonymous testimonials in the description).
4. **Loss aversion / pain framing.** Frame some captions around the problem avoided ("Never miss a bill", "Stop losing receipts"). Don't overuse it. False urgency violates policy (no prices or sales in iOS screenshots; use promo text or events instead).
5. **Message match / relevance.** Mirror the searcher's query and the ad's creative in the first screenshot. This is the core rationale for CPP and CSL.
6. **Visual hierarchy and processing ease.** One message per screenshot, a large caption, consistent layout, and high contrast.
7. **Reduce perceived risk.** Mention "Free to start", "No account needed", "Cancel anytime" and privacy in the description fold or captions where allowed (no prices in iOS screenshots).
8. **Familiarity and brand trust.** Keep icon continuity for known brands (Spiegel's icon loss).
9. **Narrative sequence.** Screenshots should read as a story (problem → solution → proof → breadth), which keeps explorers swiping.

---

## 12. What the skill can automate vs. what it can only advise

**Automatable (from the repo or store metadata files, e.g. fastlane `metadata/`, `Info.plist`, Play `listings/`):**
- Lint title, subtitle, short description and description for:
  - length limits (30/30/80/170/4000/100);
  - banned terms on Google ("#1", "best", "top", "free", "new", emoji in the title, all caps);
  - prices in iOS metadata, "Android" in iOS metadata, keyword repetition and density, unattributed testimonials.
- Rewrite copy: a benefit-led subtitle or short description; a description fold (first ~150 chars) with the value prop plus proof; scannable bullets; a CTA.
- Generate screenshot caption sets using the formulas in section 3.3 (3–7 words), localized variants, and dark-mode reminders.
- Check review-prompt code:
  - flag custom review dialogs (iOS 5.6.1);
  - flag "Do you like the app?" gating before `requestReview` / `launchReviewFlow` (Google policy);
  - flag prompts triggered from buttons or at first launch;
  - suggest a success-moment trigger with engagement thresholds.
- Check icon assets: Play 512×512 PNG with no alpha corners, no baked-in rounded corners or shadow; iOS Icon Composer layered icon and dark/tinted variants present.
- Generate In-App Event and Promotional Content drafts, and a seasonal calendar.
- Generate CPP and CSL plans that map keyword clusters to page variants.
- Produce A/B test plans: hypothesis, single variable, duration in whole weeks, sample-size estimate, confidence level, A/B/B on Play.

**Advise only (needs a human, console access or design work):**
- Run PPO/SLE tests and read the results; ship alternate icons in the binary.
- Produce actual screenshot and video creative; choose the poster frame.
- Respond to reviews (provide templates and a triage process); fix the product issues behind low ratings.
- Request featuring (Apple editorial nomination form; Play featuring requests).
- Assign CPP keywords and deep links in App Store Connect; create CSLs in Play Console.
- Monitor CVR by traffic source against peer benchmarks; validate post-rollout lift.

---

## Source list (primary first)

**Apple**
- https://developer.apple.com/app-store/product-page/
- https://developer.apple.com/app-store/product-page-optimization/
- https://developer.apple.com/app-store/custom-product-pages/
- https://developer.apple.com/app-store/in-app-events/
- https://developer.apple.com/app-store/review/guidelines/ (2.3.3, 2.3.4, 2.3.7, 2.3.8, 2.3.10, 3.2.2, 5.6.1, 5.6.3, 5.6.4)
- https://developer.apple.com/videos/play/tech-talks/110349/ (Make the most of PPO)
- https://developer.apple.com/videos/play/tech-talks/110361/ (Make the most of CPP)
- https://developer.apple.com/help/app-store-connect/create-custom-product-pages/configure-multiple-product-page-versions
- https://developer.apple.com/help/app-store-connect/create-product-page-optimization-tests/overview-of-product-page-optimization
- https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
- https://developer.apple.com/videos/play/wwdc2025/220 (Liquid Glass icons)

**Google**
- https://developer.android.com/guide/playcore/in-app-review
- https://developer.android.com/distribute/google-play/resources/icon-design-specifications
- https://developer.android.com/stories/apps/spiegel-online
- https://support.google.com/googleplay/android-developer/answer/9898842 (Metadata policy)
- https://support.google.com/googleplay/android-developer/answer/13393723 (Store listing best practices)
- https://support.google.com/googleplay/android-developer/answer/12053285 (Store listing experiments)
- https://support.google.com/googleplay/android-developer/answer/9859173 (Acquisition reports / CTR metric)
- https://support.google.com/googleplay/android-developer/answer/138230 (Ratings)
- https://play.google.com/console/about/customstorelistings/
- https://play.google.com/console/about/programs/liveopsbeta/
- https://android-developers.googleblog.com/2022/11/supporting-and-rewarding-great-apps-and-games-on-google-play.html
- https://android-developers.googleblog.com/2021/08/making-ratings-and-reviews-better-for.html

**Vendors and research**
- AppTweak: CVR benchmarks 2025; Play test reliability; CSL framework; I/O 2026 recap.
- SplitMetrics: Rovio, ZiMAD, World of Warships and Mytona cases; scroll depth; Apple Ads 2026 benchmarks; description guide.
- StoreMaven/Phiture: decisive vs. explorer; video watch behavior; in-app events case; 7-second study.
- Alchemer/Apptentive ratings research; Hassan et al. review-response study.
- Gummicube, Sensor Tower, Branch, Appfigures, Adapty, MobileAction, Adalo, Medium (M. Wrzeszcz).

# Conversion: Turning Impressions into Installs

Last verified: 2026-12-16. Labels: **[Official]**, **[Vendor]** (SplitMetrics, StoreMaven/Phiture, AppTweak and similar), **[Old]** (before 2020).

Visibility gets you seen. Conversion gets you installed, and on both stores conversion feeds back into ranking (behavioral relevance). A listing that converts 20% better ranks better too.

## 1. How people actually decide
- About **60% of visitors decide from the first impression** without scrolling. Only ~11% reach the 5th screenshot, and ~2% open the description [Vendor].
- On iOS many people tap **GET straight from search results**. The search card shows the icon, name, subtitle, rating, and the **first 1–3 portrait screenshots (or 1 landscape) or the preview video** [Official]. Search drives ~65% of App Store downloads [Vendor].
- On Google Play the search card is mostly icon, title, developer, rating and tags. Screenshots and video show in some layouts. The listing page opens with the feature graphic or video, then screenshots, then the short description.
- **Priority order for conversion work:** icon → first 2–3 screenshots or video poster → title + subtitle/short description → rating → the rest.
- On Play, Apple Ads and Ask Play modules push organic results further down the screen (2026). That makes the search card's creative even more decisive.

## 2. Icon
- **[Official]**
  - iOS: 1024×1024, opaque. iOS 26 Liquid Glass uses layered icons (Icon Composer) with light, dark, tinted and clear variants, so check legibility in every mode.
  - Play: 512×512 PNG, full square. No ranking, deal or program badges.
- **Principles [Consensus]:**
  - One focal element.
  - Recognizable at 40–60 px.
  - High contrast on light and dark backgrounds.
  - **No words** (a monogram is fine).
  - **Stand out from the category:** screenshot the top 10 results for your main keyword. If everyone is blue, test orange.
  - Keep continuity for known brands: Spiegel's "modern" icon lost installs [Official, Google case study].
  - Games: expressive characters usually beat logos.
- **Measured results:**
  - Peak Brain Training: +8% from an icon change [Official, Apple PPO]. The team's favorite design lost by 3.5%.
  - Cookie Jam: +8% from a background color change.
  - Dragon City: Christmas icon +40% [Vendor].
- Icons routinely move conversion ±3–10%, often against intuition, so **always test**.

## 3. Screenshots: the highest-leverage asset
**Rules [Official]:**
- Apple 2.3.3: show the app in use, not just title art, a login screen or a splash screen. Overlays and captions are allowed.
- Apple 2.3.7: no prices.
- Apple 2.3.10: no other platforms' devices.
- Apple 2.3.8: suitable for a 4+ rating.
- If the app supports Dark Mode, include at least one dark screenshot (Apple).
- Localize screenshots that contain text (Google).

**The narrative framework:**
1. **Slot 1: core value proposition as an outcome.** One promise, with the hero screen proving it. ("Build habits that stick")
2. **Slot 2: the differentiator or "aha" feature.** Why this app rather than the one next to it in the results.
3. **Slot 3: the second benefit, or social proof.** Use real, attributable proof: "4.8★ from 120K ratings", "Featured in The Verge". No "#1" or "best" on Play.
4. **Slots 4–7: supporting features and objection handling.** "Works offline", "No account needed", "Private by design", integrations, widgets, Watch.
5. **Last slot (optional): breadth grid or soft CTA.**

**Caption rules:**
- 3–7 words, at most 2 lines.
- Bold, high-contrast type readable at **~120 px wide** (the search thumbnail). Spiegel's captions lost because the font was too small [Official].
- Benefit-led, with active verbs and plain words.
- The screen under a caption must prove the claim.
- Use realistic data, not lorem ipsum.
- Mirror your target keywords in caption language. That helps conversion (message match), may help Apple Tags, and is harmless if captions aren't indexed.

**Caption formulas:**
- `[Verb] + [outcome]`: "Sleep better tonight"
- `[Outcome] without [pain]`: "Budget without spreadsheets"
- `[Number] + [specific result]`: "500+ recipes under 20 min"
- `[Feature] → [benefit]`: "Smart reminders / Never miss a dose"
- `Social proof`: "Loved by 2M runners" (only if true)
- `Objection killer`: "No sign-up. Works offline."
- `Identity`: "Built for nurses". This one doubles as CPP or CSL segmentation.

**Orientation:** portrait shows 3 images in iOS search, landscape shows 1. Results vary: Angry Birds 2 found portrait +13%, Bubble Birds found landscape +18% [Vendor]. Test it.

**Seasonal sets:** they can win big (World of Warships +15%, CA +31%) or lose (Angry Birds 2's seasonal set lost by 1.5% to evergreen art [Official]). Test them, and keep them time-boxed.

**Specs:**
- iOS: up to 10 per device size. Largest iPhone set: 6.9" = 1320×2868 (scaled down for smaller displays). A 6.5" set (1284×2778 / 1242×2688) is still accepted as the iPhone fallback, so a missing 6.9" set on a live app is medium/low, not critical (`ios-app-store.md` §3, which also lists the `mediaType` keys for checking a live page). iPad 13" = 2064×2752. iPhone Duo sizes are required from April 2027 (WWDC26).
- Play: 2–8 per device type, 320–3840 px, ≤2.3:1. **≥4 at ≥1080 px** to be eligible for promotion. Foldable screenshots are required from April 2027.

## 4. Preview video
- **iOS:** up to 3 previews, ≤30 s, screen capture of the app only. They **autoplay muted**, and the video **replaces the first screenshots in search results**. A weak video costs your best slot. The poster frame shows when autoplay is off [Official].
- **Play:** one YouTube video. The user taps to play, and the feature graphic is the poster. Monetization must be off.
- **Evidence:**
  - Apple's Simply Piano test: **the page without video won by 3.3%** at 100% confidence [Official].
  - Vendor averages are about +16–20% when the video is good.
  - Average watch time is ~4–6 s [Vendor].
- **Rules:**
  - Put the core value in the **first 3–5 seconds**.
  - Design for sound-off, with burned-in captions.
  - No logo intro.
  - Pick the poster frame on purpose.
  - Keep it 15–30 s.
  - Games and visual apps benefit most; utilities often don't.
  - **Always A/B test video against no video.**

## 5. Copy

| Field | Goal |
|---|---|
| iOS subtitle (30) / Play short description (80) | A concrete benefit + keyword. "Plan meals & cut grocery costs", not "The ultimate food app". |
| iOS promotional text (170) | The first text on the page. Not indexed. Change it anytime without review: news, events, seasonal hooks, attributable awards. |
| Description, first ~150 chars | Who it's for, what it does, why it's better, plus proof. Only ~2% read further, but AI summaries and Ask Play read all of it. |
| Description body | Short paragraphs, feature bullets grouped by benefit, objections (pricing model, privacy, offline), soft CTA. On Play, weave keywords naturally. On iOS, write purely for people (it isn't indexed). |
| What's New | Name the user-visible change and its benefit, not "bug fixes". |

- Google's Spiegel case: changing the short description to a clear descriptive statement gave **>10% more daily installs** [Official].
- Clarity beats cleverness (cognitive fluency).
- Specific beats vague ("Save 3 hours a week").
- Be honest about subscriptions. No prices in iOS metadata (2.3.7).

## 6. Social proof & ratings
- Conversion steps up sharply around **4.0★**. Aim for **≥4.5** in competitive categories.
- 3★→4★ ≈ **+89%** conversion; 2★→3★ ≈ +340% [Old survey, still the most cited].
- AI review summaries sit at the top of the review section on both stores (2025–2026). Recurring complaint themes are now prominent, so fixing them is a conversion lever. See `ratings-reviews.md`.

## 7. Audience-matched pages
- **iOS custom product pages: up to 70.**
  - Vary screenshots, previews and promotional text.
  - **Assign keywords so a CPP replaces the default page in search results** (keywords from your latest approved app version; Apple announced this on Oct 29, 2025) [Official, https://developer.apple.com/news/?id=gf6mgrs6, verified 2026-12-17]. Third parties report only keyword-field terms qualify [Industry].
  - Deep links per CPP (iOS 18+).
  - Apple: "Developers see a 2.5 percentage point increase on average when referring people to a custom product page. This is a 156% increase compared to the 1.6% average conversion rate on default product pages." That is **2.5 percentage points** over a **1.6%** default-page average, a **156%** relative lift; all three numbers are Apple's own [Official, https://developer.apple.com/app-store/custom-product-pages/, verified 2026-12-17]. Apple gives no date, time window, sample or traffic mix (it doesn't separate Apple Ads, links and search), so treat it as a directional average, not a benchmark for search or page-view conversion. Apple's developer stories on the same page: CBS Sports, 20% conversion rate (March Madness page vs. default; mobile web visitors); State of Survival, 33% conversion rate and 14% cost per install (RPG-focused page vs. default; Apple shows the CPI figure without a sign, and we read it as lower) [Official, https://developer.apple.com/app-store/custom-product-pages/, verified 2026-12-17].
  - PPO isn't available on CPPs.
- **Play custom store listings: up to 50**, by country, search keyword, user state, pre-registration or URL. Gemini can generate a keyword CSL in one click (2026). Target keywords where you already rank top 10.
- **How to map pages:**
  - keyword-intent clusters ("yoga" → yoga-first screenshots)
  - audiences (beginners / pros)
  - paid campaigns (message match)
  - seasons
  - churned users (Play)
  Customize at least screenshots 1–2. Judge by retention and proceeds, not only conversion.

## 8. Conversion benchmarks
- AppTweak 2025, US:
  - App Store: page-view→install **8.56%** average (Food & Drink 52.8%, Trivia games 5.2%); impression→install 3.8%.
  - Google Play: **16.15%** average.
- iOS page-view conversion can exceed 100% because people install from search results.
- **Play switched to CTR (install button taps ÷ visitors) in July 2026.** Don't compare it with the old conversion rate.
- **Compare against your own history by traffic source, and Play's peer benchmarks**, not global averages. Branded search inflates conversion; games convert lower than utilities.

## 9. Persuasion checklist
- Clarity
- Specificity
- Social proof (attributable)
- Loss aversion ("Never miss a bill")
- Message match (query → first screenshot)
- Visual hierarchy (one message per frame)
- Lower perceived risk ("No account needed", "Cancel anytime")
- Brand familiarity
- Narrative sequence (problem → solution → proof → breadth)

## 10. What the skill can automate vs. advise
- **Automate:**
  - lint and rewrite copy
  - generate caption sets per slot, localized
  - screenshot brief per slot with the screen to capture
  - asset spec checks (`assets_check.py`)
  - CPP/CSL mapping plan
  - promotional text and event drafts
  - A/B test plans
- **Advise (needs a human or the console):**
  - produce the final art and video
  - pick the poster frame
  - run PPO/SLE tests and read the results
  - ship alternate icons in the binary for PPO
  - create CPPs/CSLs and assign keywords

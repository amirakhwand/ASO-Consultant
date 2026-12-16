# Google Play: Store Listing Reference

Last verified: 2026-12-16. Confidence tags: **[Official]** = Google's docs or policy; **[Industry]** = ASO vendors or practitioners; **[Unverified]** = single source or not readable at verification time. Check [Industry] and [Unverified] numbers before hard-coding them.

## 1. Text fields

| Field | Limit | Indexed for search | Notes |
|---|---|---|---|
| App name (title) | **30 chars** | Yes, strongest | Cut from 50 to 30 in 2021 [Official] (support.google.com/googleplay/android-developer/answer/9898842). Long titles may be cut short on some devices. |
| Short description | **80 chars** | Yes, 2nd strongest [Industry] | Shown on the listing above the fold. It's the hook. Don't repeat it verbatim in the full description [Official best practice] (answer/13393723). |
| Full description | **4,000 chars** | Yes, the main field for long-tail and semantic matching | Written in "everyday language, not a list of keywords" [Official]. |
| Developer name | ~50 chars | Yes, weak | Must not imply affiliation with another brand (Impersonation policy). |
| Category + tags | 1 category; up to 5 tags [Industry] | Used for categorization, Ask Play, Gemini, collections | Google: "Regularly update your descriptions, tags, and events" [Official] (developer.android.com/blog/posts/google-play-discovery-engagement-growth). Tag changes take up to 24 hours. |
| Package name | fixed after publish | Weak signal [Industry] | Pick a descriptive one at creation. You can't change it later. |
| Release notes ("What's new") | 500 chars per language | No | Shown to people updating the app and on the listing. |

**There is no hidden keyword field.** Google: search "takes multiple factors into account, such as app titles, developer names and app descriptions", and uses "app title, description, category, images, app content, and functionality" [Official] (answer/9042516, answer/11906913).

### Keyword placement on Play [Industry consensus]
- **Title:** brand + the #1 keyword phrase, e.g. `Habitly: Habit Tracker`.
- **Short description:** the #1 phrase again, plus the 2nd cluster, written as a benefit.
- **Full description:** put the core phrase in the first 1–2 sentences, then use it naturally 3–5 times across 2,500–4,000 characters (about 2–3% density; a vendor heuristic, not a Google number). Use synonyms, related entities and use-case phrasing. Google reads text semantically.
- Never add a "Keywords:" block, a comma list of terms, or vertical word lists. These violate policy.

## 2. Metadata policy (lint rules) [Official]
Source: Metadata policy https://support.google.com/googleplay/android-developer/answer/9898842 and Developer Program Policy.

Core rule: **"Don't use text or image in the app title, icon, or developer name that indicate store performance or ranking, price or promotional information, or that suggests relations to existing Google Play programs."**

Violation examples Google lists:
1. ALL CAPS, unless it's part of the brand name
2. Special-character sequences that are irrelevant to the app
3. Emojis, emoticons (including kaomoji) and special characters
4. Misleading symbols (e.g. a fake notification dot on the icon)
5. Misleading text

Also prohibited anywhere in the listing:
- Unattributed or anonymous user testimonials
- Data comparisons of apps or brands
- Word blocks and vertical or horizontal word lists
- "Excessive length, detail, improper formatting, or repetition"

Store-performance examples from Google's 2021 guidance: "App of the year", "#1", "Best of Play 20XX", "Popular", award icons.

**Enforcement nuance [Industry]:** reviewers also reject "top", "best", "first", "free", "sale", "% off", "new", "no ads", "download now" and "install now" in the title, icon and developer name. Enforcement is uneven: many live apps still use "free". The skill treats ranking and price terms as **critical**, and other promo or CTA words as **high-risk**.

**Short description [Industry/Official best practice]:** no emoji, no repeated punctuation, no line breaks. Avoid "best", "#1", "free" and "new" here too.

## 3. Graphic assets

| Asset | Spec | Source |
|---|---|---|
| Icon | 512×512, 32-bit PNG, sRGB, ≤1024 KB, **full square**. Play applies the 30% corner radius and the shadow; don't pre-round or add a drop shadow. Use an opaque background (transparent areas show the Play UI color). | [Official] developer.android.com/distribute/google-play/resources/icon-design-specifications |
| Icon don'ts | No text or graphics showing ranking, deals or install incentives, Play program participation, or anything misleading | [Official] same page |
| Feature graphic | **1024×500**, JPEG or 24-bit PNG (no alpha). **Required to publish.** Keep key elements out of the edge cutoff zones. Serves as the video's poster image. | [Official] answer/9866151 |
| Phone screenshots | **2–8**, each side 320–3,840 px, long side ≤ **2.3×** short side, JPEG or 24-bit PNG (no alpha), ≤8 MB each. **Apps need ≥4 at ≥1080 px to be eligible for promotion and recommendation surfaces** (games: 3+ at 16:9 or 9:16). | [Official] developer.android.com/google/play/requirements/screenshots-android-cli |
| Foldable screenshots | 3–8, with at least one each at 1:1, 4:3 and 10:16. Uploads open Nov 2026. **Required from April 2027** for new apps and listing updates (apps: 3 foldable + 2 phone; games: 3 foldable + 1 phone). | [Official] developer.android.com/blog/posts/google-play-adaptive-quality-standards |
| Tablet 7"/10" | Up to 8 each, 1,080–3,840 px | [Official] |
| Chromebook | 4–8 at exactly 16:9 or 9:16 | [Official] |
| Wear OS | ≥1 screenshot at 1:1, UI only: no frames, no added text, no transparency | [Official] Wear quality guidelines |
| Promo video | One YouTube URL, public or unlisted, not age-restricted, **monetization off**, no playlist. About 80% should show real in-app footage. The user taps to play. | [Official] answer/9866151 |
| Text on screenshots | Keep overlay text modest (≈20% is a commonly quoted guide). Localize screenshots that contain text. The first screenshots should show real UI. | [Industry/Unverified] |

Google: "A store listing with only phone screenshots can give the impression that your app will be stretched or boxed with black bars, which can lower your conversion rate." [Official]

## 4. Custom store listings, experiments, deep links
- **Custom store listings (CSL): up to 50.** Each can change the name, icon, descriptions and graphics. Targeting options: country, pre-registration, Google Ads campaign, **search keyword** (since 2024), user state (e.g. churned users), and a unique URL [Official/Industry] (answer/9867158). Gemini can draft a keyword CSL. Since I/O 2026, clicking a keyword recommendation creates a CSL in one click [Official].
- **Store listing groups:** set a base listing and override per audience [Official, details unverified].
- **Store listing experiments** (answer/12053285) [Official]:
  - Run 1 default-graphics experiment OR up to 5 localized experiments at the same time.
  - Up to 3 variants plus the current listing.
  - Testable: icon, feature graphic, screenshots and video; localized experiments can also test the short and full description. **The title can't be tested.** Use a CSL for that.
  - Target metric: first-time installers, or retained first-time installers (recommended for established apps).
  - Confidence is configurable; at 90%, "one in ten experiments may report a false positive".
  - Minimum detectable effect is configurable. Experiments auto-end after 6 months.
- **Deep links:** validate them in Play Console, which has an emulator (2025) [Official]. Verified App Links require `/.well-known/assetlinks.json`.

## 5. Promotional content (LiveOps), You tab, Play Points [Official]
- Types: events, offers, major updates, pre-registration announcements, crossovers.
  - Events run up to 4 weeks.
  - Major updates run a fixed 28 days.
  - Pre-registration announcements run 1 week.
- Tagline ≤80 chars. Images must **not** contain text or logos.
- Submit ≥4 days before start for review, and **≥14 days before start to request featuring**. Content must be new and noteworthy; evergreen sales are ineligible.
- Apps that requested featuring saw **>2× explore acquisitions** while featured. Titles using LiveOps saw +3.6% revenue and +5.1% 28-day DAU [Official, Google study].
- The **You tab** (2025) shows promotional content, YouTube listings and Play Points coupons to returning users. Play Points promotions are open to eligible titles.

## 6. Ratings & reviews [Official]
- Ranking: "Apps are ranked based on a combination of ratings, reviews, downloads, and other factors" (answer/4448378).
- The displayed rating is **weighted toward recent ratings**, and is shown **per country and per device type** (2021–2022). Fixing the problems behind bad reviews lifts the visible rating quickly.
- **In-App Review API rules** (developer.android.com/guide/playcore/in-app-review):
  - Trigger it after the user has experienced enough of the app; don't prompt excessively.
  - **Ask no questions before or during the card**, neither opinion ("Do you like the app?") nor predictive ("Would you rate us 5 stars?").
  - **Don't trigger it from a button.** For a "Rate us" button, deep-link to the listing instead.
  - Don't overlay, resize or programmatically dismiss the card.
  - An undisclosed time-bound quota applies; repeated calls within about a month may show nothing.
- **Ratings policy** (answer/9898684): no incentivized, fake or forced ratings, e.g. "a notification offering a discount in return for a high rating".
- Replying to a negative review raises that rating by **+0.7★ on average** (Google). Limit: one reply per review, ~350 chars [Unverified].
- AI review summaries and **Ask Play** comparisons draw on "your store listing and user reviews" [Official, 2026]. Review text now shapes how AI surfaces describe the app.

## 7. Technical quality → visibility [Official]
- **Android vitals bad-behavior thresholds:**
  - User-perceived crash rate: **1.09%** overall, **8%** on any single phone model.
  - User-perceived ANR rate: **0.47%** overall, **8%** on any single phone model.
  - Measured over a 28-day rolling window.
  - "Play may reduce the visibility of your title. Play may also show users a warning on your store listing." (developer.android.com/topic/performance/vitals)
- **Coming in Feb 2027:** memory, bitmap and DEX-optimization thresholds. Apps with >10 MB of DEX need ≥25% optimization coverage (R8). Exceeding these "may see store visibility impact".
- **Coming in April 2027:** Zero-Tap Sign-In (Restore Credentials API) required for apps with sign-in. Tier-3 "adaptive ready" required, or the app can't publish and "may have reduced visibility". Tier 1–2 earn badges and merchandising.
- **Target API:** new apps and updates must target **API 36** from Aug 31, 2026. Existing apps below 35 are hidden from new users on newer OS versions. **API 37** is required from Aug 2027.
- **Size:** "a 6 MB increase in served APK size results in a 1% decrease in install rate" (Google research, 2017; directional). Use App Bundles, R8, resource shrinking and Play Asset Delivery.

## 8. Analytics [Official]
- **From July 2026, Store performance reports click-through rate (CTR)**: visitors who tapped Install, Open or Pre-register. It **replaces the old conversion rate**, so don't compare pre-July-2026 conversion rates with CTR.
- CTR comes with peer benchmarks (median and 25th/75th percentiles; choose a peer group).
- Breakdowns: country, language, store listing (default or custom), install state, **search terms**, and UTM campaign.
- I/O 2026 additions: reach metric, traffic-source breakdowns down to retention and monetization, and Gemini chart explanations.
- Search-term data may be limited to the top 50 terms globally (2026) [Unverified].

## 9. Discovery surfaces 2025–2026 [Official]
- **Ask Play**: conversational search with side-by-side app comparisons built from your listing and reviews.
- **Play in Gemini**: matches requests to "your store listing and key features"; 6M installs in 2 months.
- **Play Shorts**: vertical video feed (US).
- **Engage SDK**: Collections, the You tab, and your own listing for existing users.
- **Game finder.** **Apps Home** curated spaces.
- **Form-factor storefronts**: cars, XR, Googlebook.

Google's own checklist (Oct 2026):
1. Keep store listings and promotional events fresh (descriptions, tags, events).
2. Upload high-resolution media for every screen size.
3. Validate deep links.
4. Integrate the Engage SDK.

## 10. Featuring [Official]
- An app must be "good quality to be eligible for increased discovery" and "great quality to be eligible for featuring". The four pillars are core value, UX, technical quality, and privacy & security.
- Request featuring through the **promotional content** workflow, submitted ≥14 days ahead. Google doesn't take general self-nominations.
- Quality programs: Games Level Up, Apps Experience (2026), the Large Screen badge, Indie Games Fund, and Apps Accelerator.

## 11. Localization [Official]
- Listings can be localized into Play's supported languages (~77 [Industry]).
- Machine translation is free for 29 languages; Gemini can translate app strings at no cost; Gemini listing localization works from a CSV or Sheet (I/O 2026).
- Localize graphics per language (icon, feature graphic, screenshots, video), and A/B test with localized experiments.

## 12. Timing
- Listing edits go live after review in hours to about a day, with no new build needed. Tags take ≤24 hours.
- Rankings typically move within 3–7 days and settle in **14–21 days** [Industry]. Wait 2–4 weeks before judging a change.

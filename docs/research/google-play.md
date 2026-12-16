# Google Play Store Optimization: Research Notes (as of 2026-12-16)

Scope: Google Play ASO (Android), for an open-source ASO skill. Every fact has an inline source.

## How to read this file (verification levels)

Some primary hosts could not be fetched from this research session: `support.google.com`, `play.google.com`, `google.play`, `blog.google` and `android-developers.googleblog.com`. The network allowlist blocked them. `developer.android.com` could be fetched, and it now mirrors the Android Developers Blog under `/blog/posts/`. Facts are tagged as follows:

- **[V]** Verified. I fetched and read the primary Google page myself (developer.android.com, including the mirrored Android Developers Blog).
- **[S]** Official Google page, but seen only through search-engine snippets or summaries. The wording is very likely correct but was not read in full. **Check the live page before hard-coding any [S] value into a validator.**
- **[I]** Industry, third-party or press. These are observations, not Google statements.

Google renamed its business site `play.google.com/console/about/*` to `google.play/business/*` in 2025–2026. Both URL forms appear in Google's own links.

---

## 0. TL;DR for the skill (most load-bearing facts)

| Item | Value | Level |
|---|---|---|
| App title | ≤30 chars | [S] https://support.google.com/googleplay/android-developer/answer/9898842 |
| Short description | ≤80 chars | [S] https://support.google.com/googleplay/android-developer/answer/9859152 |
| Full description | ≤4,000 chars | [S] same |
| Icon | 512×512, 32-bit PNG, sRGB, ≤1024 KB, full square (Play masks to 30% radius), no drop shadow | [V] https://developer.android.com/distribute/google-play/resources/icon-design-specifications |
| Feature graphic | 1024×500, JPEG or 24-bit PNG (no alpha), required to publish | [S] https://support.google.com/googleplay/android-developer/answer/9866151 |
| Phone screenshots | 2–8; 320–3,840 px per side; long side ≤2.3× short side; **4+ at ≥1080 px for promotion eligibility (apps); 3+ in 16:9/9:16 for games** | [V] https://developer.android.com/google/play/requirements/screenshots-android-cli |
| Foldable screenshots | 3–8 (1:1, 4:3, 10:16 each ≥1); **required from April 2027** for new apps/updates (apps: 3 foldable + 2 phone; games: 3 foldable + 1 phone) | [V] https://developer.android.com/blog/posts/google-play-adaptive-quality-standards |
| Custom store listings | up to 50 | [S]/[I] https://support.google.com/googleplay/android-developer/answer/9867158 |
| Store listing experiments | 1 default graphics experiment OR up to 5 localized experiments at once; up to 3 variants + current | [S] https://support.google.com/googleplay/android-developer/answer/12053285 |
| Android vitals bad-behavior thresholds | Crash 1.09% overall / 8% per phone model; ANR 0.47% / 8%; exceeding them means "Play may reduce the visibility… may also show users a warning on your store listing" | [V] https://developer.android.com/topic/performance/vitals |
| New vitals thresholds (memory, bitmap, DEX) | enforced from **Feb 2027** | [V] https://developer.android.com/blog/posts/elevating-app-quality-reducing-memory-usage-and-improving-device-migration |
| Target API | From Aug 31, 2026: new apps and updates must target API 36. Existing apps below API 35 become unavailable to new users on newer OS versions | [V] https://developer.android.com/google/play/requirements/target-sdk |
| Search ranking (Google's words) | "relevance, engagement, and quality"; "ratings, reviews, downloads, and other factors"; uses "app title, description, category, images, app content, and functionality" | [S] https://support.google.com/googleplay/answer/11906913 , https://support.google.com/googleplay/android-developer/answer/4448378 |
| Store listing metric change | From July 2026 the store performance reports use **Click-through rate** (visitors who tapped Install/Open/Pre-register). It replaces "Conversion rate" | [S] https://support.google.com/googleplay/android-developer/answer/9859173 |
| AI surfaces that read your listing | Ask Play (comparisons summarize "your store listing and user reviews"), Play in Gemini ("matches their request to your store listing and key features"), AI review summaries | [V] https://developer.android.com/blog/posts/google-play-discovery-engagement-growth |

---

## 1. Store listing fields and limits

### Official (Google says)

- **App name/title: 30 characters max.** The Metadata policy page states "Your app title must be 30 characters or less." [S] https://support.google.com/googleplay/android-developer/answer/9898842. The limit was cut from 50 to 30 under the April 2021 guidance ("Updated guidance to improve your app quality and discovery on Google Play") [S] https://android-developers.googleblog.com/2021/04/updated-guidance-to-improve-your-app.html. Google also warns that long titles "may be shortened on some devices" [S] (same blog/help).
- **Short description: 80 characters.** **Full description: 4,000 characters.** [S] https://support.google.com/googleplay/android-developer/answer/9859152 and the "Best practices for your store listing" page https://support.google.com/googleplay/android-developer/answer/13393723. Google's best-practice text says not to repeat the short description in the full description [S] (13393723).
- **Contact details** (Grow users > Store presence > Store settings > "Store listing contact details"): **email is required**, website is "highly recommended", phone is optional. These details are shown publicly on the listing [S] https://support.google.com/googleplay/android-developer/answer/113477
- **Privacy policy:** a URL is required for every app. It goes in **App content**, not Store settings, and must be on an active, non-geofenced URL that covers user privacy [S] https://support.google.com/googleplay/android-developer/answer/9859455
- **Category and tags:** set under Store settings. Tags are chosen from a predefined list; they are not free text [S]/[I]. The **5-tag maximum** is confirmed by many third-party sources but I did not read it on a Google page [I] https://www.apptweak.com/en/aso-blog/complete-list-of-available-google-play-store-tags. Google lists **tags** among the things to "regularly update… in Play Console" so that AI discovery surfaces (Ask Play, Game finder, Gemini, Collections) represent the app accurately [V] https://developer.android.com/blog/posts/google-play-discovery-engagement-growth
- **Wear OS watch faces** must be self-tagged with accurate categories (WO-G9) [V] https://developer.android.com/docs/quality-guidelines/wear-app-quality
- **No hidden keyword field.** Google says its search "takes multiple factors into account, such as app titles, developer names and app descriptions" [S] https://support.google.com/googleplay/android-developer/answer/9042516. The consumer help explainer adds that "we use details provided by the app developer, such as the app title, description, category, images, app content, and functionality" [S] https://support.google.com/googleplay/answer/11906913
- **Which text fields are indexed?** Google names title, developer name and description, plus category and images. It does **not** publish separate weights for the short and full description [S] (sources above).

### Observed / industry

- Common consensus: title > short description > full description in keyword weight. Use the primary term once in the title, once in the short description and a few times naturally in the full description. Keyword stuffing is a policy risk [I] https://appdrift.co/blog/google-play-seo , https://admiral.media/google-play-aso/
- Third-party tag data: apps average about 4 tags (1.74 chosen by the developer plus 2.33 auto-assigned). Tag changes take up to 24 hours to show [I] https://www.apptweak.com/en/aso-blog/google-play-store-tags-what-how-to-use-them
- Some ASO blogs disagree on whether external backlinks affect Play ranking. Google says nothing official [I].

---

## 2. Metadata policy (Store Listing and Promotion → Metadata)

### Official (Google says): Metadata page https://support.google.com/googleplay/android-developer/answer/9898842 [S]

- Core rule (quoted in snippets): "Don't use text or image in the app title, icon, or developer name that indicate **store performance or ranking, price or promotional information, or that suggests relations to existing Google Play programs**."
- Title: "must be 30 characters or less."
- Numbered violation examples on the Metadata page:
  1. "ALL CAPS although not part of brand name"
  2. "Special character sequences that are irrelevant to the app"
  3. "Use of emojis, emoticons (including kaomojis), and special characters"
  4. "Misleading symbol" (for example a fake notification dot)
  5. "Misleading text"
- Other listed violations: "Unattributed or Anonymous User testimonials" in the description; "Data comparison of apps or brands"; "Word blocks and vertical/horizontal word lists"; and "excessive length, detail, improper formatting, or repetition can result in a violation." These are from the Developer Program Policy page [S] https://support.google.com/googleplay/android-developer/answer/18977446 (current DPP) and the older https://support.google.com/googleplay/android-developer/answer/10111791. The classic example of a forbidden keyword block is "Car racing, car driving, race cars, car races…" [I quoting Google].
- Store-performance examples cited from Google's 2021 announcement: "App of the year," "#1," "Best of Play 20XX," "Popular," award icons [S]/[I].
- The icon spec page repeats the icon rules with visual "Don't" examples [V] https://developer.android.com/distribute/google-play/resources/icon-design-specifications:
  - "Don't use text or graphic elements to indicate ranking"
  - "Don't use text or graphic elements to promote deals or incentivize installs"
  - "Don't use text or graphic elements to indicate participation in a Play program"
  - "Don't use text or graphic elements that can mislead users"
- **Developer name:** a name that implies affiliation with another brand or a government body is an **Impersonation** issue, separate from Metadata [I] https://appsubmit.io/rejections/google-impersonation

### Observed / industry

- Word lists enforcement watchers treat as risky in title, icon or developer name: "top", "best", "#1", "first" (ranking); "free", "sale", "discount", "no ads", "ad free" (price/promo); "download now", "install now", "update now" (CTA). Google's own page uses category language and examples, so these exact word lists are industry inference [I] https://appshotmaker.com/en/articles/google-play-metadata-policy-title-icon-rules , https://www.apptweak.com/en/aso-blog/how-to-prepare-for-new-google-metadata-policy-changes
- Enforcement is uneven: many live apps still use "free" or "best", while some small apps were suspended for it [I]. The skill should flag these as **high-risk** rather than as automatic hard failures. The exceptions are emojis or special characters in the title and ALL CAPS that is not part of the brand; flag those as **policy violations**.
- Enforcement of the 2021 policy reportedly began around Sept 29, 2021 [I].

---

## 3. Graphic assets

### 3.1 Icon. Official [V] https://developer.android.com/distribute/google-play/resources/icon-design-specifications

- "Final size: 512px x 512px · Format: 32-bit PNG · Color space: sRGB · Max file size: 1024KB · Shape: Full square — Google Play dynamically handles masking. Radius will be equivalent to 30% of icon size. · Shadow: None — Google Play dynamically handles shadows."
- Do not round the corners or add a drop shadow. Lighting and shadows *inside* the artwork are OK.
- Use a background color with **no transparency**: "Transparent assets will display the background color of Google Play UI."
- Use keylines for logos; illustrations can go full-bleed. Icons that predate the 2019 specification are shrunk to 75% (384 px) in "legacy mode".
- The Play listing icon is separate from the APK adaptive launcher icon.
- Wear OS watch-face icons (WO-G4, enforced from July 15, 2026) must be "a centered, circular watch face scaled to touch the outer edges of the icon asset". No text, graphics or device frames. Google adds that "apps are more discoverable on the Play Store if they only have a single watch face" [V] https://developer.android.com/docs/quality-guidelines/wear-app-quality

### 3.2 Feature graphic

- Official [S] https://support.google.com/googleplay/android-developer/answer/9866151: **1024 × 500 px, JPEG or 24-bit PNG (no alpha); required to publish.** Google's guidance says to keep key elements (logo, app name, slogan, main UI) out of the edge "cutoff zones".
- Industry [I]: it doubles as the cover of the preview video. No device frames, no store badges, no "Download now" or "Best" or "#1". Use bold colors rather than pure white or dark gray. Don't just repeat the icon. https://appscreens.com/blog/google-play-feature-graphic-examples

### 3.3 Screenshots

Official, verified [V] https://developer.android.com/google/play/requirements/screenshots-android-cli (table mapping Play Console sections):

| Play Console section | Count | Ratios / bounds |
|---|---|---|
| Phone | **2 to 8** ("4+ at 1080p+ for promotion; 3+ in 16:9 or 9:16 for games") | Up to **2.3:1** (9:16, 16:9, 20:9), **320–3,840 px** |
| Foldable | **3 to 8**: at least 1 each of **1:1** (unfolded), **4:3** (unfolded), **10:16** (folded portrait); 16:10 optional | 1:1 320–3,840; 4:3 427–3,840 w; 10:16 320–2,400 w; 16:10 512–3,840 w |
| Tablet 7" and 10" | up to 8 each | up to 2.3:1, **1,080–3,840 px** |
| Chromebook / desktop | **4 to 8** | exact 16:9 (1,920–7,680 w) or 9:16 (1,080–4,320 w) |
| File limit | **8 MB** per file | — |

- Format: JPEG or 24-bit PNG, **no alpha** [S] https://support.google.com/googleplay/android-developer/answer/9866151
- Google's note: "Screenshots captured with the Android CLI are raw images… a foundation for your design team to produce polished store listing graphics" [V].
- **Promotion eligibility:** "For apps, you must provide at least four screenshots with minimum 1080px resolution" to be eligible for the recommendation surfaces that show screenshots [S] (9866151). This is confirmed by the [V] table ("4+ at 1080p+ for promotion"). Also: "Assets that don't meet our guidelines may be ineligible for promotion and recommendation on major Google Play surfaces" [S].
- **Text on screenshots ("20%"):** several third-party sources say Google's preview-asset guidelines cap overlay text at about 20% of the image, ask that the **first three screenshots** show the actual in-app UI, and suggest alt text of ≤140 characters per screenshot. They also say these items sit under "Highly recommended", so breaking them affects promotion eligibility rather than causing rejection [I] https://www.launchshots.com/blog/google-play-screenshot-requirements , https://appdesigns.click/blog/google-play-screenshot-text-rules. **Not verified on Google's page. Treat 20% as a recommendation, not a hard rule.**
- Banned content in preview assets, per Google's 2021 guidance as reported: performance/ranking claims, price or promo info, CTAs such as "Download now", and time-sensitive content [S]/[I].
- **New 2026 foldable/large-screen requirements** [V]:
  - Apps (from **April 2027**): "you will be required to provide **3 foldable screenshots** in addition to the standard **2 phone screenshots**… a standard submission requirement when publishing new apps or updating your store listing." A **16:9 landscape phone** screenshot is now also optional. https://developer.android.com/blog/posts/google-play-adaptive-quality-standards
  - Games (from **April 2027**): "at least 3 foldable screenshots, in addition to the standard 1 phone screenshot, in your game's primary orientation". Phone shots must be 16:9 or 9:16 https://developer.android.com/blog/posts/elevating-game-quality-foldables-large-screens-google-play
  - Foldable screenshots could be uploaded from **November 2026** and "will appear in Play Store listings over the next few weeks."
  - Google: "A store listing with only phone screenshots can give the impression that your app will be stretched or boxed with black bars, which can lower your conversion rate." [V] (screenshots-android-cli)
- **Wear OS** (WO-G5/G6) [V]: at least 1 screenshot of the current Wear app; **1:1**; UI only; no transparent backgrounds or masking; no device frames; no added text or graphics. Watch faces should show several permutations if customizable. Listing text must list the main features, mention tiles or complications if present, and be localized in the app's languages (WO-G2). The requirement to mention "Wear OS" was removed on March 12, 2026. https://developer.android.com/docs/quality-guidelines/wear-app-quality
- **Android TV** (TV-G3/G4) [V]: "at least one unaltered, high resolution screenshot that accurately depicts the current version of the TV app experience". The app must work as described in the listing. The launcher banner is 320×180 and must contain the app name. https://developer.android.com/docs/quality-guidelines/tv-app-quality
- **Android XR / Googlebook:** Google advises "Call attention to XR features in your app description" and upload tablet and foldable screenshots [V] https://developer.android.com/docs/quality-guidelines/adaptive-app-quality

### 3.4 Preview video

- Official [S] https://support.google.com/googleplay/android-developer/answer/9866151: a YouTube URL to a single video (not a playlist or channel), no timecode parameters, set to public or unlisted, **not age-restricted**, **monetization off**. "If your video uses copyrighted content, turning off monetization for your video may not be enough to prevent ads". In that case upload a different video. Google recommends that most of the video (≈80%) show the real in-app or in-game experience.
- Industry [I]: only about the first 30 seconds autoplay (muted). The video must be embeddable. Landscape is the typical format.
- **Play Shorts (2026):** "Our full-screen, portrait, short-form video feed gives users a glimpse of your app's look, feel, and functionality… rolling out to users in the US and select developers" [V] https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play. Google's Oct 2026 checklist says: "Upload high-resolution media assets: Use clean images and video previews that look great across different screen sizes and devices" [V] https://developer.android.com/blog/posts/google-play-discovery-engagement-growth. *How developers supply Shorts content was not documented in the sources I could reach. Verify in Play Console.*

### 3.5 Asset library (2025)

- Play Console has an **asset library**: upload from Google Drive, organize with tags, crop existing visuals [V] https://developer.android.com/blog/posts/notes-from-google-play-a-look-back-at-the-tools-that-powered-your-growth-in-2025 (help: https://support.google.com/googleplay/android-developer/answer/16386748).

---

## 4. Custom store listings, store listing groups, experiments, deep links

### Official (Google says)

- **Custom store listings (CSLs):** up to **50** per app. Each can change the app name, icon, descriptions and graphics. Targeting options are **country**, **pre-registration**, **Google Ads campaigns** (pick the listing as the landing page), **search keywords** (since I/O 2024), **user/install state** (for example churned users) and **unique URL** [S]/[I] https://support.google.com/googleplay/android-developer/answer/9867158 , https://google.play/business/customstorelistings/
  - A country can be targeted by only one country-CSL at a time [I].
  - Pre-registration CSLs show only in countries where the app is in pre-registration [I citing help].
  - Some sources say Play Partner or premium-growth titles get a higher limit (100). **Unverified** [I].
- **Keyword CSLs + Gemini:** July 2024, "go to Store listings for recommended keywords and help with drafting custom store listings using Gemini". Gemini "generate[s] a new set of descriptions using your published default store listing text and your chosen search terms" [S] https://google.play/business/whats-new/ , 9867158. Reportedly English-only at launch [I].
- **I/O 2026, one-click keyword CSL:** "When you click a keyword recommendation on your Grow overview page, Gemini creates a new custom store listing automatically tailored to that keyword—ready to deploy with just one click." [V] https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play. Restated in the Dec 2026 recap [V] https://developer.android.com/blog/posts/notes-from-google-play-2026
- **Store listing groups:** the CSL help page has a "Create a store listing group" section. You define a base listing and override only the elements that differ per audience; assets set at group level propagate to every listing in the group [S]/[I] https://support.google.com/googleplay/android-developer/answer/9867158 , https://www.mobileaction.co/blog/custom-store-listings-on-google-play/. *Exact launch date and per-group limits not verified.*
- **Store listing experiments (A/B tests)** [S] https://support.google.com/googleplay/android-developer/answer/12053285:
  - "For each app, you can run **one default graphics experiment or up to five localized experiments** at the same time."
  - "You can add **up to three variants** per experiment, in addition to your current version." An older help page said 2.
  - Default graphics experiments: icon, feature graphic, screenshots (and video) in the default language. Users who see localized graphics are excluded.
  - Localized experiments: icon, feature graphic, screenshots and/or **short and full descriptions** in up to 5 languages.
  - Experiments can run on the **main and custom store listings**. They auto-end after **6 months**.
  - Setup includes target metric (**first-time installers** or **retained first-time installers**, which means kept the app at least 1 day; Google recommends the retained metric), **confidence level**, **minimum detectable effect**, and audience %. The console estimates the sample needed [S]/[I] https://www.mobileaction.co/blog/google-play-store-listing-experiments/
  - *The app title cannot be A/B tested with native experiments* [I]. Use a CSL instead.
- **Deep links:** "validate your deep links directly within Play Console… a built-in emulator to test a deep link" (Oct 2025) [V] https://developer.android.com/blog/posts/new-tools-and-programs-to-accelerate-your-success-on-google-play. Google's discovery checklist (Oct 2026) says "Validate deep links in Play Console" [V].

### Observed / industry

- In 2026, CSL performance is reported per listing only above a minimum-visitor threshold [I].
- Google Ads CSLs reportedly apply to AdMob/network traffic, not Play search ads [I, single source, unverified].

---

## 5. Promotional content (LiveOps), You tab, Play Points

### Official (Google says)

- Types (help article 12932541): events, offers, major updates, pre-registration announcements, crossovers, etc. [S] https://support.google.com/googleplay/android-developer/answer/12932541
  - "Event start and end dates can have a **maximum duration of four weeks**. **Major updates have a set duration of 28 days** and **pre-registration announcements have a set duration of one week**." [S]
  - Tagline ≤**80 chars**. "Images must not contain text, such as your brand logo, slogans, or event name." A square image is required. An optional animated asset is Lottie JSON, ≤200 KB, 60 fps, ≤6 s, 16:9 [S].
  - Timing: submit up to **60 days** before start. Snippets say "at least 60 days", which is probably the submission window, not a minimum lead time. Submit **≥4 days** before start for review. Review usually takes <24 h. Events **requesting featuring** must be submitted **≥14 days** before start [S] https://support.google.com/googleplay/android-developer/answer/12932123
  - Content must be "new and noteworthy" user-facing updates, events or offers. Evergreen content and routine events are ineligible [S]/[I].
- **Featuring requests** are made inside the promotional content workflow. "Submitting a request and satisfying all quality guidelines does not guarantee placement." Google doesn't accept general self-nominations [S] https://google.play/business/guides/featuring/
- **You tab** (launched Sept 2025): a "personalized destination on the Play Store" for re-engagement. "Promotional content, YouTube video listings, and Play Points coupons are now open to all game developers for creating a rich presence on the You tab." [V] https://developer.android.com/blog/posts/new-tools-and-programs-to-accelerate-your-success-on-google-play. By Oct 2026 it had over 250M MAU [V] (blog index).
- Oct 2026 checklist: "**Keep store listings and promotional events fresh:** Regularly update your descriptions, tags, and events in Play Console to highlight new features, seasons, and timely offers." [V] https://developer.android.com/blog/posts/google-play-discovery-engagement-growth
- **Play Points:** "Play Points recently opened to all eligible titles". A new Play Points page in Play Console reports revenue, buyers and acquisitions from Play Points promotions, including Google-funded ones (Oct 2025) [V] https://developer.android.com/blog/posts/new-tools-and-programs-to-accelerate-your-success-on-google-play. Quests now extend beyond Play Points to in-game rewards (Oct 2026) [V].

### Observed / industry

- Industry advice: submit one event with a featuring request every quarter, and avoid evergreen "sale" events [I] https://asomobile.net/en/blog/google-play-promotional-content-2026/

---

## 6. Ratings & reviews

### Official (Google says)

- **In-App Review API** [V] https://developer.android.com/guide/playcore/in-app-review:
  - "Trigger the in-app review flow after a user has experienced enough of your app or game to provide useful feedback."
  - "Don't prompt the user excessively for a review."
  - "Your app shouldn't ask the user any questions before or while presenting the rating button or card, including questions about their opinion (such as 'Do you like the app?') or predictive questions (such as 'Would you rate this app 5 stars')." **This bans pre-prompt sentiment gating.**
  - Design: show the card as-is, with no overlays, and don't remove it programmatically.
  - Quota: "time-bound quota… calling launchReviewFlow more than once during a short period of time (for example, less than a month) might not always display a dialog." The exact value is undisclosed and can change.
  - "**you should not have a call-to-action option (such as a button) to trigger the API**." Redirect to the Play Store instead.
  - Works on Android 5.0+ phones and tablets, Google TV and ChromeOS with Play Store. Requires Play Core 1.8.0+.
- TV guidance: "We recommend inviting users to leave ratings and reviews from within the app" for Tier-1 TV apps. Use **cross-device install prompts** to drive TV/Wear installs from mobile [V] https://developer.android.com/docs/quality-guidelines/tv-app-quality
- **Policy: User Ratings, Reviews, and Installs** [S] https://support.google.com/googleplay/android-developer/answer/9898684. Bans manipulating ratings, reviews or installs: incentivizing feedback, forced pop-ups, and paying for or faking reviews. Examples include "a notification offering a discount in return for a high rating" and repeatedly submitting ratings posing as users. "Incentivized" means offering "money, goods, or the equivalent" [S] https://android-developers.googleblog.com/2017/06/google-plays-policy-on-incentivized.html
- **Rating weighting:** since I/O 2019 (shown to users from Aug 2019) the displayed average "give[s] more weight" to recent ratings instead of a lifetime average [I quoting Google] https://techcrunch.com/2019/05/08/google-play-is-changing-how-app-ratings-work/
- **Country- and device-specific ratings:** "From November 2021, users on phones will start to see ratings specific to their registered country. Early in 2022 users on other form-factors such as tablets, Chromebooks, and wearables will start to see ratings specific to the device that they're on." [S] https://android-developers.googleblog.com/2021/08/making-ratings-and-reviews-better-for.html. Play Console's ratings breakdowns cover country, language, app version, Android version, device type, device model and operator [S] https://support.google.com/googleplay/android-developer/answer/138230
- **Anti-spam:** "our automated anti-spam protections blocked 160 million spam ratings and reviews" in the previous year [V] https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play
- **AI reviews and Ask Play:** Ask Play comparisons summarize "your store listing and user reviews" [V] https://developer.android.com/blog/posts/google-play-discovery-engagement-growth. Play Store v53.6 (Oct 2026): "summarised insights and direct citations from real user reviews with Ask Play". v51.0 (Apr 2026) added feedback on AI review summaries [S] https://support.google.com/product-documentation/answer/14343500
- **Ratings feed into ranking:** "Apps are ranked based on a combination of ratings, reviews, downloads, and other factors" [S] https://support.google.com/googleplay/android-developer/answer/4448378

### Observed / industry

- AI review summaries ("Users are saying… Summarised by Google AI", with filter chips) rolled out around late 2025 after testing since Aug 2024. They appear only for apps with enough reviews [I] https://m.gsmarena.com/google_play_store_now_has_ai_review_summaries-news-70121.php
- Reply limit is **350 characters**, one reply per review. Replies are available in Play Console and the Reply to Reviews API (production, text reviews only) [I] https://www.replyargus.com/blog/reply-rules-for-every-app-store. *Verify on Google's API docs.*

---

## 7. Android vitals, app size, target API, quality programs

### Official (Google says) [V] https://developer.android.com/topic/performance/vitals

- "Your app's core vitals affect your app's visibility on Google Play."
- Bad-behavior thresholds ("To maximize your title's visibility on Google Play, please keep it under these thresholds"):

| Metric | Overall | Per phone model | Per watch model |
|---|---|---|---|
| User-perceived crash rate | **1.09%** | **8%** | 4% |
| User-perceived ANR rate | **0.47%** | **8%** | 5% |
| Excessive battery usage (watch faces) | 1% | – | 1% |
| Excessive partial wake locks | 5% | – | – |

- **Memory** thresholds by RAM tier and app state, with separate tables for apps and games. Examples: apps on 8 GB devices have a 2.25 GB foreground limit; games on 8 GB devices have 3.50 GB. Bitmap memory limits are 200 MB for user-perceived services and background, and 400 MB cached. **DEX optimization:** apps with >10 MB DEX (games >50 MB) need ≥25% optimization/shrinking/obfuscation coverage. "Apps exceeding the thresholds for memory usage, bitmap memory usage, or code optimization may see store visibility impact starting from **February 2027**."
- "If your app or game exceeds a bad behavior threshold, **Play may reduce the visibility of your title. Play may also show users a warning on your store listing.**"
- Assessment uses the last **28 days** of data and is checked daily. "Store listing warnings may be removed faster if Play's system detects improvement." Emerging issues are flagged after 7 days, leaving "21 days to address them". Only certified devices and Play installs count. Rates are per daily active user.
- Aug 2026 announcement [V] https://developer.android.com/blog/posts/elevating-app-quality-reducing-memory-usage-and-improving-device-migration: new memory, bitmap and DEX thresholds apply from **Feb 2027**: "may see reduced app visibility and publishing capabilities". **Zero-Tap Sign-In** (Restore Credentials API) is required from **April 2027** "to maintain full publishing capabilities and optimal visibility". Games are currently exempt.
- **Target API** [V] https://developer.android.com/google/play/requirements/target-sdk. From **Aug 31, 2026**, new apps and updates must target **API 36** (Wear/Automotive 35; TV/XR 34). Existing apps must target **API 35+** "to remain available to new users on devices running Android OS higher than your app's target API level". An extension to Nov 1, 2026 was available. Next step: new and updated apps must target **API 37 from Aug 2027** [V] https://developer.android.com/blog/posts/google-play-adaptive-quality-standards
- **Adaptive / large-screen quality** [V]. From **April 2027**, apps must meet Tier 3 "Adaptive ready". "Apps that do not meet this quality bar will no longer be able to publish or update on Google Play, and **may have reduced visibility on the store**." Tier 2 and Tier 1 "unlock premier store badging, editorial spotlighting, and enhanced merchandising". There is a **Google Play Large Screen Badge** application form https://developer.android.com/docs/quality-guidelines/adaptive-app-quality. Games must meet Tier 3 from **Aug 2027**. Tier 1–2 games get "foldable Play Store badging and enhanced merchandising" https://developer.android.com/blog/posts/elevating-game-quality-foldables-large-screens-google-play
- **App size** [V] https://developer.android.com/games/optimize/game-size. "Google research shows that a **6 MB increase in served APK size results in a 1% decrease in install rate**." App bundles "reduce app size by 20%" on average. The app bundle download limit is 200 MB; use Play Asset Delivery beyond that. Original research: https://medium.com/googleplaydev/shrinking-apks-growing-installs-5d3fcba23ce2 (2017). Emerging markets were more sensitive: −10 MB ≈ +2.5% conversion [I quoting].
- **Quality programs with lower fees + visibility (2026)** [V] https://developer.android.com/blog/posts/expanded-billing-choice-and-lower-fees-on-google-play: **Games Level Up** and **Apps Experience** rate cards became available Sept 30, 2026. Level Up benefits include "featuring opportunities, Play Points boosters and quests, and enhanced visibility on editorial surfaces like the Games Home and Play Points Home" and re-engagement on the You tab [V] https://developer.android.com/blog/posts/notes-from-google-play-a-look-back-at-the-tools-that-powered-your-growth-in-2025. The programs are available in AU, JP, EEA, UK and US, with Korea by end of 2026 [V].

### Observed / industry

- An independent test found only a 0.38% relative conversion change after removing 42 MB. Treat the 6 MB rule as directional [I] https://medium.com/@martinmazanec/shrinked-app-size-by-42mb-was-it-worth-it-ac34f76b14c7

---

## 8. Play Console acquisition & store analysis reporting

### Official (Google says)

- Store performance moved from conversion rate to **click-through rate** in July 2026: "From July 2026, Google Play updated store listing performance reports to focus on user intent (clicks) rather than successful outcomes (acquisitions)." CTR is the share of store listing visitors who tapped Install, Open or Pre-register. It "replaces the legacy 'Conversion Rate' metric" [S] https://support.google.com/googleplay/android-developer/answer/9859173. Do **not** compare pre-July-2026 conversion rate with CTR [I] https://admiral.media/google-play-aso/
- The CTR chart shows daily performance "against peer median and 25th/75th percentiles". You choose a peer group, and benchmarks are filtered by monetization model. Comparisons appear only if enough peers exist. Statistics has a "Compare to peers" tab [S] https://support.google.com/googleplay/android-developer/answer/9859173 , https://support.google.com/googleplay/android-developer/answer/6263332
- Breakdowns cover country, language, store listing (default and custom), install state, **search terms** and UTM campaign. The path is Grow users > Store performance > Conversion analysis [S] https://play.google.com/console/about/acquisitionreporting/. Low-volume search terms are grouped as "Other" [I].
- **I/O 2026** [V] https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play:
  - New **reach metric** ("your app's total visibility on Play").
  - "indirect value" of store listing performance "not previously reported".
  - New **traffic source breakdowns** for downstream engagement, retention and monetization.
  - Cart conversion rate.
  - Gemini chart descriptions on the Reach & Devices and Store Performance pages.
  - Interactive Q&A ("ask why a metric shifted").
- The **Grow users overview page** (Oct 2025) consolidates acquisition metrics and advice [V] https://developer.android.com/blog/posts/new-tools-and-programs-to-accelerate-your-success-on-google-play. It is also where keyword recommendations appear (I/O 2026) [V].

### Observed / industry

- In 2026, search-term data was reportedly limited to the **top 50 keywords globally** rather than per country [I] https://help.apptweak.com/en/articles/16655365-google-play-console-metric-changes-and-what-they-mean-for-your-reporting-2026. *Unverified.*
- Visitor counting reportedly also changed, so a new baseline is needed [I].

---

## 9. Search ranking, discovery and featuring: what Google says

### Official (Google says)

- "Apps are ranked based on a combination of **ratings, reviews, downloads, and other factors**. While the details of these weights and values are a proprietary part of the Google search algorithm…" [S] https://support.google.com/googleplay/android-developer/answer/4448378
- "Ensuring that your app and store listing is thorough and optimized is an important factor in getting discovered." "App icons, images, and screenshots help make your app stand out in search results, categories, and featured app lists." [S] same page.
- The consumer explainer says results "prioritize **relevance, engagement, and quality**, and the influence of these three factors varies based on the type of search". It uses "app title, description, category, images, app content, and functionality" [S] https://support.google.com/googleplay/answer/11906913. Industry readings of the page say Play first infers intent: a specific app (navigational) versus a category of apps, plus synonyms [I].
- The DSA-style "App Discovery and Ranking" page lists the main parameters as user relevance, quality of the app experience, editorial value, ads, and the user experience on Google Play. Ads appear in some sections [S]/[I] https://support.google.com/googleplay/android-developer/answer/9958766
- "Android vitals… affect your app's discoverability and promotability on Google Play" (only certified devices count) [S] https://support.google.com/googleplay/android-developer/answer/9042516
- **Featuring:** an app must be "**good** quality to be eligible for increased discovery" and "**great** quality to be eligible for featuring". Quality has 4 pillars: core value, user experience, technical quality, and privacy & security. Google recommends "regular updates with fresh and compelling benefits" [S] https://google.play/business/guides/featuring/
- **2025–2026 discovery surfaces** (all [V]):
  - **Ask Play:** a conversational AI search overlay announced at I/O 2026 that "understand[s] the full context of a user's question and adapting to follow-ups". It builds on "AI-powered Q&A, which already answers 95% of user queries". **Ask Play highlights** add summaries on the search results page. Since Oct 2026 it does **side-by-side app comparisons** that summarize "your store listing and user reviews". https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play , https://developer.android.com/blog/posts/google-play-discovery-engagement-growth
  - **Play in Gemini:** app discovery inside the Gemini app on Android and web, including Gemini Live voice. "Gemini matches their request to **your store listing and key features**". It drove "over 6 million app installs in just two months since launch" (Oct 2026). Gemini has over 1B MAU [V].
  - **Game finder / Gamer DNA:** explains why a title is recommended using gameplay habits and community reviews. US English rollout from Oct 2026 [V].
  - **Play Shorts:** vertical video feed (US plus select developers) [V].
  - **Engage SDK:** content shows on Collections (home-screen widget), Entertainment Space (tablets), Apps Home, the You tab and, from June 2026, **directly on store listings for existing users**. It covers 80+ markets and 9 categories (Watch, Listen, Read, Shopping, Food, Social, Travel, Health & Fitness, Other). It reaches 30M+ MAU, up 45% YoY. The integration is <50 KB and takes about a week [V] https://developer.android.com/guide/playcore/engage , I/O 2026 post.
  - **Apps Home:** curated spaces, Spotlight (seasonal feeds) and topic browse pages (US, JP, KR) (2025) [V] https://developer.android.com/blog/posts/notes-from-google-play-a-look-back-at-the-tools-that-powered-your-growth-in-2025
  - **Form-factor storefronts:** "we tailored our storefronts and recommendations by form factor", covering cars, XR and Googlebook laptops [V] https://developer.android.com/blog/posts/notes-from-google-play-2026
- **Google's official discovery checklist (Oct 2026), quoted** [V] https://developer.android.com/blog/posts/google-play-discovery-engagement-growth:
  1. "Keep store listings and promotional events fresh: Regularly update your descriptions, tags, and events in Play Console to highlight new features, seasons, and timely offers."
  2. "Upload high-resolution media assets: Use clean images and video previews that look great across different screen sizes and devices."
  3. "Validate deep links in Play Console."
  4. "Integrate Engage SDK."
- **Programs and accelerators:** Google Play Apps Accelerator (global plus Japan and India cohorts), Indie Games Fund (LatAm and Africa, $1M for 10 studios in 2026), ChangGoo (Korea), Best of Play awards [V] https://developer.android.com/blog/posts/notes-from-google-play-2026

### Observed / industry

- There is a "Featuring Nomination" form for newly launched apps (under 4 months old, rating 3.0+, or 3.8+ for games) according to some sources. Others say no general form exists [I] https://www.apptweak.com/en/aso-blog/how-to-get-your-app-featured-on-the-app-store. **Conflicting.** The skill should point users to the promotional-content featuring request, which Google documents.
- Industry ranking-factor models list title as the strongest metadata field, then install velocity, retention or uninstall rate, ratings and vitals. None of this is officially weighted [I] https://www.apptweak.com/en/aso-blog/google-play-ranking-factors
- GEO for AI surfaces: Ask Play and Gemini draw "first from the description and key features in your Google Play listing" [I] https://www.testerscommunity.com/blog/ask-play-gemini-app-discovery-developers. This is consistent with Google's [V] wording above.

---

## 10. Localization

### Official (Google says)

- Store listings can be localized into the Play "Supported languages" list. It is alphabetical, starting "Afrikaans – af, Albanian – sq, Amharic – am, Arabic – ar, Armenian – hy-AM…" [S] https://support.google.com/googleplay/android-developer/table/4419860 , https://support.google.com/googleplay/android-developer/answer/9844778. *I could not verify the total count. Industry says about 77 locales.* [I]
- **Machine translation:** "instantly translate your store listings and in-app products into **29 languages** with our machine translation service at no cost". Paid human translation is available in up to 48 languages [S] https://play.google.com/console/about/translationservices/
- **Gemini app-string translation** (2025): "automatically translate app strings with Gemini at no cost… preview translations using a built-in emulator… edit or disable" [V] https://developer.android.com/blog/posts/new-tools-and-programs-to-accelerate-your-success-on-google-play
- **Gemini store listing localization** (I/O 2026): "uploading a structured file (like a CSV or Google Sheet). Gemini models enable Play Console to pre-populate your listings across different languages for your review." This also covers AI-translated subscription benefits [V] https://developer.android.com/blog/posts/i-o-2026-what-s-new-in-google-play
- Localized graphics are supported per language: icon, feature graphic, screenshots and video. Localized experiments can test them (section 4) [S].
- Wear OS listings must "be localized in languages offered by the app" (WO-G2) [V].

---

## 11. Pre-registration, early access, form factors, PC

### Official (Google says)

- **Pre-registration** [S] https://support.google.com/googleplay/android-developer/answer/9859047:
  - Optional reward: one free active one-time product (not subscriptions). It can't be toggled during an active campaign.
  - Auto-install on launch: ≤200 MB on Wi-Fi or cellular; 200 MB–2 GB on Wi-Fi only; >2 GB never. Requires Android M+ and Play Store 19.2+. Excludes child (<13) and managed accounts.
  - Pre-registration CSLs and pre-registration promotional content (1-week duration) are available.
  - Up to **90 days** per country [I].
- **Game Trials** and **Wishlists** for paid and PC titles, plus a dedicated PC games menu [V] https://developer.android.com/blog/posts/notes-from-google-play-2026
- **Google Play Games on PC** reached GA (2025) with a catalog of over 200,000 titles. 2026 brought the Play Games PC SDK, unified Play Console distribution, and "Buy Once, Play Anywhere" bundling [V] (2025 and 2026 recaps above). **Play Games Sidekick** (in-game overlay) reached 370M+ players. Level Up guidelines require testing Sidekick [V].
- **Cross-device discovery:** cross-device install prompts for Wear and TV [V] https://developer.android.com/docs/quality-guidelines/tv-app-quality. Case study: FotMob Wear OS adoption [V] (blog index).
- **Wear / TV storefronts:** TV apps "appear on the Play Store on TV devices immediately" once they meet the TV requirements. Form-factor artifacts that fail review block all listing updates: "Updates to your Google Play store listing can only be published if all changes are approved" [V] (TV and Wear quality pages).
- **Save for later:** Play Console lets you batch changes before sending them for review [V] (blog index).

---

## 12. What's new 2024–2026 (chronological digest)

- **2024:** Keyword-targeted CSLs and Gemini-drafted CSL descriptions (I/O, July 2024) [S]. Engage SDK and Collections launched (July 2024) [V link]. Testing of "Ask Play about this app" and AI review summaries began [I].
- **2025:**
  - "Ask Play about this app" (Gemini Q&A under the Install button) rolled out around May 2025 [I] https://www.androidauthority.com/google-play-store-ask-play-about-this-app-rolling-out-3562259/
  - Objective-based Play Console overview pages, including Grow users (Oct) [V].
  - Asset library [V].
  - Halt fully-rolled-out releases [V].
  - Low-memory-kill and excessive-wake-lock vitals [V].
  - You tab (Sept) [V].
  - Promotional content, YouTube listings and Play Points coupons opened to all games [V].
  - Play Points open to all eligible titles [V].
  - Deep-link emulator and Gemini string translation (Oct) [V].
  - Games Level Up program [V].
  - Play Games on PC GA [V].
  - AI review summaries widely visible [I].
- **2026:**
  - March: business model changes [V].
  - May, I/O: Ask Play, Play Shorts, Gemini app discovery, Engage on store listings, one-click keyword CSLs, Gemini store listing localization via CSV, reach metric, traffic sources, AI insights [V].
  - June 30: new fee structure. Sept 30: Apps Experience and Level Up rate cards [V].
  - July: CTR replaces conversion rate [S].
  - Aug 26: memory, bitmap, DEX thresholds (enforced Feb 2027) and Zero-Tap Sign-In (Apr 2027) [V].
  - Aug 31: target API 36 [V].
  - Oct 13: Ask Play comparisons, Game finder, Play in Gemini (6M installs), Sprints, Quests, Playbacks [V].
  - Nov 18: foldable screenshots live. Required from Apr 2027 together with Tier-3 adaptive quality. Games Tier 3 from Aug 2027. API 37 from Aug 2027 [V].
  - Dec 16: year recap [V].

---

## 13. Implications for the skill (derived, not Google statements)

### Auto-checkable (lint)

- Title ≤30. Short description ≤80. Full description ≤4000.
- No emoji or emoticon/kaomoji characters in the title or developer name.
- No ALL-CAPS words unless on a brand allowlist.
- No repeated special-character sequences.
- Flag ranking, promo and CTA words in the title, developer name and short description ("#1", "best", "top", "free", "sale", "% off", "new", "download now", "install now", "update now", "no ads", "Editor's choice", "app of the year").
- Detect keyword stuffing: repeated tokens, comma-separated word blocks, vertical lists.
- Flag unattributed testimonials ("“…” – user") and competitor brand names.
- Check that the short description is not duplicated verbatim in the full description.

### Asset checks

- **Icon:** 512×512, 32-bit PNG, ≤1 MB, opaque corners (no transparency in the corners), no pre-rounded corners or drop shadow (heuristic).
- **Feature graphic:** 1024×500, no alpha.
- **Phone screenshots:** count 2–8 (warn if <4 or <1080 px, which blocks promotion eligibility), 320–3840 px per side, ratio ≤2.3, no alpha, ≤8 MB.
- **Foldable screenshots:** a 1:1, 4:3 and 10:16 set (3–8). Required for submissions from Apr 2027.
- **Tablet:** ≥1080 px.
- **Chromebook:** 4–8 at 16:9 ≥1920 wide.
- **Wear:** 1:1, no frames.

### Code-side checks (in-repo)

- targetSdk ≥36 (and 37 by Aug 2027).
- In-App Review API use: no pre-prompt sentiment question and no button bound to `launchReviewFlow`.
- App bundle usage, R8 minify enabled (DEX ≥25%).
- Adaptive layout: no `screenOrientation` lock, `resizeableActivity` not false.
- Restore Credentials API (if sign-in).
- Engage SDK presence for eligible verticals.
- Deep link / App Links verification.

### Advisory (cannot be automated)

- Vitals below 1.09% crash / 0.47% ANR overall and 8% per device.
- Run CSLs and experiments using retained first-time installers.
- Submit promotional content ≥14 days ahead for featuring.
- Localize with Gemini CSV import.
- Reply to reviews (≤350 chars).
- Use the CTR peer benchmarks.
- Keep descriptions, tags and events fresh for Ask Play and Gemini.
- Apply for the Large Screen badge, Level Up and Apps Experience.

---

## 14. Could not verify (open items)

1. **Exact wording of the Metadata policy page and preview-asset "Don't" lists.** support.google.com was blocked, so I relied on snippets. In particular I could not confirm on a Google page whether "free", "top" and "best" are listed verbatim, or the "≤20% text" screenshot rule.
2. **Tag limit (5)** and the official tags list. These are industry-only.
3. **CSL limit details:** whether the limit is 50 or 100 for some partners, the keyword count per CSL, how store listing groups work in full, and the launch date of store listing groups.
4. **Experiment defaults:** default confidence level and MDE values; whether the title can be tested.
5. **Promotional content:** exact image dimensions, and the "60 days" wording (window versus minimum).
6. **Review reply 350-char limit.** This is industry-sourced; one source attributes it to Workspace Marketplace instead.
7. **Store-listing language count** (about 77 per industry) and the exact machine translation list.
8. **Search-terms report changes in 2026** (top-50 global keywords): third-party only.
9. **Rating recency weighting formula.** Google never published it.
10. **How developers supply Play Shorts content**, and Ask Play's exact data sources beyond "store listing and user reviews".

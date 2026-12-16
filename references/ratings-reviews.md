# Ratings & Reviews

Ratings feed ranking on both stores [Official]. They're shown on the search card, and AI summaries of reviews (Apple iOS 18.4+; Google 2025; Ask Play comparisons 2026) now sit at the top of the review section. A rating fix is a visibility fix and a conversion fix at once.

## 1. Targets
- **≥4.0★** clears the step where people stop trusting an app. **≥4.5★** for competitive categories.
- 3→4★ ≈ +89% conversion [Old survey, most cited].
- Volume and recency matter. Play weights recent ratings, and both stores show ratings **per country** (Play also per device type).
- Apple: the summary rating is per territory. You can reset it on a new version, but **use this sparingly**: it wipes social proof.

## 2. Prompt implementation (auto-fixable in code)

### Rules [Official]
| | Apple | Google |
|---|---|---|
| API | `AppStore.requestReview(in:)`, SwiftUI `@Environment(\.requestReview)`. `SKStoreReviewController` is deprecated | Play In-App Review API (`ReviewManagerFactory`, `requestReviewFlow`, `launchReviewFlow`; `com.google.android.play:review`) |
| Frequency | System shows it ≤3× per 365 days | Undisclosed quota; ~1 per month at most |
| Don't | prompt on launch or onboarding; prompt from a user action or button; interrupt a task; prompt twice for the same version | ask **any** question before or while showing the card (opinion or predictive); trigger from a CTA button; overlay, resize or dismiss the card |
| Custom prompt | Disallowed (5.6.1) | The card is the only allowed UI |
| Explicit "Rate us" button | Link to `https://apps.apple.com/app/id<ID>?action=write-review` | Link to `market://details?id=<pkg>` (fallback `https://play.google.com/store/apps/details?id=<pkg>`) |

### Trigger design: the "success moment"
Fire the native prompt only when **all** of these hold:
- the user just completed a meaningful positive action (finished a workout, saved a document, won a level, delivery confirmed, Nth habit check-in, streak milestone)
- ≥3 sessions and ≥2 days since install (tune per app)
- no crash or error in this session; not right after a paywall decline or failed purchase
- no prompt in the last ~30–60 days and none for this app version
- (iOS) the user is not mid-flow; wait ~1–2 s after the success UI settles

Never ask about sentiment first. A separate "Send feedback" item in Settings or Help is fine and should always be there, so unhappy users have somewhere to go that isn't a 1★ review.

See `fix-recipes.md` for Swift, SwiftUI, Kotlin, Flutter, React Native and Expo implementations.

## 3. Review analysis workflow
1. Pull reviews:
   - iOS: `store_fetch.py ios-reviews --id <id> --pages 10` (≤500 most recent per country).
   - Android: ask for a Play Console CSV export, or WebFetch the listing.
   - Or use the App Store Connect API (`customerReviews`) / Play Developer API (`reviews`, last 7 days) with the user's keys.
2. `reviews_analyze.py reviews.json` gives:
   - rating mix
   - negative themes: crash, performance, login, ads, pricing, sync, UX, feature requests, notifications, support, privacy
   - per-version trend
   - user language for keywords and captions
   - a reply-first queue
3. Map each top negative theme to an owner: bug → engineering, pricing → product, confusion → onboarding/UX, missing feature → roadmap. Fix the top theme before running any rating campaign; prompting unhappy users just produces 1★ reviews.
4. Ship the fix → say so in What's New → reply to affected reviews ("Fixed in 3.4. Could you give it another try?").

## 4. Replying to reviews
- Google: replying to a negative review raises it by **+0.7★ on average**. Users are about 6× more likely to revise a rating after a reply (Hassan et al.).
- Apple: the reviewer is notified and can update. Only your latest reply is shown.
- **Priority:** 1–2★ on the current version → technical issues → reviews with many "helpful" votes → long, detailed 3★ reviews.
- **Template structure** (≤350 chars on Play):
  1. Thank them, by name if shown.
  2. Acknowledge the specific issue (no copy-paste feel).
  3. Fix status or workaround.
  4. Support contact for account-specific issues (no personal data in public).
  5. Invite them to update the review once it's resolved.
- **Never:** argue, blame the user, include personal info, market other products, or offer incentives for changing a rating.
- Replies can be posted via API (App Store Connect `customerReviewResponses`; Play `reviews.reply`), but **only after the user approves the text**.

## 5. Review text = AI-surface content
- Apple's review summaries and Google's AI summaries and Ask Play comparisons are built from review text. Recurring complaints become the summary every new visitor reads.
- The fastest way to change a summary is to fix the top complaint, then earn fresh reviews through correctly timed prompts after the fix ships.
- Feature words users repeat in positive reviews ("offline", "widgets", "no ads") are good keyword and caption candidates. They match how people actually describe the app.

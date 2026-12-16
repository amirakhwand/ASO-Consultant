# Policy Guardrails: What claude-aso Must Never Recommend

Every proposal (metadata, creative brief, code change, growth tactic) is checked against this list before it reaches the user. The `aso-verifier` agent enforces it. When a growth idea conflicts with policy, recommend a compliant alternative and say why.

## Both stores
| Never | Why | Compliant alternative |
|---|---|---|
| Competitor names, trademarks or celebrity names in any metadata (title, subtitle, keyword field, description, screenshots) | Apple 2.3.7, 4.1, 5.2.1; Google Metadata / Impersonation policy. A top rejection reason | Target the generic category terms competitors rank for. Use Apple Ads or Google Ads to bid on competitor terms where allowed |
| Keyword stuffing, keyword lists, repeated keyword blocks | Apple 2.3.7 ("irrelevant phrases"); Google bans "word blocks", "repetitive keywords" | Natural sentences that cover use cases and synonyms |
| Fake, paid or incentivized ratings, reviews or installs; review exchanges; bots | Apple 5.6.3 Discovery Fraud, 3.2.2(x); Google User Ratings, Reviews & Installs policy | Native prompts at success moments; better product; review replies |
| Sentiment gating ("Enjoying the app?" → prompt only happy users) | Google In-App Review API: no questions before or while showing the card. Apple: "filtered" feedback = manipulation | Trigger on engagement signals only, and keep a separate, always-available "Send feedback" entry |
| Custom review dialogs that imitate the system prompt | Apple 5.6.1 | `AppStore.requestReview` / Play In-App Review API |
| Review prompt tied to a button | Apple HIG; Google API rules | Button opens the store page (`?action=write-review` / `market://details?id=`) |
| Forcing a rating or review to unlock features, or rewarding one | Apple 3.2.2(x); Google ratings policy | None. Don't do it |
| Unverifiable claims: "#1", "best", "top", "most popular" | Apple 2.3.7 (unverifiable claims in subtitle); Google bans ranking claims in title, icon and developer name | Specific, provable facts: "4.8★ from 120K ratings", "Featured in The Verge" (attributed) |
| Misleading screenshots or features that don't exist | Apple 2.3, 2.3.3; Google misleading metadata | Real UI. Captions the screen proves |
| Choosing an irrelevant category to game charts | Apple 2.3.5; Google | The most relevant category; secondary category as a hedge (iOS) |
| Multiple copies or near-duplicates of the same app to capture more keywords | Apple 4.3 Spam; Google Repetitive Content | One app, CPPs/CSLs, localization |
| Impersonating brands or official affiliation in the developer name or icon | Apple 4.1, 5.2.1, 5.6.2; Google Impersonation | Your own brand |
| Health or medical claims: diagnosis, treatment, cure, or measurement-accuracy claims ("measure stress levels", "detects anxiety", "perfect for ADHD", "clinically proven") without regulatory clearance or published validation, in any metadata or screenshot | Apple 1.4.1 (medical apps that could give inaccurate data or readings face greater scrutiny; must disclose data and methodology), 5.1.3 (health data); Google Health apps / Health Content and Services policy (no misleading or unverified health claims) | Trend and awareness wording: "See your HRV trends", "Notice how your routines affect how you feel", "Designed with ADHD users in mind" (only if true). Note "not a medical device" where relevant. Name **Apple Health** in plain text only: no Apple logos or Health app icon in screenshots or creatives (Apple trademark guidelines; use Apple's official "Works with Apple Health" badge only under its terms) |

## Apple-specific
- **No prices or discount amounts** in the name, subtitle, keywords, screenshots, previews or creative assets (2.3.7, 2.3.14). Promotional text can mention a sale without a specific price figure. Keep exact prices out of the description too (Apple best practice).
- **No mention of other mobile platforms or marketplaces** (Android, Google Play) anywhere in metadata or screenshots (2.3.10).
- **Screenshots:** more than half must show the app in use (2.3.3). All assets must suit 4+ (2.3.8).
- **Previews:** in-app screen capture only (2.3.4).
- **Apple recognitions** ("Editor's Choice", "App of the Day", Apple Design Award) don't belong in creative assets (asset best practices).
- **Keyword field:** no "app", category names, competitor names, or terms irrelevant to the app.
- "For Kids" / "For Children" is reserved for the Kids category (2.3.8).
- What's New must describe significant changes (2.3.12).
- **Subscriptions (3.1.2):** auto-renewing subscriptions need a Terms of Use (EULA) link and a privacy policy link in the metadata, and clear renewal terms in the app. See the checklist in `ios-app-store.md` §8.

## Google Play-specific
- **Title, icon, developer name:**
  - no emoji, emoticons, kaomoji or repeated special characters
  - no ALL CAPS unless it's the brand
  - no ranking or performance terms ("#1", "best", "top", "popular", "app of the year", "Best of Play")
  - no price or promo text ("free", "sale", "% off")
  - no Play program badges
  - no misleading symbols such as fake notification dots
- **High-risk (enforced unevenly):** "new", "no ads", "download now", "install now", "million downloads" in the title, icon, developer name or short description.
- **Description:**
  - no unattributed or anonymous testimonials
  - no comparisons with named apps or brands
  - no keyword lists
  - no excessive repetition or length padding
- **Preview assets:** no performance claims, prices or CTAs like "Download now". Localize assets that contain text.
- **Promotional content:** images can't contain text or logos. The content must be genuinely new (no evergreen events).
- **Promo video:** monetization off, not age-restricted.

## Things the skill must not do on its own
- **Push metadata live** (`fastlane deliver/supply`, App Store Connect or Play APIs) without the user's explicit go-ahead. Every change ships through review and is visible to every user.
- **Reset the iOS rating summary.** It's irreversible; recommend it only with a clear rationale (e.g. a rebuilt app) and let the user decide.
- **Post review replies** without the user approving the text.
- **Change the Play package name or iOS bundle ID.** Neither can be changed for a live app.
- **Delete localizations** or screenshots the user didn't ask to remove.

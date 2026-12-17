# Off-Store Discovery: Web, AI Assistants, Paid, Social, PR

Store visibility also depends on things that happen outside the store: brand searches, download velocity, and what the web and AI assistants say about the app. This file covers what the skill can generate, and what it can only point to.

## 1. AI-assistant discovery ("GEO for apps")
**Confirmed [Official]:**
- **Google Play in Gemini** "matches their request to your store listing and key features" (6M installs in its first 2 months, 2026).
- **Ask Play** answers questions and builds side-by-side comparisons that "summarize your store listing and user reviews".
- **Apple App Store Tags** and Personalized Collections ("App Notes") are generated from App Store Connect metadata and signals.
- Siri and Apple Intelligence act on *installed* apps through **App Intents**. No evidence they recommend uninstalled apps.
- **ChatGPT and Perplexity** recommend from web search plus training data. Research (arXiv 2510.18364) shows LLMs use about 16 inconsistent criteria, and the criteria in the prompt shift what they recommend.

**What to do (the skill can draft all of it):**
1. **Write listings that answer comparison questions explicitly**, in the Play full description and the iOS description (which feeds Tags):
   - who it's for
   - top use cases
   - key features named plainly
   - pricing model (free / freemium / subscription)
   - offline support
   - platforms (Watch, iPad, web)
   - privacy stance
   - what makes it different from alternatives (no named competitors on Play)
2. **Keep tags and categories accurate** (Play tags, Apple tag deselection).
3. **Reviews feed the summaries:** fix the top complaints, and prompt at success moments.
4. **A web landing page that LLMs can cite.** Server-rendered text with:
   - an H1 combining brand and category ("Habitly: habit tracker for iPhone & Android")
   - features and use cases
   - FAQ ("Is Habitly free?", "Does it work offline?")
   - a comparison or "alternatives" page that is honest and factual
   - press quotes
   - store badges
   - `MobileApplication` JSON-LD
   - the same facts as the store listing (consistency builds trust)
5. **Third-party mentions:** listicles ("best habit tracker apps 2026"), Reddit and community answers, press, YouTube reviews. LLM answers lean heavily on these. This is human outreach.
6. **App Intents and App Shortcuts** (iOS) and **Engage SDK** (Android) put the app into system surfaces after install, which helps engagement and retention signals.
7. apps.apple.com is a crawlable web store (Nov 2025). The product page is itself a web page LLMs can read, so its copy matters beyond the App Store.

## 2. Web → app
| Item | Auto-fixable | Notes |
|---|---|---|
| Smart App Banner `<meta name="apple-itunes-app" content="app-id=…, app-argument=…">` | yes | Safari iOS only. Hidden if the app isn't available in the user's region |
| `apple-app-site-association` + Associated Domains | yes (file + entitlement) | No redirects, no extension, each subdomain separately |
| `assetlinks.json` + `autoVerify` intent filters | yes | Play App Signing SHA-256 |
| schema.org `MobileApplication` / `SoftwareApplication` | yes | Real ratings only. Name, offers.price, aggregateRating, operatingSystem, applicationCategory |
| Store badges with campaign tracking (`pt`/`ct`, `ppid`, Play `referrer`) | yes | Attribute web → install |
| Google web "app packs" | n/a | Driven by store title, description and rating |
| Firebase App Indexing | don't | Deprecated. Use App Links + Engage + web pages |

## 3. Paid acquisition → organic (advice only)
- Turning off ads at a large US developer cut **organic installs by about 20–30%**, mostly because chart rank fell (arXiv 2504.16151, 2025). Paid bursts raise velocity, then chart rank, then organic installs.
- Bidding on your **own brand** usually takes clicks you'd get organically anyway (organic substitutes for 37–99.5% of them). Do it only if competitors bid on your brand or ads crowd you out.
- **Apple Ads** (renamed from Apple Search Ads, April 2025):
  - placements in search results (multiple slots since March 2026), the Search tab, Today, and product pages
  - CPP-based ad variations
  - the **Apple Ads Platform API** offers free official search-popularity data (1–100) to account holders
- **Google App Campaigns** run across Search, Play, YouTube, Display and Discover. Pre-registration campaigns are available.
- Concentrate spend around launches, major updates, events and featuring windows. Measure your organic baseline before and after.

## 4. Pre-launch
- **Apple pre-orders:** 2–180 days before release (2–365 for existing apps entering new regions).
- **Google pre-registration:** 90 days per country, optional reward, auto-install at launch, pre-registration CSL and promotional content.
- Nominate for featuring (Apple, ≥3 weeks; ideally 2–3 months ahead). Prepare an In-App Event or Promotional content for launch week.
- Build a waitlist, beta (TestFlight public link, Play open testing) and creator seeding so day-1 velocity is concentrated.

## 5. Social, creators, PR, referrals (advice only)
- Short-form video (TikTok, Reels, Shorts) drives **brand searches**, which bring the most installs per impression and lift velocity. Reuse winning vertical video as Play Shorts content and app preview drafts.
- Referral programs: in-app invites carrying universal or app links, plus attribution. A double-sided reward, if any, must never be tied to ratings.
- PR and "best X apps" articles feed both web SEO and LLM answers.
- Cross-promotion: `SKOverlay` / `SKStoreProductViewController` with a CPP ID on iOS; "More by developer" on Play.

## 6. Retention & quality, the hidden ranking inputs
- Google states that user loss rate (target <5%), DAU/MAU (>8%) and vitals decide quality treatments and visibility. Apple counts "user behavior … and more".
- Before spending on visibility, check that new users stay. Look at day-1/7/30 retention by source in App Store Connect cohorts (2026) or Play Console traffic-source breakdowns.
- An ASO win that brings irrelevant users will reverse itself: poor retention lowers behavioral relevance.

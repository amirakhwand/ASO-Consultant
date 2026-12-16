# Experiments, Audience Pages, Events & Featuring

## 1. A/B testing

| | Apple PPO | Google Store Listing Experiments |
|---|---|---|
| What you can test | icon, screenshots, previews | icon, feature graphic, screenshots, video; plus short and full description (localized experiments). **Not the title** |
| Variants | up to 3 treatments + original | up to 3 variants + current |
| Concurrency | 1 test at a time | 1 default-graphics experiment OR up to 5 localized |
| Duration | ≤90 days | auto-ends at 6 months |
| Confidence | indicator at ≥90% | you set it (90% default → 1 in 10 results is a false positive) |
| Metric | conversion (impressions → downloads) | first-time installers or **retained first-time installers** (recommended) |
| Limits | not on CPPs; alternate icons must ship in the binary; a new version mid-test skews results | no split by traffic source → noisy |

### Method
1. **Hypothesis:** "Leading with the outcome ('Build habits that stick') instead of the feature list will lift conversion for search traffic, because searchers already know the category."
2. **One variable per test**, or bold concept-vs-concept tests first, then iterate on details.
3. **Sample size:** two-proportion test, 80% power.
   - Rough guide at baseline CVR *p* and relative MDE *d*: n per arm ≈ 16·p(1−p)/(p·d)².
   - Example: p = 30%, d = 10% → ~3,700 page visitors per arm. p = 5%, d = 10% → ~30,000.
   - **Low-traffic apps should test bold changes.**
4. **Run whole weeks** (7, 14, 21 days). Don't stop at the first significant reading.
5. On Play, use **A/B/B** (two identical B arms). If the B arms disagree, don't trust the result.
6. Use **95% confidence** for irreversible or brand changes (an icon rebrand).
7. **Validate after rollout:** compare CVR by source for 2+ weeks. Check retention and revenue per variant: a screenshot that over-promises lifts installs and hurts retention.
8. **Test priority:**
   1. first screenshot message
   2. caption style or size
   3. screenshot order
   4. social proof slot
   5. icon
   6. video vs no video
   7. orientation or layout
   8. seasonal set

## 2. Audience pages: Apple CPP & Play CSL
| | iOS Custom Product Pages | Play Custom Store Listings |
|---|---|---|
| Max | **70** | **50** |
| What varies | screenshots, previews, promotional text, **keywords**, creative assets (iOS 27) | name, icon, descriptions, all graphics |
| Organic search | **Assign keywords** (from the keyword field) → the CPP replaces the default page for those searches | target by **search keyword** (changes what people see, not rank) |
| Other targeting | URL (`?ppid=`), Apple Ads, SKOverlay | country, pre-registration, Google Ads, churned or other user state, URL |
| Deep links | per CPP (iOS 18+) | URL + App Links |

**Mapping plan (the skill generates this):**
- Keyword-intent clusters → 1 page each (e.g. "sleep sounds" / "meditation for anxiety" / "kids bedtime stories").
- Audiences: beginners vs pros, roles ("for nurses"), sports or leagues, game genres.
- Paid campaigns: match ad creative to the page.
- Seasons: New Year, back-to-school, holidays, big sports events.
- Play: churned-user listing → "What's new since you left".
- Customize at least screenshots 1–2. Measure conversion, retention and proceeds per page. Apple reports **+2.5 pp** average CVR.

## 3. LiveOps
### Apple In-App Events
- Up to 15 approved and 10 published at once; each ≤31 days, promotable 14 days early.
- Name 30, short 50, long 120.
- Badges: Challenge, Competition, Live Event, Major Update, New Season, Premiere, Special Event.
- Shown in search, on the product page, in editorial slots, and as search results themselves.
- **Good:** content drops, challenges, seasons, live events, major updates.
- **Bad:** daily rewards, price-only promos.
- Copy: no prices, no "#1/best", no ALL CAPS, no text on media.
- 51% of top games ran >5 events in a year (AppTweak 2026). Run one every 2–4 weeks if you have real content.

### Google Play Promotional content
- Events ≤4 weeks; major updates 28 days; pre-registration announcements 1 week.
- Tagline ≤80 chars. No text or logos on images.
- Submit ≥4 days ahead, **≥14 days ahead to request featuring**.
- Google reports >2× explore acquisitions when featured, and +3.6% revenue / +5.1% 28-day DAU for LiveOps users.
- Feeds the **You tab** (250M+ MAU) and Apps Home.

### Seasonal calendar (plan creatives 4–6 weeks ahead)
| When | Who benefits |
|---|---|
| Jan | resolutions: fitness, diet, finance, habits, language, productivity |
| Feb | Valentine's: dating, gifts, photo |
| Mar–Apr | spring cleaning, tax (finance), Ramadan (region), Easter |
| May–Jun | travel planning, graduation, Father's/Mother's Day, Pride |
| Jul–Aug | summer travel, back-to-school (education, productivity) |
| Sep–Oct | new iOS/Android release features, Halloween (games, photo) |
| Nov | Black Friday / Singles' Day (shopping, finance), Diwali |
| Dec | holidays: games, shopping, photo, year-in-review |

## 4. Featuring
- **Apple:** App Store Connect → Featuring → Nominations (App Launch / App Enhancements / New Content).
  - Submit ≥3 weeks ahead; ideally 2–3 months.
  - Attach an in-app event. Provide the universal creative asset.
  - Editors weigh UX, design, innovation, **accessibility**, **localization**, and a strong product page plus ratings.
  - Adopting platform tech (Liquid Glass icon, widgets, App Intents/Siri, Live Activities, Apple Watch, iPhone Duo) increases the odds [Industry].
- **Google Play:** request featuring inside **Promotional content** (≥14 days ahead).
  - A new-launch featuring form exists (rating ≥3.0, launched within 4 months) [Unverified].
  - Quality bar: "great quality to be eligible for featuring", covering core value, UX, technical quality, and privacy.
  - Large-screen Tier 1–2, Level Up / Apps Experience programs, and the Engage SDK open more surfaces.
- The skill drafts the nomination text: what's new, why it matters to users, platform features used, accessibility, localization, dates, markets. The human submits it.

# Search Ranking & Keyword Strategy (iOS + Google Play)

Last verified: 2026-12-16. Labels: **[Official]** Apple or Google, **[Consensus]** several independent ASO platforms agree, **[Single]** one source or contested.

## 1. How the stores rank search results

**Apple [Official]** (developer.apple.com/app-store/search): results use **text relevance** and **user behavior**.
- Text relevance comes from the title, subtitle, keywords and primary category.
- User behavior means "downloads, ratings and reviews, and more". "Ratings and reviews can influence search ranking."
- Apple's 2026 ranking paper (arXiv 2602.23234) describes combining *behavioral relevance* (taps and downloads per query) with LLM-judged *textual relevance*. It gave the biggest gains on tail queries.
- So search is moving toward meaning, not exact word match. Clear, descriptive metadata beats stuffing.

**Google [Official]**: "Apps are ranked based on a combination of ratings, reviews, downloads, and other factors."
- Results "prioritize relevance, engagement, and quality".
- Google reads "app title, description, category, images, app content, and functionality".
- Android vitals affect "discoverability and promotability".
- User loss rate and DAU/MAU decide "quality treatments" (developer.android.com/quality/core-value/user-metrics: user loss rate <5%, DAU/MAU >8%).

### Factor table

| Factor | iOS | Play | Confidence |
|---|---|---|---|
| Keyword in title | strongest | strongest | Official / Consensus |
| Subtitle (iOS) / short description (Play) | 2nd | 2nd | Consensus |
| Keyword field (iOS, hidden 100 bytes) | 3rd | n/a | Official |
| Full description | **not indexed** | indexed (long tail, semantic) | Official |
| Developer name, category | indexed, low weight | indexed, low weight | Official |
| Promoted IAP names, in-app events (iOS) | appear in search | n/a | Official / Consensus |
| Custom product pages with assigned keywords | can appear in search results instead of the default page (announced Oct 29, 2025, https://developer.apple.com/news/?id=gf6mgrs6, verified 2026-12-17; industry reports date it from July 2025) | keyword CSLs change what users see, not rank | Official |
| Download volume & velocity | high | high | Official / Consensus |
| Conversion for the query (tap-through, install) | high (behavioral relevance) | high | Official (Apple paper) / Consensus |
| Rating average, volume, recency | yes | yes (recency-weighted display) | Official |
| Retention, uninstalls | likely | yes (quality signals) | Official (Play) / Consensus |
| Crash/ANR rates | indirect (reviews) | **direct**: 1.09% crash / 0.47% ANR thresholds | Official |
| Update freshness | weak positive | weak positive; Google: "keep listings fresh" | Consensus / Official |
| Paid UA | indirect via velocity and charts | indirect | Research: turning ads off cut organic installs 20–30% (arXiv 2504.16151) |
| Screenshot caption text (OCR) | **contested; Apple hasn't confirmed** | n/a | Single |
| Backlinks / web | none | indirect (web App Packs) | Single |

**Rule:** text decides *whether* you're eligible for a query. Behavior decides *where* you rank among the eligible apps. Metadata work and conversion work have to happen together.

## 2. iOS keyword rules [Official + Consensus]

1. **Indexed text per locale:** name (30) + subtitle (30) + keyword field (100 bytes). That's 160 characters, plus developer name, category, promoted IAP names and events.
2. **Words combine across name, subtitle and keyword field within one locale.** "Sleep Sounds" + keywords `rain,meditation` → ranks for "rain sounds" and "sleep meditation". Words **don't** combine across locales.
3. Write the keyword field as **single words, comma-separated, no spaces**. Phrases waste bytes unless word order matters.
4. **Never repeat** a word already in the name, subtitle or developer name. Skip plurals of words you already have (Apple: avoid them; test plurals only for very high-value terms). Skip "app", "game", category names, stop words ("the", "and", "with"), "free", and special characters.
5. Use numerals ("3d", "5k") instead of spelled-out numbers.
6. **No competitor names, trademarks or celebrity names** (Guideline 2.3.7 / 4.1). It's a common rejection reason, and Apple can remove keywords itself.
7. The field limit is **100 bytes**. Multi-byte scripts (CJK, Cyrillic, Arabic) fit fewer characters. Count in UTF-8.
8. Name, subtitle and keyword changes need a **new app version** through App Review. Promotional text, CPPs and in-app events don't.
9. **Approximate field weight:** name > subtitle > keyword field [Consensus]. An exact phrase in the name is widely believed to beat the same phrase assembled across fields [Single/practitioner].
10. **Cross-localization:** each storefront also indexes other locales. For example, the US also indexes Spanish (Mexico) and several more; most EU and LatAm storefronts also index English (UK). Each extra locale adds 160 more indexable characters. See `localization.md`.
11. **App Store Tags (iOS 26+)** are generated by an LLM from your metadata. They show in search and on product pages, and you can deselect wrong tags in App Store Connect. Feature-explicit wording in the description and screenshots helps get the right tags.

### Name patterns that work
- `Brand: Primary Keyword Phrase` (e.g. "Calm: Sleep & Meditation")
- `Brand - Keyword & Keyword`
- `Keyword Phrase - Brand`, for new apps with no brand equity yet
- Avoid generic-only names (hard to trademark and to remember) and stuffing (rejection risk, worse conversion).

### Subtitle
- A benefit plus the 2nd keyword cluster, e.g. "Track habits, build routines".
- Don't repeat words from the name. Avoid "world's best app" (Apple discourages it).

## 3. Google Play keyword rules

1. **Title (30):** brand + #1 phrase. No emoji, ALL CAPS, "#1/best/top/free/new" (policy).
2. **Short description (80):** #1 phrase + 2nd cluster, written as a benefit. No emoji or repeated punctuation.
3. **Full description (4,000):** core phrase in the first 1–2 sentences, then 3–5 natural mentions (about 2–3% density; a vendor heuristic). Secondary phrases 1–2 times. Use synonyms, entities and use cases.
4. **Forbidden:** keyword lists, repeated keyword blocks, unattributed testimonials, competitor comparisons (policy).
5. Google understands text semantically: "habit tracker", "track habits" and "habit tracking" reinforce each other.
6. AI surfaces (Ask Play, Gemini) "summarize your store listing and user reviews". Put explicit answers in the description: who it's for, use cases, pricing model, offline support, platforms, privacy, and how it differs from alternatives.

## 4. Keyword research workflow

1. **Seed list (20–50 terms)**, in the user's own words, covering:
   - the core job and problem
   - features and use cases
   - audience ("for nurses")
   - verbs and nouns ("track habits" / "habit tracker")
   - synonyms and common misspellings ("habbit")
   - localized terms
   Mine your own and competitors' reviews (`reviews_analyze.py` → `user_language_*`).
2. **Expand:**
   - **Autocomplete:** `store_fetch.py ios-suggest` / `play-suggest` for each seed, plus seed + "a…z".
   - **Competitor gap:** `store_fetch.py competitors --term <seed>`, then `keywords.py extract`.
   - **Apple Ads:** keyword recommendations and Search Match. The Apple Ads Platform API (Aug 2026) gives free, official search popularity (1–100 and 1–5) to account holders.
   - **Play Console:** Store performance → search terms, plus Grow overview keyword recommendations.
   - **App Store Connect Analytics:** downloads by source (Search vs Browse). It has no keyword-level data.
   - **Google Trends**, for seasonality.
3. **Score** each keyword with `keywords.py score`:
   - **Relevance (1–5):** would a searcher for this term be happy installing this app? This matters most. Irrelevant traffic converts badly and hurts behavioral relevance.
   - **Popularity:** Apple 5–100, where ~90% of terms sit at the floor of 5. Otherwise a tool's volume, or how much autocomplete suggests it.
   - **Difficulty:** the strength of the current top 10 (their ratings counts, brand terms, giants).
   - **Rankability:** can this app realistically reach the top 10? Compare its rating count and downloads against the top results (`store_fetch.py ios-search --term`).
4. **Prioritize, using the keyword ladder:** new apps start with relevant long-tail phrases (3–4 words, low difficulty, popularity >5 and ideally 20+). Reach the top 5–10 there, build velocity and ratings, then climb to mid-tail and head terms. Ranking #1 on a relevant medium-volume term beats ranking #50 on a head term.
5. **Place:**
   - iOS: #1 term in the name, 2nd cluster in the subtitle, everything else as single words in the keyword field (`keywords.py pack`), overflow into cross-localization fields.
   - Play: title → short description → natural repetition in the full description.
   - Check coverage with `keywords.py coverage`.
6. **Track** 30–100 keywords per locale weekly (`store_fetch.py rank`). Keep terms that rank in the top 10 *and* convert. Replace terms stuck below #50 or bringing irrelevant users.
   - **Rank source caveat:** `store_fetch.py rank` reads the iTunes Search API (`itunes.apple.com/search`). Its order only **approximates** App Store search order: the store personalizes results, puts Apple Ads above organic results, and can differ by device and session. Use it for trends and for "ranked in the top 10 vs not at all", not as an exact position. Rows with `status: error` are failed requests; `rank: null` with `status: ok` means not in the `results_checked` results.

## 5. Categories & charts
- Charts are per country and driven mainly by **recent download velocity** (hours to days). Apple removed Top Grossing from the iOS UI; Play still shows it.
- **Choose the category** by relevance first. Among categories that genuinely fit, pick the one where your expected daily downloads reach a visible chart position.
- The iOS category word is indexed, so don't repeat it in the keyword field. The secondary category is also indexed.
- Category now also decides Apple's age and Time Allowances buckets (2026) for Games, Entertainment and Social.
- Concentrated download bursts (launch, update, paid burst, featuring, PR) lift chart rank. Chart rank brings organic installs.

## 6. Iteration & measurement
- **Record a baseline** before changing anything: keyword ranks, impressions, page views, conversion/CTR by source, rating and rating count.
- **Change one cluster at a time.** Don't change the name, subtitle and keywords together.
- **Timing:**
  - iOS changes take effect when the version is approved. Movement shows in 24–72 hours and stabilizes in 2–4 weeks.
  - Play listings go live in hours. Movement shows in 3–7 days and settles in 14–21 days.
  - Evaluate after **2–4 weeks**.
- **Cadence:** a metadata iteration every 4–6 weeks, timed with releases. Creative experiments can run continuously.
- **Confounders:** seasonality, featuring, paid bursts, competitor launches, store algorithm updates.
- iOS has no native A/B test for the keyword field. Test sequentially, or use CPP keyword assignment.

## 7. Myths & outdated claims
- "Apple indexes the description": false.
- "Screenshot captions are a confirmed ranking factor": unconfirmed.
- "Play title is 50 characters": it's been 30 since 2021.
- "Apple Search Ads gives new apps an automatic organic boost": outdated. Ads only help indirectly, through velocity.
- "Up to 35 CPPs": now 70 (Oct 29, 2025), and with assigned keywords they can appear in search results.
- "Max 5 in-app events": now 10 published, 15 approved.
- "X% keyword density guarantees ranking": a vendor heuristic, not anything Google has published.

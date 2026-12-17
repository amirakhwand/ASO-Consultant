# Localization & Cross-Localization

Localization is the cheapest large ASO lever. Each new locale adds indexable keywords and higher conversion in that market, because people install listings written in their own language.

## 1. Apple storefront → languages [Official table; indexing claim = Industry]
Source: developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations (checked 2026-12-17; page `Last-Modified: Fri, 11 Dec 2026`; the page itself shows no "last updated" date). Apple lists **50 localizations** and, for each of its **175 storefronts**, a default language plus "additional supported language(s)". ASO platforms (AppTweak, MobileAction, aso.dev) report from tests that **a storefront indexes the keyword metadata of its additional languages too**. Apple itself doesn't say this, so treat it as a strong industry claim.

| Storefront | Default | Additional (cross-localization slots) |
|---|---|---|
| United States | English (US) | Arabic, Chinese (Simplified), Chinese (Traditional), French, Korean, Portuguese (Brazil), Russian, **Spanish (Mexico)**, Vietnamese |
| United Kingdom | English (UK) | none |
| Canada | English (Canada) | French (Canada) |
| Australia, New Zealand | English (Australia) | English (UK) |
| Japan | Japanese | English (US) |
| Germany, Austria | German | English (UK) |
| France, Cameroon, Côte d'Ivoire, Gabon | French | English (UK) |
| Italy, Netherlands, Sweden, Brazil, Portugal, Korea, China mainland, Taiwan | local language | English (UK) |
| Hong Kong, Macau | Chinese (Traditional) | English (UK) |
| Spain | Spanish (Spain) | Catalan, English (UK) |
| Switzerland | German | English (UK), French, Italian |
| Belgium | English (UK) | Dutch, French |
| Luxembourg | English (UK) | French, German |
| Suriname | English (UK) | Dutch |
| India | English (UK) | Bangla, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu, Urdu |
| Pakistan | English (UK) | Urdu |
| Russia | Russian | English (UK), Ukrainian |
| Ukraine | English (UK) | Russian, Ukrainian |
| Türkiye | English (UK) | Turkish |
| Cyprus | English (UK) | Greek, Turkish |
| Greece | English (UK) | Greek |
| Czechia, Denmark, Finland, Hungary, Indonesia, Israel, Malaysia, Norway, Poland, Romania, Slovakia, Slovenia, Thailand, Vietnam | English (UK) | the local language (Czech, Danish, Finnish, Hungarian, Indonesian, Hebrew, Malay, Norwegian, Polish, Romanian, Slovak, Slovenian, Thai, Vietnamese) |
| Croatia, Bosnia and Herzegovina, Montenegro, Serbia | English (UK) | Croatian |
| Singapore | English (UK) | Chinese (Simplified) |
| Saudi Arabia, UAE, Kuwait, Qatar, Bahrain, Oman, Jordan, Iraq, Libya, Yemen | English (UK) | Arabic |
| Egypt, Algeria, Lebanon, Morocco, Mauritania, Tunisia | English (UK) | Arabic, French |
| Benin, Burkina Faso, Cambodia, Chad, Congo (DRC), Congo (Rep.), Guinea-Bissau, Guyana, Laos, Madagascar, Mali, Mauritius, Niger, Rwanda, Senegal, Seychelles, Trinidad and Tobago, Vanuatu | English (UK) | French |
| Mexico, Argentina, Bolivia, Chile, Colombia, Costa Rica, Dominican Republic, Ecuador, El Salvador, Guatemala, Honduras, Nicaragua, Panama, Paraguay, Peru, Venezuela | Spanish (Mexico) | English (UK) |
| Uruguay, Belize | English (UK) | Spanish (Mexico) |
| All other storefronts (70, e.g. Ireland, South Africa, Nigeria, Philippines, Kazakhstan, Baltic states) | English (UK) | none |

`aso_common.IOS_STOREFRONT_LANGS` holds the same table for all 175 storefronts. Apple changes it (11 languages were added on 31 March 2026: Bangla, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Slovenian, Tamil, Telugu, Urdu; developer.apple.com/news/?id=97t4mt64), so re-check the page before a big localization plan. [Observed, Dec 2026] The product-page language menu on apps.apple.com is not the same list: it also offers Russian in several Central Asian and Caucasus storefronts and Portuguese (Portugal) in Angola and São Tomé, and omits English (UK) in Australia, New Zealand and China mainland. Plan from Apple's table above; use `store_fetch.py ios-locales` to see what is live.

**Fallbacks [Observed, Dec 2026]:** a storefront whose default language the app doesn't localize shows the closest localization the app has. Spain with no es-ES listing showed the es-MX listing; most storefronts with no matching localization show the app's primary language. So an es-MX listing can be what Spanish users in Spain see: one more reason es-MX must be real Spanish when it is live.

**Find out what is live before you plan:** `store_fetch.py ios-locales --id <ID> --country <cc>` fetches the product page in each additional language of that storefront and reports `{locale, title, subtitle, is_fallback}`. `is_fallback: true` means that locale has no listing of its own (the page shows the default locale's description and the category name in place of a subtitle). Only fallback locales are free overflow slots. The lookup `languages` field lists **app UI** languages (ISO codes, script variants merged), not store listings, so don't use it for this.

### How to use it
1. **The default locale carries your best keywords** in the name, subtitle and keyword field.
2. **Overflow keywords** go into the keyword field of an additional locale that your target storefront indexes **and that the app does not already serve as a real listing**. Run `store_fetch.py ios-locales` first and pick from the `is_fallback: true` locales (decision table below). For the US that is typically vi, ar, or ko/ru/zh when neither the UI nor a listing exists in that language; en-GB for the EU storefronts whose default is the local language (DE, AT, FR, IT, NL, SE, PT, ES, CH) and for the Spanish-default LatAm storefronts; in most other EU storefronts (PL, CZ, DK, FI, HU, RO, SK, SI, GR, HR) en-GB is the default and the local language is the additional slot. `keywords.py pack --locales N --storefront <cc> --exclude-locales <live locales>` fills up to N fields (N ≤ 1 + the storefront's number of additional locales); overflow fields come back with `locale: null` plus `candidate_locales`, and you choose the slot.
3. **Words don't combine across locales.** A phrase only ranks if all of its words are in the same locale's name, subtitle and keyword field. Put complete phrases or word pairs into the overflow locale.
4. **Name and subtitle in an additional locale are visible** to people whose device uses that language. Keep them sensible: a translated or alternate brand plus keyword. Never use gibberish keyword lists there.
5. **Don't sabotage real markets.** es-MX is also the default for Mexico and most of LatAm (and the fallback in Spain). If es-MX is live, or you sell there, es-MX must be real, good Spanish with native keywords only. Use a slot for overflow only where you don't target that language's home market and the app has no listing in it.
6. **Byte limits:** CJK, Arabic and Cyrillic characters take 2–3 bytes in UTF-8, so a 100-byte field holds fewer characters.
7. **Before changing a live locale's name or subtitle**, check what it ranks for: `store_fetch.py rank --country <home cc>` for its native terms and `--country us` (or the storefront it is an additional locale of) for English terms it may carry. A live es-MX listing can rank #1 in both MX and the US.

### Decision table: what goes into an additional locale
| State of the locale (from `ios-locales` and the app) | Use it for | Lint |
|---|---|---|
| Live real listing (own title/subtitle, `is_fallback: false`) | Native keywords for that language's market only. Never English overflow | full `metadata_lint.py` |
| No listing, but the app UI supports the language | A real listing in that language (localization opportunity), not overflow | full lint |
| No listing and no UI support, home market not targeted | **Overflow**: English keyword pairs/phrases for the storefront that indexes it; sensible name/subtitle (brand + descriptor) | `metadata_lint.py --role overflow` (keyword bytes, overlap, phrase completeness; English is expected here) |
| Home market targeted later | Leave it for the real listing; don't park overflow you'll have to pull | — |

## 2. Google Play
- No hidden keyword field and no cross-localization trick. Each language's listing is indexed for people browsing in that language.
- Supported listing languages: ~77 [Industry].
- **Free machine translation** for 29 languages. Gemini app-string translation (2025). **Gemini listing localization from a CSV or Sheet** (I/O 2026). Review every machine translation for keywords: translate the *search terms people actually use*, not your English words.
- Localized graphics (icon, feature graphic, screenshots, video) per language. Test them with **localized experiments**, up to 5 at once.
- Country-targeted custom store listings (one per country) can adapt creatives without a full translation.

## 3. Prioritizing markets
Score each market on:
- **Opportunity:** category demand and store size. Top revenue markets: US, JP, CN, KR, GB, DE, FR, CA, AU. Top download markets: IN, BR, ID, US, MX, TR.
- **Competition:** how strong the top 10 is for your keywords in that language.
- **App readiness:** is the UI localized? Pricing? Payment methods? A localized listing for an English-only app converts but then retains poorly. Say so in the listing ("English interface") or localize the app.
- **Cost:** machine translation plus native review costs little next to the indexable keywords you gain.

Typical order for an English app:
1. en-US
2. es-MX: a real Spanish listing (Mexico and LatAm, the fallback for Spain, and Spanish speakers in the US). English overflow for the US goes to a US-indexed locale the app does not otherwise serve (e.g. vi, ar, or ko/ru if neither the UI nor a listing is localized)
3. en-GB: most of the rest of the world as an additional locale
4. pt-BR
5. de-DE
6. fr-FR
7. ja
8. ko
9. then by your own analytics (App Store Connect → territories; Play → country breakdowns)

## 4. What to localize, in order of impact
1. Keyword research per locale. Never translate keywords literally: search behavior differs (German compounds, Japanese katakana vs kanji, Brazilian Portuguese slang).
2. Name/title (keep the brand, translate the descriptor), subtitle or short description, iOS keyword field.
3. Screenshot captions. Google requires localized screenshots if they contain text. Use culturally relevant imagery, local currency or units, and local social proof.
4. Description (Play: indexed; iOS: conversion and Tags).
5. Promotional text, in-app events, promotional content.
6. Preview video captions.
7. The app UI itself. Retention in a market depends on it, and Apple's featuring criteria explicitly weigh localization.

## 5. Lint checklist per locale
- [ ] Each locale passes `metadata_lint.py` on its own. The limits apply per locale; CJK uses bytes.
- [ ] No English leftovers in non-English locales, unless English is the brand. **Exempt:** the hidden keyword field of a locale used only for overflow (lint it with `--role overflow`).
- [ ] iOS: no word duplicated across name, subtitle and keywords within the locale.
- [ ] Each free (fallback) additional-locale keyword field is filled for target storefronts; target coverage is checked across the storefront's locales (`metadata_lint.py --extra-listing <overflow listing>` or `--extra-keywords`).
- [ ] Screenshots with text are localized.
- [ ] The app's localizations match the listing's languages, or the listing says the UI is English-only.

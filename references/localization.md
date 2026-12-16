# Localization & Cross-Localization

Localization is the cheapest large ASO lever. Each new locale adds indexable keywords and higher conversion in that market, because people install listings written in their own language.

## 1. Apple storefront → languages [Official table; indexing claim = Industry]
Source: developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations. Apple lists **50 localizations** and, for each storefront, a default language plus "additional languages". ASO platforms (AppTweak, MobileAction, aso.dev) report from tests that **a storefront indexes the keyword metadata of its additional languages too**. Apple itself doesn't say this, so treat it as a strong industry claim.

| Storefront | Default | Additional (cross-localization slots) |
|---|---|---|
| United States | English (US) | Arabic, Chinese (Simplified), Chinese (Traditional), French, Korean, Portuguese (Brazil), Russian, **Spanish (Mexico)**, Vietnamese |
| United Kingdom | English (UK) | none |
| Canada | English (Canada) | French (Canada) |
| Australia / New Zealand | English (Australia) | English (UK) |
| Japan | Japanese | English (US) |
| Germany, France, Italy, Netherlands, Sweden, Brazil, Mexico, Portugal, Korea, China, Taiwan, Hong Kong | local language | English (UK) |
| Spain | Spanish (Spain) | Catalan, English (UK) |
| Switzerland | German | English (UK), French, Italian |
| Belgium | English (UK) | Dutch, French |
| India | English (UK) | Bangla, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu, Urdu |
| Russia | Russian | English (UK), Ukrainian |
| Türkiye | English (UK) | Turkish |
| Most of Latin America | Spanish (Mexico) | English (UK) |
| Most other countries | English (UK) | varies |

Always re-check the live table. It changes; 11 languages were added in March 2026.

### How to use it
1. **The default locale carries your best keywords** in the name, subtitle and keyword field.
2. **Overflow keywords** go into the keyword field of an additional locale that your target storefront indexes. Examples: es-MX for the US, en-GB for most EU and LatAm storefronts. `keywords.py pack --locales 2` produces the overflow field.
3. **Words don't combine across locales.** A phrase only ranks if all of its words are in the same locale's name, subtitle and keyword field. Put complete phrases or word pairs into the overflow locale.
4. **Name and subtitle in an additional locale are visible** to people whose device uses that language. Keep them sensible: a translated or alternate brand plus keyword. Never use gibberish keyword lists there.
5. **Don't sabotage real markets.** es-MX is also the default for Mexico and most of LatAm. If you sell there, es-MX must be real, good Spanish. Use these slots for overflow only where you don't target that language's home market, or write metadata that serves both.
6. **Byte limits:** CJK, Arabic and Cyrillic characters take 2–3 bytes in UTF-8, so a 100-byte field holds fewer characters.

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
2. es-MX: US overflow plus all of LatAm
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
- [ ] No English leftovers in non-English locales, unless English is the brand.
- [ ] iOS: no word duplicated across name, subtitle and keywords within the locale.
- [ ] Each additional-locale keyword field is filled for target storefronts.
- [ ] Screenshots with text are localized.
- [ ] The app's localizations match the listing's languages, or the listing says the UI is English-only.

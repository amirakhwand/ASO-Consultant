---
name: aso-offstore
description: "Off-store discovery for apps: optimize for AI assistants (Google Ask Play, Gemini, Apple App Store tags, ChatGPT/Perplexity via the web), landing page SEO with MobileApplication structured data, Smart App Banners, universal links and Android App Links, web-to-app attribution, plus pointers for paid UA halo, PR, creators, referrals and featuring. Use for '/aso offstore', 'get recommended by ChatGPT/Gemini', 'landing page for my app'."
user-invocable: true
argument-hint: "<target> [website repo or url]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
  category: marketing
---

# Off-Store & AI Discovery

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `offstore-ai-discovery.md` and `fix-recipes.md` §3-4.

## Steps
1. **AI-surface readiness of the listing**: does the Play full description / iOS description explicitly state who it's for, use cases, features, pricing model, offline, platforms, privacy, differentiators? Write the suggested additions as finding recommendations for the metadata agents (they own listing proposals and lint them). Don't write a listing proposal yourself.
2. **Website**: `web_check.py <url> --json` (or `web_check.py <url> --html-file <built page>` for a website repo). It checks, without JavaScript: server-rendered H1 (brand + category), Smart App Banner (`apple-itunes-app`), JSON-LD `@type`s and `aggregateRating` (real ratings only), store badge links and their `pt`/`ct`/`ppid` (App Store) or `referrer` (Play) params, FAQ presence. Then read the copy for features and consistency with the store listing (WebFetch is fine for that prose read, not for tags). Generate missing pieces in `proposals/web/`; apply in the website repo if present.
3. **Deep links**: `web_check.py` also reports `/.well-known/apple-app-site-association` and `/.well-known/assetlinks.json`: HTTP status, every redirect (Apple's CDN doesn't follow them), Content-Type (must be `application/json`) and the declared app IDs / packages. Generate AASA + Associated Domains and assetlinks.json + autoVerify files as needed.
4. **Third-party presence** (advice): list 10 queries people would ask an assistant ("best habit tracker app for iPhone", "habit tracker that works offline") — check with WebSearch what pages rank/are cited, and list outreach targets (listicles, communities, reviewers). Do not fabricate results.
5. **Paid/PR/social pointers**: launch/update bursts, brand-term cannibalization caution, creator video reuse as Play Shorts/app previews, referral program with deep links.

Output `findings/aso-offstore.json` (category `offstore`) and generated web files under `proposals/web/` only (no listing proposals).

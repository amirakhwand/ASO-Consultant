---
name: aso-offstore
description: "Off-store discovery for apps: optimize for AI assistants (Google Ask Play, Gemini, Apple App Store tags, ChatGPT/Perplexity via the web), landing page SEO with MobileApplication structured data, Smart App Banners, universal links and Android App Links, web-to-app attribution, plus pointers for paid UA halo, PR, creators, referrals and featuring. Use for '/aso offstore', 'get recommended by ChatGPT/Gemini', 'landing page for my app'."
user-invocable: true
argument-hint: "<target> [website repo or url]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# Off-Store & AI Discovery

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `offstore-ai-discovery.md` and `fix-recipes.md` §3-4.

## Steps
1. **AI-surface readiness of the listing**: does the Play full description / iOS description explicitly state who it's for, use cases, features, pricing model, offline, platforms, privacy, differentiators? Draft additions (they go through `aso-metadata` lint).
2. **Website** (repo or URL via WebFetch): server-rendered H1 with brand + category, features, FAQ, store badges with campaign params, Smart App Banner, `MobileApplication` JSON-LD (real ratings), consistent facts with the store listing. Generate missing pieces; apply in the website repo if present.
3. **Deep links**: AASA + Associated Domains; assetlinks.json + autoVerify; generate files.
4. **Third-party presence** (advice): list 10 queries people would ask an assistant ("best habit tracker app for iPhone", "habit tracker that works offline") — check with WebSearch what pages rank/are cited, and list outreach targets (listicles, communities, reviewers). Do not fabricate results.
5. **Paid/PR/social pointers**: launch/update bursts, brand-term cannibalization caution, creator video reuse as Play Shorts/app previews, referral program with deep links.

Output `findings/aso-offstore.json` (category `offstore`) and generated files under `proposals/web/`.

---
name: aso-reviews
description: "Ratings and reviews optimization for iOS and Google Play: mine recent reviews for complaint themes and user language, per-version rating trend, prioritized reply drafts, and a policy-compliant in-app review prompt (success-moment trigger, no sentiment gating) implemented in the app's code. Use for 'my rating is low', 'get more reviews', 'reply to reviews', '/aso reviews'."
user-invocable: true
argument-hint: "<target> [reviews.csv] [repo]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# Ratings & Reviews

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `ratings-reviews.md`; for code read `fix-recipes.md` §2.

## Steps
1. **Collect**: `store_fetch.py ios-reviews --id <id> --pages 10 --country <cc>` (per key market); Play: ask for Play Console CSV (Ratings & reviews → Download) or use the Play Developer API if the user provides access.
2. **Analyze**: `reviews_analyze.py <file> --json` → distribution, themes, versions, user language, reply_first. Also note current rating & count (`ios-lookup`, `play-details`), rating for current version vs all-time.
3. **Diagnose**: top 3 negative themes with examples and likely root cause → owner (engineering / product / UX / support). A version whose average dropped = regression; tie to release notes.
4. **Prompt implementation** (if repo): `repo_scan.py <repo>` — fix missing prompt, sentiment gating (critical), prompt-from-button, deprecated SKStoreReviewController. Implement the success-moment policy in the project's language and architecture; identify 1-3 real success moments in this app's code (e.g. task completed, export done, level cleared). Add a permanent "Send feedback" entry if absent.
5. **Reply drafts**: for the `reply_first` reviews write specific replies (≤350 chars, no personal data, no incentives). Save to `proposals/review-replies.md`. Never post without approval; if the user approves and provides API keys, post via App Store Connect `customerReviewResponses` / Play `reviews.reply`.
6. **Findings** → `findings/aso-ratings-reviews.json` (category `ratings`).

Output to the user: rating health, top themes → fixes, what changed in code, reply drafts, and what to watch (rating of new version after 2-4 weeks; AI review summary text).

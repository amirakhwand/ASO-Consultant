---
name: aso-reviews
description: "Ratings and reviews optimization for iOS and Google Play: mine recent reviews for complaint themes and user language, per-version rating trend, prioritized reply drafts, and a policy-compliant in-app review prompt (success-moment trigger, no sentiment gating) implemented in the app's code. Use for 'my rating is low', 'get more reviews', 'reply to reviews', '/aso reviews'."
user-invocable: true
argument-hint: "<target> [reviews.csv] [repo]"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
  category: marketing
---

# Ratings & Reviews

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `ratings-reviews.md`; for code read `fix-recipes.md` §2.

## Steps
1. **Collect**: the orchestrator fetches `store_fetch.py ios-reviews --id <id> --pages 10 --country <cc> --out raw/ios-reviews.json` (10 pages is the default; per key market). If `raw/` holds fewer pages than that, fetch the rest into a **new** file (e.g. `raw/ios-reviews-10p.json`) and never overwrite the shared one. Play: ask for Play Console CSV (Ratings & reviews → Download) or use the Play Developer API if the user provides access.
2. **Analyze**: `reviews_analyze.py <file> --json` → distribution, themes, versions (by date), monthly buckets, regressions, `policy_signals`, user language, reply_first. `--max-rating 2` for 1-2★ themes only.
   - Rating health comes from the store aggregate and histogram (`ios-lookup`/`ios-page`, `play-details`), not from the sample: written reviews skew negative (`ratings-reviews.md` §1).
   - The lookup's current-version rating fields mirror the all-time values, so don't compare them. Derive the trend from the review sample by date (monthly buckets, per-version averages).
3. **Diagnose**: top 3 negative themes with examples and likely root cause → owner (engineering / product / UX / support). A version whose average dropped = regression; tie it to release notes and the version-history date. Version regressions as a review theme are yours; crash-rate data belongs to `aso-technical-quality` (cross-reference, don't duplicate).
4. **Prompt implementation**:
   - **Repo available:** `repo_scan.py <repo>` — fix missing prompt, sentiment gating (critical), prompt-from-button, deprecated SKStoreReviewController. Implement the success-moment policy in the project's language and architecture (check the deployment target: below iOS 16 use the `#available` fallback in `fix-recipes.md` §2; record successes in the success action, not on view appear); identify 1-3 real success moments in this app's code (e.g. task completed, export done, level cleared). Add a permanent "Send feedback" entry if absent.
   - **No repo (store-only):** write `proposals/review-prompt.spec.md`: the trigger spec (conditions from `ratings-reviews.md` §2) plus 2-4 candidate success moments taken from the listing (features the description and screenshots promise). Severity **high** when reviews show prompt spam or a gated/custom dialog is suspected; escalate to **critical** only when code confirms a custom or sentiment-gated dialog.
5. **Reply drafts**: for the `reply_first` reviews write specific replies (≤350 chars, no personal data, no incentives). Save to `proposals/review-replies.md`. Never post without approval; if the user approves and provides API keys, post via App Store Connect `customerReviewResponses` / Play `reviews.reply`.
6. **Findings** → `findings/aso-ratings-reviews.json` (category `ratings`).

Output to the user: rating health, top themes → fixes, what changed in code, reply drafts, and what to watch (rating of new version after 2-4 weeks; AI review summary text).

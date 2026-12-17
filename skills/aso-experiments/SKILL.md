---
name: aso-experiments
description: "Plan app store experiments and growth levers: Apple Product Page Optimization and Google Play store listing experiments (hypotheses, sample size, duration, A/B/B), custom product pages and custom store listings mapped to keyword clusters and audiences, in-app events and Play promotional content calendar, seasonal creatives, and featuring nomination drafts. Use for '/aso experiments', 'A/B test my screenshots', 'custom product pages', 'get featured'."
user-invocable: true
argument-hint: "<target>"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.2.0"
  category: marketing
---

# Experiments, CPP/CSL, Events & Featuring

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `experiments-liveops.md`.

## Deliverables (`proposals/growth-plan.md` + `findings/aso-growth-levers.json`, category `growth`)
1. **Test backlog** (top 5): hypothesis, single variable, variants (with caption copy), platform tool (PPO/SLE), metric (Play: retained first-time installers), confidence (90%; 95% for icon/brand), sample size, duration in whole weeks, A/B/B on Play, success/rollback criteria.
   - Sample size per arm: `n ≈ k·p(1−p)/(p·d)²`. **k = 16 assumes α = 0.05 two-sided (95% confidence) with 80% power; use k ≈ 12.4 for 90% confidence.** n is per arm, and each extra treatment adds a full n.
   - Duration: weeks = ceil(n · arms / (weekly impressions · traffic allocation)).
   - With no App Store Connect / Play Console traffic (store-only audit): give the n table for p ∈ {3, 5, 30}% × d ∈ {10, 20, 30}% from `experiments-liveops.md` §1 plus the weeks formula, and write an `info` finding that durations need the user's weekly impressions.
   - PPO: check release cadence (`ios-page` version history). If the app ships more often than the test lasts, plan a release freeze for the test window.
2. **CPP / CSL map**: keyword cluster or audience → page name, assigned keywords, promotional text, screenshot 1-2 captions, deep link, traffic source. Start with 3-5 pages.
   - iOS: every assigned keyword must be in the **same locale's keyword field** in `proposals/keyword-plan.json` (`ios.keywords.<locale>`). A word that is only in the subtitle can't be assigned; ask the keyword strategist to reserve bytes for it, even if it duplicates the subtitle. Overflow-locale words can't be assigned to an en-US CPP.
3. **LiveOps calendar** (next 90 days): in-app events (name ≤30, short ≤50, long ≤120, badge, dates) and Play promotional content (tagline ≤80, type, submit-by dates: ≥14 days before for featuring). Read current events from `ios-page` → `app_events` (yours and competitors'). Lint event copy with `metadata_lint.py <event.json> --kind event` and Play promotional content with `--kind promo-content`.
4. **Featuring**: Apple nomination draft (type, description, dates, platform features used, accessibility, localization) — submit ≥3 weeks ahead; Google promotional content featuring request.
5. **Measurement**: what to read in App Store Connect (PPO, CPP analytics) and Play Console (experiment results, CTR by listing), when.

**Scoring levers you can't observe** (CPP count, past PPO tests, Play experiments are not public): mark them "not evidenced", give them the default credit stated in `scoring-rubric.md` (not-assessable rule), and say so in an `info` finding; don't score them as absent.

All copy must pass `metadata_lint.py` rules (events: no prices/#1/all caps). Manual: creating pages/tests/events in the consoles — give exact console paths.

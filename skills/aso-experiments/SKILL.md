---
name: aso-experiments
description: "Plan app store experiments and growth levers: Apple Product Page Optimization and Google Play store listing experiments (hypotheses, sample size, duration, A/B/B), custom product pages and custom store listings mapped to keyword clusters and audiences, in-app events and Play promotional content calendar, seasonal creatives, and featuring nomination drafts. Use for '/aso experiments', 'A/B test my screenshots', 'custom product pages', 'get featured'."
user-invocable: true
argument-hint: "<target>"
license: MIT
metadata:
  author: claude-aso contributors
  version: "1.0.0"
  category: marketing
---

# Experiments, CPP/CSL, Events & Featuring

Scripts: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`. References: `${CLAUDE_PLUGIN_ROOT}/references/`.

Read `experiments-liveops.md`.

## Deliverables (`proposals/growth-plan.md` + `findings/aso-growth-levers.json`, category `growth`)
1. **Test backlog** (top 5): hypothesis, single variable, variants (with caption copy), platform tool (PPO/SLE), metric (Play: retained first-time installers), confidence (90%; 95% for icon/brand), sample size estimate from current traffic (`n ≈ 16·p(1−p)/(p·d)²` per arm), duration in whole weeks, A/B/B on Play, success/rollback criteria.
2. **CPP / CSL map**: keyword cluster or audience → page name, assigned keywords (iOS: must exist in the keyword field), promotional text, screenshot 1-2 captions, deep link, traffic source. Start with 3-5 pages.
3. **LiveOps calendar** (next 90 days): in-app events (name ≤30, short ≤50, long ≤120, badge, dates) and Play promotional content (tagline ≤80, type, submit-by dates: ≥14 days before for featuring).
4. **Featuring**: Apple nomination draft (type, description, dates, platform features used, accessibility, localization) — submit ≥3 weeks ahead; Google promotional content featuring request.
5. **Measurement**: what to read in App Store Connect (PPO, CPP analytics) and Play Console (experiment results, CTR by listing), when.

All copy must pass `metadata_lint.py` rules (events: no prices/#1/all caps). Manual: creating pages/tests/events in the consoles — give exact console paths.

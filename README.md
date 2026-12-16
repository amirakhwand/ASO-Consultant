# claude-aso: App Store Optimization for Claude Code

**Get your app seen, and get it chosen.** `claude-aso` is a Claude Code plugin that audits and optimizes iOS App Store and Google Play listings. Parallel specialist subagents each cover one part of ASO. A verifier checks every proposal against store policy. The plugin **fixes what it can directly in your repo** and gives **exact, prioritized steps** for everything that needs the App Store Connect or Play Console.

- 13 skills and 11 specialist subagents
- 9 standard-library Python tools (no API keys, no pip install)
- Research-backed references, current to December 2026, with every rule labeled *Official*, *Industry* or *Unverified*

```
/aso audit https://apps.apple.com/app/id123456789 com.example.app ./my-app-repo
```

## What it does

| | Visibility (getting seen) | Conversion (getting installed) |
|---|---|---|
| **Analyzes** | keyword relevance, popularity and difficulty; indexed-field coverage; competitor gaps; rank tracking; localization and iOS cross-localization; vitals, target SDK and quality signals; AI-surface readiness (Ask Play, Gemini, App Store Tags) | icon, first-3-screenshot narrative, caption readability, video vs. no video, rating health, review themes, description fold, benchmarks |
| **Fixes in your repo** | lint-clean title, subtitle, keyword field and descriptions written into `fastlane/metadata` or EAS `store.config.json`; overflow keyword locales; deep links; Smart App Banner and JSON-LD; R8 and target SDK | policy-compliant review prompt at success moments (and removal of sentiment gating); short display name; benefit-first release notes |
| **Hands you precise steps for** | Apple Ads and Play keyword data; CPP keyword assignment; custom store listings; featuring nominations; PR and creator outreach | PPO and store listing experiments (with sample sizes), screenshot and video production briefs, review replies (drafted for your approval), in-app events and promotional content calendar |

## Commands

| Command | Purpose |
|---|---|
| `/aso audit <target>` | Full audit: fetch once → parallel specialists → verifier → (optional) fixes → scored report and action plan |
| `/aso keywords <target or seeds>` | Keyword research, scoring, placement, iOS 100-byte field packing |
| `/aso metadata <target> [ios\|android]` | Rewrite all listing text, lint it, write it into the repo |
| `/aso creatives <target>` | Icon, screenshot and video audit, caption copy, slot-by-slot design brief, spec checks |
| `/aso reviews <target>` | Review themes, reply drafts, review-prompt implementation |
| `/aso competitors <target or term>` | Who ranks, why, keyword gaps, positioning white space |
| `/aso localize <target> [markets]` | Market priority, per-locale keywords, cross-localization plan |
| `/aso fix <repo>` | Apply every auto-fixable item in the codebase |
| `/aso experiments <target>` | A/B test backlog, CPP/CSL map, LiveOps calendar, featuring draft |
| `/aso launch <repo or idea>` | Pre-launch checklist and launch-week velocity plan |
| `/aso track baseline\|compare <target>` | Rank and rating snapshots, before/after measurement |
| `/aso offstore <target>` | Landing page, structured data, deep links, AI-assistant discovery, paid/PR/social pointers |

**A target** can be any mix of: an App Store URL or ID, a bundle ID, a Play URL or package name, and a path to your app's repository.

## How the audit works

```
Stage 0  intake + fetch once ──► <app>-aso/raw/   (store data, reviews, competitors, repo scan, lint)
Stage 1  parallel specialists  ──► findings/*.json + proposals/
         keyword-strategist · ios-metadata · play-metadata · competitor-intel · creative-director
         ratings-reviews · localization · technical-quality · growth-levers · offstore
Stage 2  aso-verifier          ──► lint every proposal, enforce policy guardrails, reject unsupported claims
Stage 3  apply safe fixes      ──► fastlane/EAS metadata, review prompt, deep links, web tags (with your OK)
Stage 4  report.py             ──► ASO-REPORT.md · ACTION-PLAN.md · aso-report.html · audit-data.json
```

The **ASO Health Score (0–100)** weights eight categories:
- Keywords 20
- Metadata 15
- Creatives 20
- Ratings 15
- Localization 10
- Quality 10
- Growth 5
- Off-store 5

See [`references/scoring-rubric.md`](references/scoring-rubric.md).

## Install

**As a Claude Code plugin:**
```
/plugin marketplace add <your-github-user>/claude-aso
/plugin install claude-aso@claude-aso
```

**Manual install** (copies to `~/.claude/skills` and `~/.claude/agents`):
```bash
git clone https://github.com/<your-github-user>/claude-aso.git
```
```bash
cd claude-aso && ./install.sh
```
Uninstall with `./uninstall.sh`. Requires Python 3.8+. Network access to `itunes.apple.com`, `apps.apple.com` and `play.google.com` is needed for live store data, and to the image CDNs (`is1-ssl.mzstatic.com` … `is5-ssl.mzstatic.com`, `play-lh.googleusercontent.com`) for viewing icons and screenshots. The audit runs a network preflight and records blocked hosts instead of guessing. Without network access, the skill works from your repo files and console exports. Apple rate-limits bursts (HTTP 403/429); the scripts back off automatically (10/20/40 s; set `ASO_BACKOFF_BASE` to change the base).

## The tools (usable on their own)

```bash
# Lint a listing or a fastlane metadata folder against limits and policy
python3 scripts/metadata_lint.py fastlane/metadata --keywords "habit tracker,daily planner" --competitors "Streaks"
```
```bash
# Which of the US storefront's extra languages already have a live listing? (free ones can carry overflow keywords)
python3 scripts/store_fetch.py ios-locales --id 123456789 --country us
```
```bash
# Build the optimal iOS keyword field, plus an overflow field for a free cross-localization locale
python3 scripts/keywords.py pack --title "Habitly: Habit Tracker" --subtitle "Daily Routine Planner" \
    --candidates candidates.txt --category "Health & Fitness" --locales 2 --exclude-locales es-MX
```
```bash
# Which target phrases can this listing rank for at all? (--ranks marks terms the app already ranks for)
python3 scripts/keywords.py coverage --listing examples/listing.ios.good.json --targets "habit tracker,mood journal"
```
```bash
# Public store data: lookup, autocomplete, reviews, ranks, competitor sets
python3 scripts/store_fetch.py ios-lookup --id 123456789
```
```bash
python3 scripts/store_fetch.py ios-suggest --term "habit"
```
```bash
python3 scripts/store_fetch.py rank --platform android --app com.example.app --terms "habit tracker,routine planner"
```
```bash
# Review themes, version regressions, user language, reply queue
python3 scripts/reviews_analyze.py reviews.json
```
```bash
# Asset specs (icon, screenshots, feature graphic)
python3 scripts/assets_check.py --platform android --dir fastlane/metadata/android/en-US/images
```
```bash
# What's fixable in the codebase
python3 scripts/repo_scan.py ./my-app
```
```bash
# Write lint-clean proposals into fastlane metadata (diff first)
python3 scripts/metadata_apply.py --proposal proposal.json --target fastlane/metadata --dry-run
```
```bash
# Marketing site: H1, Smart App Banner, JSON-LD, badge links + campaign params, FAQ, AASA / assetlinks
python3 scripts/web_check.py https://example.com --json
```
```bash
# Check findings files, then build the report
python3 scripts/report.py --audit-dir my-app-aso --validate-only
```

## What's inside

```
.claude-plugin/        plugin + marketplace manifests
skills/aso*/           13 skills (hub + 12 workflows)
agents/aso-*.md        11 specialist subagents incl. the adversarial verifier
scripts/               stdlib Python tools
references/            distilled, sourced knowledge (what the agents read)
docs/research/         full research notes with sources and confidence labels
examples/              sample listings and fastlane folders (good and bad)
tests/                 offline unit tests (python3 -m unittest discover -s tests)
```

## Principles
1. **Relevance first.** Irrelevant keywords bring users who don't convert, and that hurts ranking.
2. **Visibility × conversion.** Every change is judged on both.
3. **Evidence or nothing.** No invented ranks, volumes or ratings. Every claim is labeled by source.
4. **Policy is a hard constraint.** No competitor names, no "#1/best/free" on Play, no prices on iOS, no review gating ([guardrails](references/policy-guardrails.md)).
5. **You stay in control.** The skill edits files in your repo. It never uploads to the stores, posts review replies or resets ratings without your explicit go-ahead.

## Accuracy and freshness
Store rules change several times a year. The references record the date they were last checked (December 2026) and label each claim. Some Apple and Google help pages couldn't be read directly during research; facts from them are marked and should be re-checked. [`docs/research/`](docs/research) has the full notes and source URLs. PRs that update a rule must cite the official source.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Run `python3 -m unittest discover -s tests` before opening a PR.

## License
MIT

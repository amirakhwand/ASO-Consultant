# claude-aso

**App Store Optimization for the iOS App Store and Google Play, as an agent skill for Claude Code, OpenAI Codex CLI and Google Gemini CLI.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](#requirements)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-black.svg)](#claude-code)
[![Codex CLI](https://img.shields.io/badge/Codex%20CLI-skills-black.svg)](#openai-codex-cli)
[![Gemini CLI](https://img.shields.io/badge/Gemini%20CLI-extension-black.svg)](#google-gemini-cli)

`claude-aso` audits and optimizes app store listings. Specialist agents each cover one part of ASO, a verifier checks every proposal against store policy, and the skill **fixes what it can directly in your repo** and gives **exact, prioritized steps** for everything that needs App Store Connect or the Play Console.

- **13 skills** and **11 specialist subagents**, including an adversarial verifier
- **9 standard-library Python tools**: no API keys, no `pip install`
- **Sourced references**, last checked December 2026, with every rule labeled *Official*, *Industry* or *Unverified*

```text
/aso audit https://apps.apple.com/app/id123456789 com.example.app ./my-app-repo
```

---

## Contents

- [What it does](#what-it-does)
- [Compatibility](#compatibility)
- [Requirements](#requirements)
- [Quick start](#quick-start): [Claude Code](#claude-code) · [Codex CLI](#openai-codex-cli) · [Gemini CLI](#google-gemini-cli)
- [Usage](#usage)
- [Skills and agents](#skills-and-agents)
- [Fixed for you vs. handed to you](#fixed-for-you-vs-handed-to-you)
- [Data sources and network](#data-sources-and-network)
- [Privacy](#privacy)
- [Scoring](#scoring)
- [Standalone tools](#standalone-tools)
- [Project layout](#project-layout)
- [Development](#development)
- [License and disclaimer](#license-and-disclaimer)

---

## What it does

A full audit runs in five stages:

```text
Stage 0  intake + fetch once ──► <app>-aso/raw/   store data, reviews, competitors, repo scan, lint
Stage 1  parallel specialists ──► findings/*.json + proposals/
         keyword-strategist · ios-metadata · play-metadata · competitor-intel · creative-director
         ratings-reviews · localization · technical-quality · growth-levers · offstore
Stage 2  aso-verifier         ──► lint every proposal, enforce policy guardrails, reject unsupported claims
Stage 3  apply safe fixes     ──► fastlane/EAS metadata, review prompt, deep links, web tags (with your OK)
Stage 4  report               ──► ASO-REPORT.md · ACTION-PLAN.md · aso-report.html · audit-data.json
```

| | Visibility (getting seen) | Conversion (getting installed) |
|---|---|---|
| **Analyzes** | Keyword relevance, popularity and difficulty; indexed-field coverage; competitor gaps; rank tracking; localization and iOS cross-localization; vitals, target SDK and quality signals; AI-surface readiness (Ask Play, Gemini, App Store Tags) | Icon, first-three-screenshot narrative, caption readability, video vs. no video, rating health, review themes, description fold, benchmarks |

---

## Compatibility

| | Claude Code | OpenAI Codex CLI | Google Gemini CLI |
|---|---|---|---|
| **Recommended install** | Plugin marketplace | `./install.sh --target codex` | `gemini extensions install` or `./install.sh --target gemini` |
| **How you invoke it** | `/aso audit <app>` (plugin installs: `/claude-aso:aso audit <app>`) | `$aso audit <app>`, or pick a skill from `/skills` | `/aso audit <app>` (installed by `install.sh`), or ask in plain language |
| **Parallel specialists** | Yes, as subagents | Yes, as agent roles written by `install.sh` | Subagents (a Gemini preview feature), written by `install.sh` |
| **Without subagents** | n/a | The skill runs each specialist brief inline, one after another | Same |

All three platforms read the same `SKILL.md` files. The differences are how the specialists are packaged and how the plugin root path is resolved, which `install.sh` handles for you.

---

## Requirements

- `python3` 3.8 or newer (standard library only)
- `git` and `bash` for the manual installer (macOS, Linux, or WSL on Windows)
- Network access to the public store endpoints for live data (see [Data sources and network](#data-sources-and-network)). Without it, the skill still works from your repo files and console exports.

---

## Quick start

### Claude Code

**Option A: plugin marketplace (recommended).** Inside a Claude Code session:

```text
/plugin marketplace add amirakhwand/ASO-Consultant
```

```text
/plugin install claude-aso@claude-aso
```

Or from your shell, in one step (Claude Code v2.1.292 or later):

```bash
claude plugin install claude-aso --marketplace amirakhwand/ASO-Consultant
```

**Option B: manual install** into `~/.claude/skills` and `~/.claude/agents`:

```bash
git clone https://github.com/amirakhwand/ASO-Consultant.git
```

```bash
cd ASO-Consultant
```

```bash
./install.sh --target claude
```

Start a new session and run `/aso audit <app>`. Plain `./install.sh` still installs for Claude Code, and `CLAUDE_HOME` overrides `~/.claude`.

Claude Code namespaces plugin skills, so after a plugin install (Option A) the commands are `/claude-aso:aso audit <app>`, `/claude-aso:aso-keywords ...` and so on. After a manual install (Option B) they are `/aso audit <app>`, `/aso-keywords ...`.

### OpenAI Codex CLI

```bash
git clone https://github.com/amirakhwand/ASO-Consultant.git
```

```bash
cd ASO-Consultant
```

```bash
./install.sh --target codex
```

This installs:

- the skills into `~/.agents/skills/` (the current Codex user skill folder; set `CODEX_SKILLS_DIR` to install somewhere else, such as a repo's `.agents/skills`)
- the 11 specialists as agent role files in `~/.codex/agents/aso-*.toml` (`CODEX_HOME` overrides `~/.codex`)

Restart Codex, then type `$aso audit <app>`, or open `/skills` and pick one.

Gemini CLI also reads `~/.agents/skills/`, so after a Codex install Gemini sees these skills too (and `./uninstall.sh --target gemini` leaves that copy in place).

> **Experimental alternative.** Codex can also read this repo's Claude marketplace manifest:
> run `codex plugin marketplace add amirakhwand/ASO-Consultant`, then `codex plugin add claude-aso@claude-aso`.
> This path has not been tested end to end. It loads the skills only (Codex plugins do not load subagents), and Codex does not expand `${CLAUDE_PLUGIN_ROOT}` in skill text, so prefer `install.sh`.

### Google Gemini CLI

**Option A: extension.**

```bash
gemini extensions install https://github.com/amirakhwand/ASO-Consultant
```

The extension bundles the skills and a short `GEMINI.md` context file that tells Gemini where the plugin root is. Update it with `gemini extensions update claude-aso` and remove it with `gemini extensions uninstall claude-aso`.

The extension does not give you the specialist subagents: the bundled `agents/*.md` files use Claude Code's `tools:` format, which Gemini CLI's agent loader rejects (it may list them as load errors; the skills still work and run the specialist briefs inline). For subagents and the `/aso` command, use Option B.

**Option B: manual install** (adds the subagents and a `/aso` command):

```bash
git clone https://github.com/amirakhwand/ASO-Consultant.git
```

```bash
cd ASO-Consultant
```

```bash
./install.sh --target gemini
```

This writes the skills to `~/.gemini/skills/`, the specialists to `~/.gemini/agents/aso-*.md` (converted to Gemini's agent format), and a `/aso` command to `~/.gemini/commands/aso.toml`. `GEMINI_CLI_HOME` overrides the home folder, as it does for Gemini CLI itself.

Restart Gemini CLI (or run `/skills reload`), check `/skills list`, then run `/aso audit <app>` or ask "run an ASO audit of <app>".

### Install everywhere, update, uninstall

Run these from your clone of the repo. To install for all three platforms at once:

```bash
./install.sh --target all
```

To update, run `git pull` in your clone, then run the installer again:

```bash
git pull
```

```bash
./install.sh --target all
```

To remove everything:

```bash
./uninstall.sh --target all
```

The installer is idempotent: re-running it replaces the previous copy. The uninstaller removes only the `aso` and `aso-*` skills and agents this repo ships. Use `--target claude|codex|gemini` with either script for a single platform.

<details>
<summary>What the installer does</summary>

1. Copies each `skills/<name>/` folder into the platform's user skill folder.
2. Copies the shared `scripts/`, `references/`, `examples/` and `agents/` folders into the `aso` skill folder, so the skills can find them.
3. Replaces every `${CLAUDE_PLUGIN_ROOT}` placeholder with that absolute path. Only Claude Code plugin installs expand the placeholder by themselves.
4. Writes the specialists in each platform's format: Markdown subagents for Claude Code, TOML agent roles (`name`, `description`, `developer_instructions`) for Codex, and Markdown subagents without the Claude-only `tools:` list for Gemini.

</details>

---

## Usage

**A target** can be any mix of an App Store URL or ID, a bundle ID, a Play URL or package name, and a path to your app's repository.

| Task | Claude Code / Gemini CLI | Codex CLI |
|---|---|---|
| Full audit | `/aso audit <target>` | `$aso audit <target>` |
| Keyword research | `/aso keywords <target or seeds>` | `$aso keywords <target or seeds>` |
| Rewrite listing text | `/aso metadata <target> [ios\|android]` | `$aso metadata <target>` |
| Apply fixes in your repo | `/aso fix <repo>` | `$aso fix <repo>` |

In Claude Code each workflow is also its own slash command (`/aso-audit`, `/aso-keywords`, ...; prefixed with `claude-aso:` after a plugin install). In Codex you can mention a workflow skill directly (`$aso-audit`). In any of the three you can also just describe what you want, for example "why isn't my app ranking for habit tracker?".

---

## Skills and agents

### Skills

| Skill | Command | Purpose |
|---|---|---|
| `aso` | `/aso <command> <target>` | Hub: routes to the workflows below and to the specialists |
| `aso-audit` | `/aso audit <target>` | Full audit: fetch once, parallel specialists, verifier, optional fixes, scored report and action plan |
| `aso-keywords` | `/aso keywords <target or seeds>` | Keyword research, scoring, placement, iOS 100-byte field packing |
| `aso-metadata` | `/aso metadata <target> [ios\|android]` | Rewrite all listing text, lint it, write it into the repo |
| `aso-creatives` | `/aso creatives <target>` | Icon, screenshot and video audit, caption copy, slot-by-slot design brief, spec checks |
| `aso-reviews` | `/aso reviews <target>` | Review themes, reply drafts, review-prompt implementation |
| `aso-competitors` | `/aso competitors <target or term>` | Who ranks, why, keyword gaps, positioning white space |
| `aso-localize` | `/aso localize <target> [markets]` | Market priority, per-locale keywords, cross-localization plan |
| `aso-fix` | `/aso fix <repo>` | Apply every auto-fixable item in the codebase |
| `aso-experiments` | `/aso experiments <target>` | A/B test backlog, CPP/CSL map, LiveOps calendar, featuring draft |
| `aso-launch` | `/aso launch <repo or idea>` | Pre-launch checklist and launch-week velocity plan |
| `aso-track` | `/aso track baseline\|compare <target>` | Rank and rating snapshots, before/after measurement |
| `aso-offstore` | `/aso offstore <target>` | Landing page, structured data, deep links, AI-assistant discovery, paid/PR/social pointers |

### Specialist agents

| Agent | Scope |
|---|---|
| `aso-keyword-strategist` | Keyword universe, scoring, placement, iOS field packing, cross-locale overflow |
| `aso-ios-metadata` | App Store name, subtitle, keywords, promotional text, description, What's New, IAP and event names, policy |
| `aso-play-metadata` | Play title, short and full description, tags, policy, density, AI-surface readiness |
| `aso-competitor-intel` | Top competitors per keyword, gap analysis, positioning, creative teardown |
| `aso-creative-director` | Icon, screenshots, video, feature graphic, CPP/CSL creative, captions, specs |
| `aso-ratings-reviews` | Rating health, review themes, reply drafts, prompt code |
| `aso-localization` | Markets, per-locale keywords, cross-localization, localized assets |
| `aso-technical-quality` | Vitals, target SDK, size, crash reporting, accessibility, deep links, release cadence |
| `aso-growth-levers` | CPP/CSL plans, A/B tests, in-app events, promotional content, featuring |
| `aso-offstore` | Landing page, structured data, smart banner, AI discovery, paid/PR/social pointers |
| `aso-verifier` | Adversarial check of every proposal against policy, limits and evidence |

---

## Fixed for you vs. handed to you

| | Visibility | Conversion |
|---|---|---|
| **Fixed in your repo** | Lint-clean title, subtitle, keyword field and descriptions written into `fastlane/metadata` or EAS `store.config.json`; overflow keyword locales; deep links; Smart App Banner and JSON-LD; R8 and target SDK | Policy-compliant review prompt at success moments (and removal of sentiment gating); short display name; benefit-first release notes |
| **Precise steps for you** | Apple Ads and Play keyword data; CPP keyword assignment; custom store listings; featuring nominations; PR and creator outreach | PPO and store listing experiments (with sample sizes); screenshot and video production briefs; review replies (drafted for your approval); in-app events and promotional content calendar |

**You stay in control.** The skill edits files in your repo. It never uploads to the stores, posts review replies or resets ratings without your explicit go-ahead.

### Principles

1. **Relevance first.** Irrelevant keywords bring users who don't convert, and that hurts ranking.
2. **Visibility × conversion.** Every change is judged on both.
3. **Evidence or nothing.** No invented ranks, volumes or ratings. Every claim is labeled by source.
4. **Policy is a hard constraint.** No competitor names, no "#1/best/free" on Play, no prices on iOS, no review gating ([guardrails](references/policy-guardrails.md)).

---

## Data sources and network

The tools use public store endpoints only:

| Purpose | Hosts |
|---|---|
| Store data, search suggestions, reviews, ranks | `itunes.apple.com`, `apps.apple.com`, `play.google.com` |
| Viewing icons and screenshots | `is1-ssl.mzstatic.com` … `is5-ssl.mzstatic.com`, `play-lh.googleusercontent.com` |

- **Preflight.** An audit probes these hosts first and records any that are blocked, so scores show "not assessable" instead of guessing.
- **Offline.** Without network access, the skill works from your repo files and console exports.
- **Rate limits.** Apple answers bursts with HTTP 403 or 429. The scripts back off automatically (10, 20, 40 s; set `ASO_BACKOFF_BASE` to change the base).
- **Sources.** See [`references/data-sources.md`](references/data-sources.md) for every endpoint and its limits.

---

## Privacy

- No API keys, accounts or sign-ins.
- The scripts send only public app identifiers and generic keywords, and only to the public store endpoints above (plus your own marketing site when you ask for an off-store check).
- No telemetry. Audit output is written to local files in your working folder.

---

## Scoring

The **ASO Health Score (0–100)** is a weighted average of the categories that could be assessed:

| Category | Weight | Category | Weight |
|---|---:|---|---:|
| Keywords | 20 | Localization | 10 |
| Metadata | 15 | Quality | 10 |
| Creatives | 20 | Growth | 5 |
| Ratings | 15 | Off-store | 5 |

Grades: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 55, F < 55. See [`references/scoring-rubric.md`](references/scoring-rubric.md).

---

## Standalone tools

Every script runs on its own from a clone of this repo (or from the installed `aso` skill folder).

<details>
<summary>Show examples</summary>

Lint a listing or a fastlane metadata folder against limits and policy:

```bash
python3 scripts/metadata_lint.py fastlane/metadata --keywords "habit tracker,daily planner" --competitors "Streaks"
```

Which of the US storefront's extra languages already have a live listing (free ones can carry overflow keywords):

```bash
python3 scripts/store_fetch.py ios-locales --id 123456789 --country us
```

Build the optimal iOS keyword field, plus an overflow field for a free cross-localization locale:

```bash
python3 scripts/keywords.py pack --title "Habitly: Habit Tracker" --subtitle "Daily Routine Planner" \
    --candidates candidates.txt --category "Health & Fitness" --locales 2 --exclude-locales es-MX
```

Which target phrases can this listing rank for at all (`--ranks` marks terms the app already ranks for):

```bash
python3 scripts/keywords.py coverage --listing examples/listing.ios.good.json --targets "habit tracker,mood journal"
```

Public store data: lookup, autocomplete, ranks:

```bash
python3 scripts/store_fetch.py ios-lookup --id 123456789
```

```bash
python3 scripts/store_fetch.py ios-suggest --term "habit"
```

```bash
python3 scripts/store_fetch.py rank --platform android --app com.example.app --terms "habit tracker,routine planner"
```

Review themes, version regressions, user language, reply queue:

```bash
python3 scripts/reviews_analyze.py reviews.json
```

Asset specs (icon, screenshots, feature graphic):

```bash
python3 scripts/assets_check.py --platform android --dir fastlane/metadata/android/en-US/images
```

What's fixable in the codebase:

```bash
python3 scripts/repo_scan.py ./my-app
```

Write lint-clean proposals into fastlane metadata (diff first):

```bash
python3 scripts/metadata_apply.py --proposal proposal.json --target fastlane/metadata --dry-run
```

Marketing site: H1, Smart App Banner, JSON-LD, badge links and campaign parameters, FAQ, AASA / assetlinks:

```bash
python3 scripts/web_check.py https://example.com --json
```

Check findings files, then build the report:

```bash
python3 scripts/report.py --audit-dir my-app-aso --validate-only
```

</details>

---

## Project layout

```text
.claude-plugin/        Claude Code plugin and marketplace manifests (also read by Codex)
gemini-extension.json  Gemini CLI extension manifest
GEMINI.md              Gemini CLI context file loaded with the extension
skills/aso*/           13 skills (hub + 12 workflows)
agents/aso-*.md        11 specialist subagents, including the adversarial verifier
scripts/               standard-library Python tools
references/            distilled, sourced knowledge (what the agents read)
docs/research/         full research notes with sources and confidence labels
examples/              sample listings and fastlane folders (good and bad)
tests/                 offline unit tests
install.sh             installer for Claude Code, Codex CLI and Gemini CLI
uninstall.sh           matching uninstaller
```

---

## Development

Run the offline test suite (no network needed), which also installs into temporary home folders for all three platforms:

```bash
python3 -m unittest discover -s tests -v
```

**Accuracy and freshness.** Store rules change several times a year. The references record the date they were last checked (December 2026) and label each claim. Some Apple and Google help pages couldn't be read directly during research; facts from them are marked and should be re-checked. [`docs/research/`](docs/research) has the full notes and source URLs.

**Contributing.** See [CONTRIBUTING.md](CONTRIBUTING.md). PRs that change a store rule must cite the official source. Run the tests before opening a PR.

**Platform notes.** Install paths and formats for Codex CLI and Gemini CLI were checked against their source code and documentation in December 2026, not by running the CLIs. If a path changes, please open an issue.

---

## License and disclaimer

Released under the [MIT License](LICENSE).

This project is not affiliated with, endorsed by, or sponsored by Apple, Google, Anthropic or OpenAI. App Store, App Store Connect and iOS are trademarks of Apple Inc. Google Play, Play Console and Gemini are trademarks of Google LLC. Claude is a trademark of Anthropic. Codex is a trademark of OpenAI.

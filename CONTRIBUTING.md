# Contributing to claude-aso

Thanks for helping keep app store optimization knowledge accurate and open.

## Ground rules
- **Cite sources.** Any change to a limit, policy or ranking claim in `references/` must link the official Apple or Google page, or label the claim `[Industry]` / `[Unverified]` with its source.
- **No paid-API dependencies in core.** Core tools stay standard-library Python. Optional integrations (Apple Ads API, App Store Connect API, Play Developer API, paid ASO tools) must degrade gracefully when keys are missing.
- **Policy first.** Never add tactics that break the App Store Review Guidelines or the Google Play Developer Program Policies (see `references/policy-guardrails.md`).
- **Privacy.** Scripts only send public app identifiers and generic keywords to store endpoints.

## Development
```bash
python3 -m unittest discover -s tests -v
```
- Add a test with fixtures for every parser or lint rule (no network in tests).
- Keep `skills/*/SKILL.md` concise. Put depth in `references/`.
- When a store rule changes, update the reference file, the lint rule (`scripts/aso_common.py`, `metadata_lint.py`), the tests, and `CHANGELOG.md`.

## Reporting outdated rules
Open an issue titled `Outdated: <rule>` with the official link and the date you checked it.

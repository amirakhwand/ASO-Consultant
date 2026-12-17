# claude-aso (App Store Optimization toolkit)

This extension adds Agent Skills named `aso` and `aso-*` for iOS App Store and Google Play optimization.

- **Plugin root.** The skills refer to `${CLAUDE_PLUGIN_ROOT}`. Gemini CLI does not expand it. In this extension the plugin root is the extension folder, normally `~/.gemini/extensions/claude-aso` (two levels above each `skills/<name>/SKILL.md`). Replace the placeholder with that absolute path before running any command; never run a command that still contains `${CLAUDE_PLUGIN_ROOT}`.
- **Requirements.** The scripts need `python3` (3.8+, standard library only). No API keys.
- **Specialists.** The specialist briefs are in `<plugin root>/agents/aso-*.md`. If they are not available as subagents, read each brief and run it inline, one after another.
- **Start here.** For any App Store or Google Play optimization request, activate the `aso` skill (for example: "run an ASO audit of <store URL> <repo path>").

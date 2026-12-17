#!/usr/bin/env bash
# Manual install for Claude Code (without the plugin marketplace).
# Copies skills to ~/.claude/skills, agents to ~/.claude/agents, and shared
# scripts/references to ~/.claude/skills/aso/. Rewrites ${CLAUDE_PLUGIN_ROOT}.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_HOME:-$HOME/.claude}"
ROOT="$DEST/skills/aso"
command -v python3 >/dev/null || { echo "python3 is required"; exit 1; }
mkdir -p "$DEST/skills" "$DEST/agents" "$ROOT"
for d in "$SRC"/skills/*/; do
  name="$(basename "$d")"; mkdir -p "$DEST/skills/$name"
  cp -R "$d". "$DEST/skills/$name/"
done
cp -R "$SRC/scripts" "$SRC/references" "$SRC/examples" "$ROOT/"
cp "$SRC"/agents/*.md "$DEST/agents/"
# rewrite plugin-root placeholders to the installed location
for f in "$DEST"/skills/aso*/SKILL.md "$DEST"/agents/aso-*.md; do
  python3 - "$f" "$ROOT" <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); p.write_text(p.read_text().replace("${CLAUDE_PLUGIN_ROOT}", sys.argv[2]))
PY
done
echo "claude-aso installed to $DEST (skills: aso*, agents: aso-*). Start a new Claude Code session and run: /aso audit <app>"

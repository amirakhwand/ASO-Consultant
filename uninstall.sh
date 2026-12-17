#!/usr/bin/env bash
set -euo pipefail
DEST="${CLAUDE_HOME:-$HOME/.claude}"
rm -rf "$DEST"/skills/aso "$DEST"/skills/aso-*
rm -f "$DEST"/agents/aso-*.md
echo "claude-aso removed from $DEST"

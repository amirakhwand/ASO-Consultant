#!/usr/bin/env bash
# claude-aso installer: copies the ASO skills and specialist agents into the
# user-level folders of Claude Code, OpenAI Codex CLI and/or Google Gemini CLI.
#
#   ./install.sh                     # Claude Code (default, same as before)
#   ./install.sh --target codex      # OpenAI Codex CLI
#   ./install.sh --target gemini     # Google Gemini CLI
#   ./install.sh --target all        # all three
#
# Where files go (override with the environment variables shown):
#   claude  skills -> $CLAUDE_HOME/skills          (CLAUDE_HOME, default ~/.claude)
#           agents -> $CLAUDE_HOME/agents/aso-*.md
#   codex   skills -> $CODEX_SKILLS_DIR            (default ~/.agents/skills)
#           agents -> $CODEX_HOME/agents/aso-*.toml (CODEX_HOME, default ~/.codex)
#   gemini  skills -> $GEMINI_CLI_HOME/.gemini/skills   (GEMINI_CLI_HOME, default ~)
#           agents -> $GEMINI_CLI_HOME/.gemini/agents/aso-*.md
#           command -> $GEMINI_CLI_HOME/.gemini/commands/aso.toml  (/aso)
#
# The shared scripts/, references/, examples/ and agents/ folders are copied
# into the "aso" skill folder, and every ${CLAUDE_PLUGIN_ROOT} placeholder is
# replaced with that absolute path (only Claude Code plugin installs expand it).
# Re-running is safe: the previous copy of each file is replaced.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGETS="claude"

usage() {
  sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
  echo
  echo "Options:"
  echo "  -t, --target claude|codex|gemini|all   where to install (default: claude)"
  echo "  -h, --help                             show this help"
}

while [ $# -gt 0 ]; do
  case "$1" in
    -t|--target)
      [ $# -ge 2 ] || { echo "error: $1 needs a value" >&2; exit 2; }
      TARGETS="$2"; shift 2 ;;
    --target=*) TARGETS="${1#*=}"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$TARGETS" in
  claude|codex|gemini) ;;
  all) TARGETS="claude codex gemini" ;;
  *) echo "error: --target must be claude, codex, gemini or all (got '$TARGETS')" >&2; exit 2 ;;
esac

command -v python3 >/dev/null 2>&1 || { echo "error: python3 is required (3.8 or newer)" >&2; exit 1; }

# install_skills <skills dir>: copy every skill plus the shared folders, then
# rewrite ${CLAUDE_PLUGIN_ROOT} to the installed "aso" skill folder.
install_skills() {
  local skills="$1" root="$1/aso" d name
  mkdir -p "$skills"
  for d in "$SRC"/skills/*/; do
    name="$(basename "$d")"
    rm -rf "${skills:?}/$name"
    mkdir -p "$skills/$name"
    cp -R "$d". "$skills/$name/"
  done
  for d in scripts references examples agents; do
    rm -rf "${root:?}/$d"
    cp -R "$SRC/$d" "$root/"
  done
  find "$root" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
  python3 - "$skills" "$root" "$SRC/skills" <<'PY'
import pathlib, sys
skills, root, src = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
names = sorted(p.name for p in src.iterdir() if (p / "SKILL.md").is_file())
for name in names:
    for f in (skills / name).rglob("*.md"):
        t = f.read_text(encoding="utf-8")
        if "${CLAUDE_PLUGIN_ROOT}" in t:
            f.write_text(t.replace("${CLAUDE_PLUGIN_ROOT}", root), encoding="utf-8")
PY
}

# convert_agents <format: claude-md|gemini-md|codex-toml> <dest dir> <plugin root>
convert_agents() {
  mkdir -p "$2"
  python3 - "$1" "$2" "$3" "$SRC/agents" <<'PY'
import json, pathlib, re, sys
fmt, dest, root, src = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3], pathlib.Path(sys.argv[4])

def split(text, path):
    m = re.match(r"---\n(.*?)\n---\n?(.*)\Z", text, re.S)
    if not m:
        sys.exit(f"error: {path} has no YAML frontmatter")
    return m.group(1), m.group(2)

def field(front, key, path):
    m = re.search(r"^%s:\s*(.*)$" % key, front, re.M)
    if not m:
        sys.exit(f"error: {path} has no '{key}:' line")
    v = m.group(1).strip()
    if v.startswith('"') and v.endswith('"'):
        v = json.loads(v)
    elif v.startswith("'") and v.endswith("'"):
        v = v[1:-1].replace("''", "'")
    return v

for path in sorted(src.glob("aso-*.md")):
    text = path.read_text(encoding="utf-8").replace("${CLAUDE_PLUGIN_ROOT}", root)
    front, body = split(text, path)
    if fmt == "claude-md":
        (dest / path.name).write_text(text, encoding="utf-8")
    elif fmt == "gemini-md":
        # Gemini's agent schema is strict: `tools` must be a YAML list of Gemini
        # tool names. Drop the Claude tool list so the agent inherits all tools.
        front = "\n".join(l for l in front.splitlines() if not re.match(r"tools\s*:", l))
        (dest / path.name).write_text(f"---\n{front}\n---\n{body}", encoding="utf-8")
    elif fmt == "codex-toml":
        name, desc = field(front, "name", path), field(front, "description", path)
        if "'''" in body:
            sys.exit(f"error: {path} contains ''' and cannot be written as a TOML literal string")
        body = body.strip("\n") + "\n"
        toml = (f"# Generated by claude-aso install.sh from agents/{path.name}\n"
                f"name = {json.dumps(name)}\n"
                f"description = {json.dumps(desc, ensure_ascii=False)}\n"
                f"developer_instructions = '''\n{body}'''\n")
        (dest / (path.stem + ".toml")).write_text(toml, encoding="utf-8")
    else:
        sys.exit(f"error: unknown agent format {fmt}")
PY
}

count() { ls -1 "$1" 2>/dev/null | grep -c "$2" || true; }

install_claude() {
  local home="${CLAUDE_HOME:-$HOME/.claude}"
  install_skills "$home/skills"
  convert_agents claude-md "$home/agents" "$home/skills/aso"
  echo "[claude] skills -> $home/skills ($(count "$home/skills" '^aso') aso*)"
  echo "[claude] agents -> $home/agents ($(count "$home/agents" '^aso-.*\.md$') aso-*.md)"
  echo "[claude] next: start a new Claude Code session and run:  /aso audit <app>"
}

install_codex() {
  local skills="${CODEX_SKILLS_DIR:-$HOME/.agents/skills}" chome="${CODEX_HOME:-$HOME/.codex}"
  install_skills "$skills"
  convert_agents codex-toml "$chome/agents" "$skills/aso"
  echo "[codex]  skills -> $skills ($(count "$skills" '^aso') aso*)"
  echo "[codex]  agent roles -> $chome/agents ($(count "$chome/agents" '^aso-.*\.toml$') aso-*.toml)"
  echo "[codex]  next: restart Codex, then type:  \$aso audit <app>   (or pick it from /skills)"
}

install_gemini() {
  local ghome="${GEMINI_CLI_HOME:-$HOME}/.gemini"
  install_skills "$ghome/skills"
  convert_agents gemini-md "$ghome/agents" "$ghome/skills/aso"
  mkdir -p "$ghome/commands"
  cat > "$ghome/commands/aso.toml" <<'TOML'
# Generated by claude-aso install.sh
description = "App Store Optimization (claude-aso): /aso audit|keywords|metadata|... <target>"
prompt = """Activate the `aso` skill and run this ASO command: {{args}}"""
TOML
  echo "[gemini] skills -> $ghome/skills ($(count "$ghome/skills" '^aso') aso*)"
  echo "[gemini] agents -> $ghome/agents ($(count "$ghome/agents" '^aso-.*\.md$') aso-*.md)"
  echo "[gemini] command -> $ghome/commands/aso.toml"
  echo "[gemini] next: restart Gemini CLI (or run /skills reload), then:  /aso audit <app>"
}

for t in $TARGETS; do
  "install_$t"
done
echo "claude-aso installed. Remove it with: ./uninstall.sh --target ${TARGETS// /,}" | sed 's/claude,codex,gemini/all/'

#!/usr/bin/env bash
# Install the anki-deck skill as a personal Claude Code or Codex skill, plus its Python dependencies.
#
#   ./install.sh               # copy skill to ~/.claude/skills/anki-deck and install deps
#   ./install.sh --skip-deps   # copy the skill only
#
# Set CLAUDE_SKILLS_DIR to install somewhere other than ~/.claude/skills.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
provider=anthropic
skip_deps=false
while (( $# )); do
  case "$1" in
    --provider) provider="$2"; shift 2 ;;
    --skip-deps) skip_deps=true; shift ;;
    *) echo "Unknown option $1" >&2; exit 2 ;;
  esac
done
case "$provider" in
  anthropic) TARGET="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/anki-deck" ;;
  codex) TARGET="${CODEX_HOME:-$HOME/.codex}/skills/anki-deck" ;;
  *) echo "Choose anthropic or codex" >&2; exit 2 ;;
esac

mkdir -p "$TARGET"
cp -R "$HERE/$provider/skills/anki-deck/." "$TARGET/"
echo "Installed skill -> $TARGET"

if "$skip_deps"; then
  exit 0
fi

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python 3.9+ was not found. Install it, then rerun this script (or run the pip commands in README.md)." >&2
  exit 1
fi
echo "Installing Python dependencies with $PY ..."
"$PY" -m pip install --upgrade pymupdf chevron frozendict cached-property
# genanki's pyyaml dependency often fails to build on new Python versions and isn't needed
# here (build_deck.py stubs it), so install genanki without dependencies.
"$PY" -m pip install --upgrade --no-deps genanki
echo "Installed Python dependencies."

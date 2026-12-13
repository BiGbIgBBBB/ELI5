#!/usr/bin/env bash
# Link this repo's eli5 skill into ~/.claude/skills so Claude Code always uses
# the checked-out version. Re-run (or just `git pull`) to stay in sync.
#
#   scripts/install-skill.sh          # link and pull latest
#   scripts/install-skill.sh --no-pull
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO_DIR/skills/eli5"
DEST_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
DEST="$DEST_DIR/eli5"

if [[ "${1:-}" != "--no-pull" ]] && git -C "$REPO_DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git -C "$REPO_DIR" pull --ff-only || echo "warning: git pull failed; linking the current checkout" >&2
fi

mkdir -p "$DEST_DIR"
if [[ -L "$DEST" ]]; then
  rm "$DEST"
elif [[ -e "$DEST" ]]; then
  backup="$DEST.bak.$(date +%Y%m%d%H%M%S)"
  mv "$DEST" "$backup"
  echo "Existing copy moved to $backup"
fi
ln -s "$SRC" "$DEST"
echo "Linked $DEST -> $SRC"
echo "Restart Claude Code (or start a new session) to load the updated skill."

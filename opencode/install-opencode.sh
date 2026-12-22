#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/build"
DEST_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
MERGED_CONFIG="$BUILD_DIR/opencode.jsonc"

usage() {
  cat <<'USAGE'
Usage: install-opencode.sh [fragment ...]

Builds a merged opencode.jsonc from selected fragments, then installs it
to ~/.config/opencode (or $XDG_CONFIG_HOME/opencode).

Fragment CLI order does not matter. Permission rules are auto-classified and
compiled in a fixed order: base (wildcard *) -> allow -> ask -> deny.

Examples:
  ./install-opencode.sh main linux git gradle godot local-ai
  ./install-opencode.sh git local-ai main linux
  ./install-opencode.sh              # installs existing build/opencode.jsonc

Available fragments:
  main      - base schema + default ask rules (shell/external_directory)
  linux     - common read-only shell command allows
  git       - git allow/ask rules
  gradle    - Gradle wrapper permissions
  godot     - Godot 4 CLI permissions
  local-ai  - local Ollama model/provider/compaction settings
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

if [[ $# -gt 0 ]]; then
  "$SCRIPT_DIR/merge-configs" "$@"
fi

if [[ ! -f "$MERGED_CONFIG" ]]; then
  echo "Error: $MERGED_CONFIG not found." >&2
  echo "Run with fragment names to build it first, e.g.:" >&2
  echo "  ./install-opencode.sh main linux git gradle godot local-ai" >&2
  exit 1
fi

mkdir -p "$DEST_DIR"

# Back up existing managed/conflicting files before copying.
for name in opencode.json opencode.jsonc AGENTS.md; do
  if [[ -f "$DEST_DIR/$name" ]]; then
    cp "$DEST_DIR/$name" "$DEST_DIR/$name.bak"
    echo "Backed up $DEST_DIR/$name -> $DEST_DIR/$name.bak"
  fi
done

# Avoid json/jsonc config name conflicts.
if [[ -f "$DEST_DIR/opencode.json" ]]; then
  rm -f "$DEST_DIR/opencode.json"
  echo "Removed conflicting $DEST_DIR/opencode.json (backup kept at .bak)"
fi

cp "$MERGED_CONFIG" "$DEST_DIR/opencode.jsonc"
cp "$SCRIPT_DIR/AGENTS.md" "$DEST_DIR/AGENTS.md"

echo "Installed OpenCode config to $DEST_DIR"
echo "  - $DEST_DIR/opencode.jsonc"
echo "  - $DEST_DIR/AGENTS.md"

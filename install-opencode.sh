#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$SCRIPT_DIR/opencode"
DEST_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"

mkdir -p "$DEST_DIR"

# Back up existing managed/conflicting files before copying.
for name in opencode.json opencode.jsonc AGENTS.md; do
  if [ -f "$DEST_DIR/$name" ]; then
    cp "$DEST_DIR/$name" "$DEST_DIR/$name.bak"
    echo "Backed up $DEST_DIR/$name -> $DEST_DIR/$name.bak"
  fi
done

# Avoid json/jsonc config name conflicts.
if [ -f "$SRC_DIR/opencode.jsonc" ] && [ -f "$DEST_DIR/opencode.json" ]; then
  rm -f "$DEST_DIR/opencode.json"
  echo "Removed conflicting $DEST_DIR/opencode.json (backup kept at .bak)"
fi
if [ -f "$SRC_DIR/opencode.json" ] && [ -f "$DEST_DIR/opencode.jsonc" ]; then
  rm -f "$DEST_DIR/opencode.jsonc"
  echo "Removed conflicting $DEST_DIR/opencode.jsonc (backup kept at .bak)"
fi

cp -R "$SRC_DIR"/. "$DEST_DIR"/

echo "Copied OpenCode config from $SRC_DIR to $DEST_DIR"

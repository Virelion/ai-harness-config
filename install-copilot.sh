#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$SCRIPT_DIR/copilot"
DEST_DIR="$HOME/.copilot"

mkdir -p "$DEST_DIR"

for name in config.json copilot-instructions.md permissions-config.json providers.json settings.json; do
  if [ -f "$DEST_DIR/$name" ]; then
    cp "$DEST_DIR/$name" "$DEST_DIR/$name.bak"
    echo "Backed up $DEST_DIR/$name -> $DEST_DIR/$name.bak"
  fi
done

cp -R "$SRC_DIR"/. "$DEST_DIR"/

echo "Copied Copilot config from $SRC_DIR to $DEST_DIR"

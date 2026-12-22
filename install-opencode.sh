#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'USAGE'
Usage: install-opencode.sh [fragment ...]

Builds opencode config from selected fragments and installs it.

Fragment CLI order does not matter (permissions are auto-classified:
base/wildcard -> allow -> ask -> deny).

Examples:
  ./install-opencode.sh main linux git gradle godot local-ai
  ./install-opencode.sh git local-ai main linux

If no fragments are provided, installs the previously built
opencode/build/opencode.jsonc (if present).
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

exec "$SCRIPT_DIR/opencode/install-opencode.sh" "$@"

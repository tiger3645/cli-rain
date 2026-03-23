#!/usr/bin/env bash
# Install helper for cli-rain
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT="$SCRIPT_DIR/rain.py"

TARGET_DIR="$HOME/bin"

echo "Installing rain to a directory in your PATH..."

mkdir -p "$TARGET_DIR"
ln -sf "$SCRIPT" "$TARGET_DIR/rain"

if command -v chmod >/dev/null 2>&1; then
  chmod +x "$SCRIPT" || true
fi

echo "Installed: $TARGET_DIR/rain"

case ":$PATH:" in
  *":$TARGET_DIR:")
    echo "$TARGET_DIR is already in your PATH"
    ;;
  *)
    echo "Add this to your shell profile to use 'rain' from anywhere:"
    echo "  export PATH=\"\$PATH:$TARGET_DIR\""
    ;;
esac

echo "Run 'rain' to start the effect. Press any key to stop."

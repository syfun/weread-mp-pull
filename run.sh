#!/bin/bash
set -euo pipefail

MITMDUMP_LOG=$(mktemp)
trap 'rm -f "$MITMDUMP_LOG"' EXIT

# Trap to ensure proxy and app are cleaned up on exit (e.g., Ctrl+C)
cleanup() {
    echo ""
    echo "Cleaning up: turning off system proxy and quitting WeChat Read..."
    uv run sys_proxy.py off 2>/dev/null || true
    osascript -e 'quit app "微信读书"' 2>/dev/null || true
}
trap cleanup EXIT

echo "=== Step 1: Turning on system proxy ==="
uv run sys_proxy.py on

echo ""
echo "=== Step 2: Starting mitmdump and opening WeChat Read ==="
echo "Waiting for skey capture..."
mitmdump -s weread_skey.py -p 8080 2>&1 | tee "$MITMDUMP_LOG" &
MITMDUMP_PID=$!

# Give mitmdump a moment to start
sleep 1

# Open WeChat Read app
echo "Opening WeChat Read app..."
open -a "微信读书"

# Wait for mitmdump to finish (it will exit when skey is captured)
wait $MITMDUMP_PID

# Extract skey from mitmdump output
export WEREAD_SKEY=$(grep '__WEREAD_SKEY__=' "$MITMDUMP_LOG" | head -1 | cut -d= -f2-)
if [ -z "$WEREAD_SKEY" ]; then
    echo "ERROR: Failed to capture skey" >&2
    exit 1
fi
echo "Captured skey: ${WEREAD_SKEY:0:8}..."

# Quit WeChat Read app (wait 2s first to let request complete)
sleep 2
echo "Closing WeChat Read app..."
osascript -e 'quit app "微信读书"'

echo ""
echo "=== Step 3: Turning off system proxy ==="
uv run sys_proxy.py off

echo ""
echo "=== Step 4: Running main.py ==="
uv run main.py

echo ""
echo "=== Done ==="

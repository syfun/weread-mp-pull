#!/bin/bash
set -euo pipefail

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
mitmdump -s weread_skey.py -p 8080 &
MITMDUMP_PID=$!

# Give mitmdump a moment to start
sleep 1

# Open WeChat Read app
echo "Opening WeChat Read app..."
open -a "微信读书"

# Wait for mitmdump to finish (it will exit when skey is captured)
wait $MITMDUMP_PID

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

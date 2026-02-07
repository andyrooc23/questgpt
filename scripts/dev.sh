#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

( cd "$ROOT_DIR/backend" && ./run_dev.sh ) &
BACK_PID=$!

( cd "$ROOT_DIR/frontend" && ./run_dev.sh ) &
FRONT_PID=$!

trap 'kill $BACK_PID $FRONT_PID' EXIT

echo "Backend running on http://localhost:8000"
echo "Frontend running on http://localhost:3000"

echo "Press Ctrl+C to stop."
wait

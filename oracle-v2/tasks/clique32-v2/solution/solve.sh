#!/usr/bin/env bash
set -euo pipefail
APP_DIR="${APP_DIR:-/app}"
SOLUTION_DIR="${SOLUTION_DIR:-/solution}"
python3 -I "$SOLUTION_DIR/solve.py" --instance "$APP_DIR/data/instance.json" --output "$APP_DIR/answer.json"

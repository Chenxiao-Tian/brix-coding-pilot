#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
logs="${2:-/logs/verifier}"
mkdir -p "$logs"
rm -f "$logs/reward.txt"
if python3 -E -s -B "$(dirname "$0")/check.py" "${1:-/app/output/result.json}" >"$logs/diagnostics.json";then
  echo 1 > "$logs/reward.txt"
else
  code=$?
  if [ "$code" = 1 ] && grep -q '"reward": 0' "$logs/diagnostics.json";then
    echo 0 > "$logs/reward.txt"
  else
    echo "Checker infrastructure failure" >&2
    exit 2
  fi
fi
cat "$logs/diagnostics.json"

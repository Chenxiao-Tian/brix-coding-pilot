#!/bin/sh
# Second verifier: enumerate every unordered matrix pair.
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
"${CXX:-g++}" -std=c++17 -O3 -march=native qa/audit.cpp -o "$out/independent"
"$out/independent" public/planes.txt "${1:-answer.txt}"

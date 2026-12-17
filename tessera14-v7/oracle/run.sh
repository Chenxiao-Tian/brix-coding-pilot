#!/bin/sh
# Reproduce the construction using only the public input and the solver.
# When output directory is omitted, use a fresh temporary directory.
set -eu
cd "$(dirname "$0")"
out=${1:-$(mktemp -d)}
mkdir -p "$out"
CXX=${CXX:-g++}
"$CXX" -std=c++17 -O3 -march=native reference/solve.cpp -o "$out/solve"
"$CXX" -std=c++17 -O3 -march=native public/check.cpp -o "$out/check"
"$out/solve" < public/planes.txt > "$out/answer.txt"
"$out/check" public/planes.txt "$out/answer.txt"
printf 'Saved %s/answer.txt\n' "$out"

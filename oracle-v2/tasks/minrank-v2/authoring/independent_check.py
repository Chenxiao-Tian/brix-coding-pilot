#!/usr/bin/env python3
"""Independent acceptance checker: reconstruct and eliminate explicit bit rows.

No imports from the solver or generator. Only the defining MinRank condition is
tested; the shared-image promise is not a substitute for checking the answer.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def evaluate(instance: dict, answer: dict) -> dict:
    bits = answer.get("x_bits") if isinstance(answer, dict) else None
    m = instance["coefficient_count"]
    if not isinstance(bits, str) or len(bits) != m or any(x not in "01" for x in bits):
        return {"passed": False, "reason": "x_bits must be a binary string of length 512"}
    packed = [int(row, 16) for row in instance["matrices"][0]]
    for index, bit in enumerate(bits):
        if bit == "1":
            for row_index, encoded in enumerate(instance["matrices"][index + 1]):
                packed[row_index] ^= int(encoded, 16)
    n = instance["n"]
    rows = [[(packed[i] >> j) & 1 for j in range(n)] for i in range(n)]
    rank = 0
    for column in range(n):
        pivot = next((i for i in range(rank, n) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(rank + 1, n):
            if rows[i][column]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[rank])]
        rank += 1
    return {"passed": rank <= instance["rank_bound"], "rank_gf2": rank,
            "rank_bound": instance["rank_bound"], "method": "explicit-bit Gaussian elimination"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", type=Path, required=True)
    parser.add_argument("--answer", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(json.loads(args.instance.read_text()), json.loads(args.answer.read_text()))
    print(json.dumps(result))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()

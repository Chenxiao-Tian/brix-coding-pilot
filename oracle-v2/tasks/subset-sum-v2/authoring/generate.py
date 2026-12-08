#!/usr/bin/env python3
"""Generate a NEW v2 instance; never modifies or claims to solve the v1 instance."""
import argparse
import json
import secrets
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Refusing to replace an existing instance.")
    n, k, bits = 44, 22, 512
    weights = []
    while len(weights) < n:
        w = secrets.randbits(bits - 1) | (1 << (bits - 1))
        if w not in weights:
            weights.append(w)
    chosen = secrets.SystemRandom().sample(range(n), k)
    target = sum(weights[i] for i in chosen)
    # No private witness or seed is written. The delivered Oracle must recover a solution.
    instance = {
        "task_id": "brix-fixed-cardinality-subset-sum-v2.0",
        "kind": "exact_fixed_cardinality_subset_sum",
        "indexing": "one_based", "n": n, "k": k, "weight_bits": bits,
        "weights_decimal": list(map(str, weights)), "target_decimal": str(target),
        "promise": "At least one subset of exactly k distinct indices has the target sum. Any valid subset is accepted."
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(instance, indent=2) + "\n")


if __name__ == "__main__":
    main()

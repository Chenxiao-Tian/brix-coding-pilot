#!/usr/bin/env python3
"""Construct a new public structured-MinRank instance, retaining no witness.

Author-only provenance code. This is not used or read by the reference solver.
The frozen instance itself, not a hidden random seed, is the reproducibility unit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
from datetime import datetime, timezone
from pathlib import Path

N, M, R = 128, 512, 64


def binary_rank(rows):
    pivots = [0] * N
    rank = 0
    for value in rows:
        while value:
            index = value.bit_length() - 1
            if pivots[index]:
                value ^= pivots[index]
            else:
                pivots[index] = value
                rank += 1
                break
    return rank


def sample_full_rank(height, width):
    while True:
        rows = [secrets.randbits(width) for _ in range(height)]
        if binary_rank(rows) == min(height, width):
            return rows


def multiply(left, right):
    product = []
    for selector in left:
        row = 0
        for index, value in enumerate(right):
            if (selector >> index) & 1:
                row ^= value
        product.append(row)
    return product


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--provenance", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.provenance.exists():
        raise SystemExit("Refusing to overwrite an existing frozen instance or provenance")
    change_of_basis = sample_full_rank(N, N)
    common_image_injection = [row & ((1 << R) - 1) for row in change_of_basis]
    complement_injection = [row >> R for row in change_of_basis]
    fixed_row_space = sample_full_rank(R, N)
    base = multiply(complement_injection, fixed_row_space)
    coefficient_matrices = [
        multiply(common_image_injection, [secrets.randbits(N) for _ in range(R)])
        for _ in range(M)
    ]
    # This vector is a construction tool only. It is never written or supplied
    # to the solver; the solver independently derives coefficients from matrices.
    while True:
        construction_mask = secrets.randbits(M)
        constant = list(base)
        for index, matrix in enumerate(coefficient_matrices):
            if (construction_mask >> index) & 1:
                constant = [a ^ b for a, b in zip(constant, matrix)]
        if binary_rank(constant) == N:
            break
    raw = {
        "task_id": "brix-structured-affine-minrank-128-v2.0",
        "field": "GF(2)",
        "n": N,
        "coefficient_count": M,
        "rank_bound": R,
        "shared_image_dimension": N - R,
        "fixed_quotient_rank": R,
        "matrix_order": "matrices[0]=M0; matrices[i]=Mi for i=1,...,512",
        "row_encoding": "128 row strings per matrix; each string is 32 hexadecimal digits; integer bit j is column j (0-based)",
        "coefficient_encoding": "x_bits[i] is the coefficient of matrices[i+1], for i=0,...,511",
        "structural_promise": "The sum of images of M1,...,M512 is a 64-dimensional space W. For the quotient map q: GF(2)^128 -> GF(2)^128/W, rank(q M0)=64. At least one valid coefficient vector exists. No basis of W, kernel basis, random seed, or answer vector is supplied.",
        "matrices": [[f"{row:032x}" for row in matrix]
                     for matrix in [constant] + coefficient_matrices],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(raw, indent=2) + "\n")
    provenance = {
        "task_id": raw["task_id"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "instance_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
        "construction": "Choose complementary random injections L,Z and a full-row-rank F. Let Mi=L Di for independent random Di; set M0=ZF+sum(ci Mi). The ci are discarded, not saved. A public-input linear algebra solver is used for validation.",
        "randomness": "Python secrets using operating-system randomness; no seed retained",
        "retained_private_witness": False,
        "constant_rank_gf2": binary_rank(constant),
        "base_rank_gf2": binary_rank(base),
        "same_instance_as_v1": False,
        "v1_model_results_apply": False,
    }
    args.provenance.parent.mkdir(parents=True, exist_ok=True)
    args.provenance.write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps(provenance))


if __name__ == "__main__":
    main()

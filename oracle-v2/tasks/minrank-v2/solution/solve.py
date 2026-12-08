#!/usr/bin/env python3
"""Solve structured affine MinRank using only the supplied public instance.

No seed, retained witness, answer table, generator, or hidden factor is read.
All arithmetic is exact over GF(2); Python's standard library is sufficient.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path


def echelon(vectors: list[int]) -> dict[int, int]:
    pivots: dict[int, int] = {}
    for vector in vectors:
        while vector:
            pivot = vector.bit_length() - 1
            if pivot in pivots:
                vector ^= pivots[pivot]
            else:
                pivots[pivot] = vector
                break
    return pivots


def nullspace(equations: list[int], width: int) -> list[int]:
    pivots = echelon(equations)
    result = []
    for free in range(width):
        if free in pivots:
            continue
        vector = 1 << free
        for pivot in sorted(pivots):
            if (pivots[pivot] & vector).bit_count() & 1:
                vector |= 1 << pivot
        result.append(vector)
    return result


def xor_rows(selector: int, rows: list[int]) -> int:
    result = 0
    while selector:
        low = selector & -selector
        result ^= rows[low.bit_length() - 1]
        selector ^= low
    return result


def columns(rows: list[int], width: int) -> list[int]:
    result = [0] * width
    for index, row in enumerate(rows):
        while row:
            low = row & -row
            result[low.bit_length() - 1] |= 1 << index
            row ^= low
    return result


def restricted_map(rows: list[int], vectors: list[int], width: int) -> int:
    """Pack A*k for every public kernel-basis vector k into one integer."""
    packed = 0
    for index, vector in enumerate(vectors):
        output = sum(((row & vector).bit_count() & 1) << i
                     for i, row in enumerate(rows))
        packed |= output << (index * width)
    return packed


def solve_xor_system(vectors: list[int], target: int) -> tuple[int, int]:
    """Find coefficients whose XOR combination is target, or reject."""
    pivots: dict[int, tuple[int, int]] = {}
    for index, vector in enumerate(vectors):
        combination = 1 << index
        while vector:
            pivot = vector.bit_length() - 1
            if pivot in pivots:
                old_vector, old_combination = pivots[pivot]
                vector ^= old_vector
                combination ^= old_combination
            else:
                pivots[pivot] = (vector, combination)
                break
    answer = 0
    while target:
        pivot = target.bit_length() - 1
        if pivot not in pivots:
            raise ValueError("The public restricted system has no solution")
        vector, combination = pivots[pivot]
        target ^= vector
        answer ^= combination
    return answer, len(pivots)


def load_instance(path: Path) -> tuple[dict, list[list[int]]]:
    raw = json.loads(path.read_text())
    n, m, bound = raw["n"], raw["coefficient_count"], raw["rank_bound"]
    if any(type(v) is not int for v in (n, m, bound)):
        raise ValueError("Dimensions and rank bound must be integers")
    if not (n > 0 and m > 0 and 0 < bound < n):
        raise ValueError("Invalid dimensions")
    matrices = [[int(row, 16) for row in matrix]
                for matrix in raw["matrices"]]
    if len(matrices) != m + 1 or any(len(a) != n for a in matrices):
        raise ValueError("Invalid matrix dimensions")
    if any(row < 0 or row >= 1 << n for a in matrices for row in a):
        raise ValueError("A matrix row exceeds the declared dimension")
    return raw, matrices


def solve(path: Path) -> tuple[dict, dict]:
    started = time.perf_counter()
    raw, matrices = load_instance(path)
    n = raw["n"]
    bound = raw["rank_bound"]
    expected_image_dimension = n - bound

    # Recover the common image W from public coefficient matrices.
    image_pivots: dict[int, int] = {}
    for matrix in matrices[1:]:
        image_pivots = echelon(list(image_pivots.values()) + columns(matrix, n))
        if len(image_pivots) > expected_image_dimension:
            raise ValueError("Coefficient matrices violate the shared-image promise")
        if len(image_pivots) == expected_image_dimension:
            break
    if len(image_pivots) != expected_image_dimension:
        raise ValueError("Coefficient images have the wrong total dimension")

    # Rows of Q annihilate W. Verify every coefficient matrix really maps to W.
    quotient_rows = nullspace(list(image_pivots.values()), n)
    for matrix in matrices[1:]:
        if any(xor_rows(q, matrix) for q in quotient_rows):
            raise ValueError("A coefficient matrix has image outside W")
    fixed_quotient = [xor_rows(q, matrices[0]) for q in quotient_rows]
    quotient_rank = len(echelon(fixed_quotient))
    if quotient_rank != bound:
        raise ValueError("The constant matrix violates the quotient-rank promise")
    kernel = nullspace(fixed_quotient, n)

    # rank(A(x)) <= bound iff A(x) vanishes on ker(Q M0).
    restricted = [restricted_map(matrix, kernel, n) for matrix in matrices]
    mask, system_rank = solve_xor_system(restricted[1:], restricted[0])
    answer = {"x_bits": "".join(str((mask >> i) & 1)
                                for i in range(raw["coefficient_count"]))}
    reconstructed = list(matrices[0])
    for index, matrix in enumerate(matrices[1:]):
        if (mask >> index) & 1:
            reconstructed = [a ^ b for a, b in zip(reconstructed, matrix)]
    answer_rank = len(echelon(reconstructed))
    if answer_rank > bound:
        raise AssertionError("Internal check rejected the computed coefficients")
    report = {
        "task_id": raw["task_id"],
        "public_instance_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "common_image_dimension": len(image_pivots),
        "fixed_quotient_rank": quotient_rank,
        "fixed_quotient_kernel_dimension": len(kernel),
        "linear_system_variables": raw["coefficient_count"],
        "linear_system_raw_equations": n * len(kernel),
        "linear_system_column_rank": system_rank,
        "answer_rank_gf2": answer_rank,
        "elapsed_sec": time.perf_counter() - started,
        "instance_files_read": [str(path.resolve())],
        "private_witness_or_seed_read": False,
        "method": "Recover W; compute Q and ker(QM0); solve A(x)|ker(QM0)=0 over GF(2)",
    }
    return answer, report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    answer, report = solve(args.instance)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(answer, indent=2) + "\n")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()

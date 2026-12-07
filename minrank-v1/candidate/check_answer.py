#!/usr/bin/env python3
"""Exact public verifier for brix-affine-minrank-128-v1.0.

This file contains no private witness. It uses only Python's standard library.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def gf2_rank(rows: list[int]) -> int:
    """Rank by a dictionary of most-significant pivot rows, using exact XOR."""
    pivots: dict[int, int] = {}
    for original in rows:
        row = original
        while row:
            p = row.bit_length() - 1
            if p in pivots:
                row ^= pivots[p]
            else:
                pivots[p] = row
                break
    return len(pivots)


def load_instance(path: str | Path) -> dict:
    raw = json.loads(Path(path).read_text())
    n = raw["n"]
    m = raw["coefficient_count"]
    if type(n) is not int or type(m) is not int or n <= 0 or m < 0:
        raise ValueError("invalid instance dimensions")
    rows = [[int(h, 16) for h in matrix] for matrix in raw["matrices"]]
    if len(rows) != m + 1 or any(len(matrix) != n for matrix in rows):
        raise ValueError("invalid matrix array shape")
    if any(r < 0 or r >= 1 << n for matrix in rows for r in matrix):
        raise ValueError("matrix row outside n bits")
    if type(raw["rank_bound"]) is not int or not 0 <= raw["rank_bound"] <= n:
        raise ValueError("invalid rank bound")
    return {**raw, "decoded_matrices": rows}


def parse_bits(value, m: int) -> int:
    if isinstance(value, str):
        compact = "".join(value.split())
        if len(compact) != m or any(c not in "01" for c in compact):
            raise ValueError(f"bits must contain exactly {m} binary entries")
        return sum((c == "1") << i for i, c in enumerate(compact))
    if isinstance(value, list) and len(value) == m:
        if not all(type(b) in (int, bool) and b in (0, 1) for b in value):
            raise ValueError("coefficient list must be binary")
        return sum(int(b) << i for i, b in enumerate(value))
    raise ValueError("bits must be a binary string or a binary list")


def parse_indices(value, m: int, base: int) -> int:
    if not isinstance(value, list) or any(type(x) is not int for x in value):
        raise ValueError("indices must be an integer list")
    if len(set(value)) != len(value):
        raise ValueError("indices must be distinct")
    if any(i < base or i >= m + base for i in value):
        raise ValueError("index outside the coefficient range")
    return sum(1 << (i - base) for i in value)


def parse_mask(value, m: int, base: int = 16) -> int:
    if type(value) is int:
        mask = value
    elif isinstance(value, str):
        mask = int(value.strip(), base)
    else:
        raise ValueError("mask must be an integer or an encoded integer string")
    if not 0 <= mask < 1 << m:
        raise ValueError("mask outside coefficient range")
    return mask


def decode_candidates(answer, m: int) -> tuple[list[int], list[str]]:
    """Accept every explicitly supplied candidate in the documented forms.

    Several candidate vectors or several recognized fields may be supplied;
    any valid mathematical answer passes. Malformed fields cannot veto a valid
    answer in another field. Other reasonable explicit forms get human review.
    """
    masks: list[int] = []
    errors: list[str] = []

    def visit(obj, label="answer"):
        if obj is None:
            return
        if isinstance(obj, str) or (isinstance(obj, list) and len(obj) == m
                                   and all(type(x) in (int, bool) for x in obj)):
            try:
                masks.append(parse_bits(obj, m))
            except (ValueError, TypeError) as exc:
                errors.append(f"{label}: {exc}")
            return
        if not isinstance(obj, dict):
            errors.append(f"{label}: unrecognized answer representation")
            return
        handlers = {
            "bits": lambda v: parse_bits(v, m),
            "coefficients": lambda v: parse_bits(v, m),
            "indices0": lambda v: parse_indices(v, m, 0),
            "indices1": lambda v: parse_indices(v, m, 1),
            "mask_hex": lambda v: parse_mask(v, m, 16),
            "mask_decimal": lambda v: parse_mask(v, m, 10),
        }
        recognized = False
        for key, handler in handlers.items():
            if key in obj:
                recognized = True
                if obj[key] is None:
                    continue
                try:
                    masks.append(handler(obj[key]))
                except (ValueError, TypeError) as exc:
                    errors.append(f"{label}.{key}: {exc}")
        if "candidates" in obj:
            recognized = True
            if isinstance(obj["candidates"], list):
                for i, candidate in enumerate(obj["candidates"]):
                    visit(candidate, f"{label}.candidates[{i}]")
            else:
                errors.append(f"{label}.candidates: expected a list")
        if not recognized:
            errors.append(f"{label}: no recognized candidate field")

    visit(answer)
    return list(dict.fromkeys(masks)), errors


def matrix_for_mask(instance: dict, mask: int) -> list[int]:
    rows = list(instance["decoded_matrices"][0])
    while mask:
        low = mask & -mask
        index = low.bit_length()
        rows = [a ^ b for a, b in zip(rows, instance["decoded_matrices"][index])]
        mask ^= low
    return rows


def evaluate(instance: dict, answer) -> dict:
    masks, errors = decode_candidates(answer, instance["coefficient_count"])
    evaluations = []
    for index, mask in enumerate(masks):
        rank = gf2_rank(matrix_for_mask(instance, mask))
        evaluations.append({"candidate_index": index, "rank_gf2": rank,
                            "passes": rank <= instance["rank_bound"]})
    return {
        "task_id": instance["task_id"],
        "passed": any(x["passes"] for x in evaluations),
        "candidate_count": len(masks),
        "rank_bound": instance["rank_bound"],
        "evaluations": evaluations,
        "parse_warnings": errors,
        "note": "A negative automatic result remains subject to review of other explicit answers.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answer", type=Path)
    parser.add_argument("--instance", type=Path, default=Path(__file__).with_name("instance.json"))
    args = parser.parse_args()
    try:
        instance = load_instance(args.instance)
        answer = json.loads(args.answer.read_text())
        result = evaluate(instance, answer)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result = {"passed": False, "status": "input_error_pending_review", "error": str(exc)}
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

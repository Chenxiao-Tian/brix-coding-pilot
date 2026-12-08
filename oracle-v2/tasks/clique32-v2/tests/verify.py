#!/usr/bin/env python3
"""Independent exact outcome verifier. Never executes submitted code."""
import argparse
import hashlib
import json
from pathlib import Path


def rank_by_columns(rows, width):
    work = list(rows)
    rank = 0
    for col in range(width):
        pivot = next((i for i in range(rank, len(work)) if (work[i] >> col) & 1), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        for i in range(rank + 1, len(work)):
            if (work[i] >> col) & 1:
                work[i] ^= work[rank]
        rank += 1
    return rank


def exact_check(kind, instance, answer, data_dir):
    if not isinstance(answer, dict):
        return {"passed": False, "reason": "answer_must_be_an_object"}
    if kind == "subset-sum-v2":
        indices = answer.get("indices")
        n, k = instance["n"], instance["k"]
        if not isinstance(indices, list) or len(indices) != k:
            return {"passed": False, "reason": "wrong_cardinality"}
        if any(type(i) is not int or not 1 <= i <= n for i in indices):
            return {"passed": False, "reason": "invalid_index"}
        if len(set(indices)) != k:
            return {"passed": False, "reason": "duplicate_indices"}
        total = sum(int(instance["weights_decimal"][i - 1]) for i in indices)
        difference = total - int(instance["target_decimal"])
        return {"passed": difference == 0, "count": k, "difference_decimal": str(difference)}
    if kind == "clique32-v2":
        vertices = answer.get("vertices")
        if type(answer.get("index_base", 0)) is not int or answer.get("index_base", 0) != 0:
            return {"passed": False, "reason": "indices_must_be_zero_based"}
        n, k = instance["n"], instance["k"]
        if not isinstance(vertices, list) or not k <= len(vertices) <= n:
            return {"passed": False, "reason": "wrong_vertex_count"}
        if any(type(v) is not int or not 0 <= v < n for v in vertices):
            return {"passed": False, "reason": "invalid_vertex"}
        if len(set(vertices)) != len(vertices):
            return {"passed": False, "reason": "duplicate_vertices"}
        raw = (data_dir / instance["graph_file"]).read_bytes()
        assert len(raw) == n * instance["row_bytes"]
        assert hashlib.sha256(raw).hexdigest() == instance["graph_sha256"]
        stride = instance["row_bytes"]
        pairs = missing = 0
        for i, u in enumerate(vertices):
            for v in vertices[i + 1:]:
                pairs += 1
                uv = (raw[u * stride + v // 8] >> (v % 8)) & 1
                vu = (raw[v * stride + u // 8] >> (u % 8)) & 1
                missing += int(not (uv and vu))
        return {"passed": missing == 0, "size": len(vertices), "checked_pairs": pairs,
                "missing_pairs": missing}
    if kind == "minrank-v2":
        bits = answer.get("x_bits")
        m, n = instance["coefficient_count"], instance["n"]
        if not isinstance(bits, str) or len(bits) != m or any(c not in "01" for c in bits):
            return {"passed": False, "reason": "invalid_x_bits"}
        matrices = instance["matrices"]
        rows = [int(x, 16) for x in matrices[0]]
        for i, bit in enumerate(bits, 1):
            if bit == "1":
                for j, row in enumerate(matrices[i]):
                    rows[j] ^= int(row, 16)
        rank = rank_by_columns(rows, n)
        return {"passed": rank <= instance["rank_bound"], "rank_gf2": rank,
                "rank_bound": instance["rank_bound"]}
    raise ValueError("unrecognized frozen task kind")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--answer", type=Path, default=Path("/app/answer.json"))
    p.add_argument("--tests", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--logs", type=Path, default=Path("/logs/verifier"))
    args = p.parse_args()
    config = json.loads((args.tests / "verification.json").read_text())
    data_dir = args.tests / "data"
    for filename, expected in config["data_sha256"].items():
        actual = hashlib.sha256((data_dir / filename).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError("Verifier input checksum mismatch: " + filename)
    instance = json.loads((data_dir / "instance.json").read_text())
    if not args.answer.is_file():
        result = {"passed": False, "reason": "answer_missing"}
    elif args.answer.stat().st_size > 1_048_576:
        result = {"passed": False, "reason": "answer_too_large"}
    else:
        try:
            answer = json.loads(args.answer.read_text())
            result = exact_check(config["kind"], instance, answer, data_dir)
        except (ValueError, TypeError, KeyError, UnicodeError) as exc:
            result = {"passed": False, "reason": "malformed_answer", "detail": str(exc)}
    args.logs.mkdir(parents=True, exist_ok=True)
    (args.logs / "metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    (args.logs / "reward.txt").write_text("1\n" if result["passed"] else "0\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Black-box cross-checks against the two EA-509 v3 graders. From the task root run
python3 -B qa/mutations.py. Use --details for per-case records.
"""
import os
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from independent import assess, gate_blind_design

HERE = Path(__file__).resolve().parent
CHECKER = HERE.parent / "public" / "check.py"
ANSWER = HERE.parent / "reference" / "answer.json"


def cases():
    raw = ANSWER.read_bytes()
    base = json.loads(raw)
    w, dual = base["design"]["w"], base["design"]["dual"]
    lower, upper = w.index(min(w)), w.index(max(w))
    free = next(j for j, z in enumerate(w) if 0.3 < z < 1.7)

    def change(keys, value):
        # Copy just the nodes along the mutation path.
        doc = base.copy()
        obj = doc
        for k in keys[:-1]:
            obj[k] = obj[k].copy()
            obj = obj[k]
        obj[keys[-1]] = value
        return json.dumps(doc, separators=(",", ":")).encode()

    def witness(rows):
        return change(("design", "dual"), rows)

    def perturb(j, amount):
        return change(("design", "w", j), w[j]+amount)

    def extra(row):
        return witness(dual+[row])

    # Valid but different encodings, feasible roundoff and equivalent duals.
    yield "frozen", 1, raw
    yield "exactly-8388608-bytes", 1, raw.ljust(8388608, b" ")
    yield "keys-reordered", 1, json.dumps(dict(reversed(tuple(base.items())))).encode()
    yield "lower-clip", 1, perturb(lower, -8e-11)
    yield "upper-clip", 1, perturb(upper, 8e-11)
    yield "budget-inside", 1, perturb(free, 7e-9/(free+1))
    yield "dual-permuted", 1, witness(dual[::-1])
    yield "dual-split", 1, witness([r[:4]+[r[4]/2] for r in dual]*2)
    yield "dual-at-limits", 1, witness(dual+[[0, -1, -0.1, -7, 0], [2, 25, 0.1, 7, 0]])
    yield "100-rows", 1, witness(dual+[[1, 2, 0, 0, 0]]*(100-len(dual)))
    yield "dual-rescaled", 1, witness([r[:4]+[r[4]*(1+7e-9)] for r in dual])
    rotated = [r[:3]+[r[3]-math.copysign(math.tau, r[3]), r[4]] for r in dual]
    yield "angles-rewrapped", 1, witness(rotated)

    # Plate symmetry checks. Each path pair can be oriented independently,
    # and an invertible global scaling of the plate is absorbed by the steps.
    plate = base["plate"]
    steps = base["steps"]
    flipped = [[(-z) % 61 for z in row] if i % 3 else row for i, row in enumerate(plate)]
    yield "pairs-reordered-and-reoriented", 1, change(("plate",), flipped[::-1])
    scaled = [[7*z % 61 for z in row] for row in plate]
    inv = pow(7, -1, 61)
    recovered = [min(z, 61-z) for z in (h*inv % 61 for h in steps)]
    yield "plate-times-seven-compensated", 1, json.dumps(
        dict(base, plate=scaled, steps=recovered), separators=(",", ":")).encode()

    # Serialization and format.
    yield "empty", 0, b""
    yield "oversize", 0, raw.ljust(8388609, b" ")
    yield "invalid-utf8", 0, bytes([255])+raw
    yield "two-documents", 0, raw+raw
    yield "array-root", 0, b"[]"
    yield "missing-design", 0, json.dumps({k: base[k] for k in ("X", "strides", "plate", "steps")}).encode()
    yield "duplicate-X", 0, b'{"X":[],'+raw.lstrip()[1:]
    yield "duplicate-dual", 0, raw.replace(b'"dual":', b'"dual":[],"dual":', 1)
    yield "extra-root-key", 0, change(("other",), 0)
    yield "extra-design-key", 0, change(("design", "other"), 0)
    yield "null-design", 0, change(("design",), None)
    yield "NaN-literal", 0, perturb(free, float("nan"))
    yield "infinite-literal", 0, perturb(free, float("inf"))
    yield "numeric-overflow", 0, perturb(free, float("inf")).replace(b"Infinity", b"1e309")
    yield "large-int", 0, change(("design", "w", free), 10**600)

    # Stage I.
    x = base["X"]
    stride = base["strides"]
    yield "few-elements", 0, change(("X",), x[:-1])
    yield "short-row", 0, change(("X", 10), x[10][:-1])
    yield "non-list-row", 0, change(("X", 10), "00000000")
    yield "matrix-bool", 0, change(("X", 0, 1), False)
    yield "matrix-float", 0, change(("X", 1, 0), 1.0)
    yield "matrix-negative", 0, change(("X", 4, 5), -1)
    yield "matrix-equivalent-mod-509", 0, change(("X", 4, 5), x[4][5]+509)
    yield "duplicate-elements", 0, change(("X", 8), x[7])
    yield "bad-first-anchor", 0, change(("X", 0, 7), 1)
    yield "bad-second-anchor", 0, change(("X", 1, 0), 0)
    yield "matrix-flip", 0, change(("X", 11, 4), (x[11][4]+1) % 509)
    yield "label-swap", 0, change(("X",), x[:2]+[x[3],x[2]]+x[4:])
    yield "missing-stride", 0, change(("strides",), stride[:-1])
    yield "extra-stride", 0, change(("strides",), stride+[1])
    yield "stride-zero", 0, change(("strides", 3), 0)
    yield "stride-sign-equivalent", 0, change(("strides", 3), 509-stride[3])
    yield "stride-bool", 0, change(("strides", 3), True)
    yield "stride-float", 0, change(("strides", 3), float(stride[3]))
    yield "last-stride-flip", 0, change(("strides", -1), stride[-1] % 254+1)

    # Opposite-pair and step validation.
    yield "missing-plate", 0, json.dumps({k:v for k,v in base.items() if k != "plate"}).encode()
    yield "extra-coupons", 0, change(("coupons",), [[0]*24]*6)
    yield "missing-steps", 0, json.dumps({k:v for k,v in base.items() if k != "steps"}).encode()
    yield "duplicate-steps", 0, raw.replace(b'"steps":', b'"steps":[],"steps":', 1)
    yield "too-few-pairs", 0, change(("plate",), plate[:-1])
    yield "too-many-pairs", 0, change(("plate",), plate+[plate[0]])
    yield "pair-short-row", 0, change(("plate", -1), plate[-1][:-1])
    yield "legacy-v2-row-length", 0, change(("plate", 0), plate[0][:8])
    yield "truncated-third-bank", 0, change(("plate", 0), plate[0][:16])
    yield "pair-long-row", 0, change(("plate", -1), plate[-1]+[1])
    yield "zero-pair", 0, change(("plate", 42), [0]*24)
    yield "same-pair", 0, change(("plate", 0), plate[-1])
    yield "opposite-pair", 0, change(("plate", 1), [(-z) % 61 for z in plate[-1]])
    yield "plate-bool", 0, change(("plate", 0, 0), False)
    yield "plate-float", 0, change(("plate", 0, 0), float(plate[0][0]))
    yield "plate-code-overflow", 0, change(("plate", -1, 4), plate[-1][4]+61)
    yield "plate-code-negative", 0, change(("plate", -1, 4), plate[-1][4]-61)
    yield "third-bank-bool", 0, change(("plate", -1, 23), True)
    yield "third-bank-overflow", 0, change(("plate", 12, 21), plate[12][21]+61)
    yield "third-bank-float", 0, change(("plate", -1, 23), float(plate[-1][23]))
    yield "legacy-v2-step-count", 0, change(("steps",), steps[:7000])
    yield "step-count-short", 0, change(("steps",), steps[:-1])
    yield "step-count-long", 0, change(("steps",), steps+[2])
    yield "step-zero", 0, change(("steps", 4000), 0)
    yield "step-negated", 0, change(("steps", -1), 61-steps[-1])
    yield "step-bool", 0, change(("steps", 1), True)
    yield "step-float", 0, change(("steps", -1), float(steps[-1]))
    yield "step-string", 0, change(("steps", 0), str(steps[0]))
    yield "step-null", 0, change(("steps", 0), None)
    yield "one-wrong-step", 0, change(("steps", -1), steps[-1] % 30+1)
    yield "one-wrong-plate-code", 0, change(("plate", 11, 3), (plate[11][3]+1) % 61)
    trim = next(i for i, r in enumerate(plate) if any(r[16:]))
    yield "one-wrong-second-bank-code", 0, change(("plate", trim, 15), (plate[trim][15]+1)%61)
    yield "one-wrong-third-bank-code", 0, change(("plate", trim, 23), (plate[trim][23]+1)%61)
    yield "bank-swap", 0, change(("plate",), [r[:8]+r[16:]+r[8:16] for r in plate])
    yield "plate-times-seven-uncompensated", 0, change(("plate",), scaled)

    # Stage II. Violations even in a zero-weight row must fail.
    yield "wrong-w-length", 0, change(("design", "w"), w[1:])
    yield "bool-w", 0, change(("design", "w", 1), True)
    yield "lower-box", 0, perturb(lower, -1.2e-10)
    yield "upper-box", 0, perturb(upper, 1.2e-10)
    yield "budget-outside", 0, perturb(free, 1.3e-8/(free+1))
    yield "ungated-model-design", 0, change(("design",), gate_blind_design(base["X"]))
    yield "untapered", 0, change(("design", "w"), [1]*26)
    yield "zero-rows", 0, witness([])
    yield "101-rows", 0, witness(dual+[[1, 2, 0, 0, 0]]*(101-len(dual)))
    yield "dual-short-row", 0, extra([0, 0, 0, 0])
    yield "dual-long-row", 0, extra([0]*6)
    yield "dual-bool-state", 0, extra([True, 0, 0, 0, 0])
    yield "dual-neg-state", 0, extra([-1, 0, 0, 0, 0])
    yield "dual-bad-state", 0, extra([3, 0, 0, 0, 0])
    yield "dual-float-outage", 0, extra([0, 1.0, 0, 0, 0])
    yield "dual-low-outage", 0, extra([0, -2, 0, 0, 0])
    yield "dual-high-outage", 0, extra([0, 26, 0, 0, 0])
    yield "dual-negative-t", 0, extra([0, 0, math.nextafter(-0.1, -1), 0, 0])
    yield "dual-positive-t", 0, extra([0, 0, math.nextafter(0.1, 1), 0, 0])
    yield "dual-low-angle", 0, extra([0, 0, 0, math.nextafter(-7, -8), 0])
    yield "dual-high-angle", 0, extra([0, 0, 0, math.nextafter(7, 8), 0])
    yield "dual-bool-angle", 0, extra([0, 0, 0, False, 0])
    yield "dual-negative-weight", 0, extra([0, 0, 0, 0, -1e-15])
    yield "dual-bool-weight", 0, extra([0, 0, 0, 0, False])
    yield "dual-sum-off", 0, witness([r[:4]+[r[4]*(1-1.2e-8)] for r in dual])
    yield "dual-no-mass", 0, witness([[1, 4, 0, 0, 0]])
    yield "dual-uninformative", 0, witness([[1, 4, 0, 0, 1]])
    yield "wrong-projection", 0, change(("design", "dual", 0, 3), dual[0][3]+0.1)


def run():
    results = []
    worst = 0.0
    with TemporaryDirectory(prefix="ea509-", dir=HERE) as tmp:
        file = Path(tmp)/"test.json"
        for title, expected, data in cases():
            file.write_bytes(data)
            sub = subprocess.run([sys.executable, "-B", str(CHECKER), str(file)],
                                 capture_output=True, text=True, timeout=180)
            if sub.returncode not in (0, 1):
                raise RuntimeError((title, sub.returncode, sub.stderr))
            first = json.loads(sub.stdout)
            second = assess(file)
            if not (first["score"] == second["score"] == expected == 1-sub.returncode):
                raise RuntimeError((title, expected, first, second))
            for k in ("frames_matched", "different_bins", "max_error",
                      "plate_frames_matched", "plate_different_bins", "plate_max_error"):
                if first.get(k) != second.get(k):
                    raise RuntimeError((title, k, first, second))
            if "certificate" in first or "certificate" in second:
                for key in ("grid_peak", "lower", "upper", "gap"):
                    diff = abs(first["certificate"][key] - second["certificate"][key])
                    worst = max(worst, diff)
                    if diff > 1e-10:
                        raise RuntimeError((title, key, diff))
            if "--details" in sys.argv:
                print(json.dumps(dict(case=title, expected=expected, public=first,
                                      independent=second), allow_nan=False), flush=True)
            results.append((title, expected))
    accepted = sum(case[1] for case in results)
    print(json.dumps(dict(matched=len(results), accepted=accepted,
                          rejected=len(results)-accepted, disagreements=0,
                          max_certificate_delta=worst)))


if __name__ == "__main__":
    run()

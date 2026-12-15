#!/usr/bin/env python3
"""Compare public/check.py to an independent evaluator and known outcomes.

From the review kit root run:
  python3 tests/controls.py
  python3 tests/controls.py public/instance.json path/to/a_valid_answer.json
The latter runs the miniature tests and additional full-instance controls.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from crosscheck import check, weights


PUBLIC = Path(__file__).resolve().parents[1] / "public" / "check.py"


def miniature():
    # A_0 B_0^T (written as a row-major matrix) is [[21,0,33],[35,0,55]].
    # Parties 1,2,3,4,5,8 are its six matrix units, party 6 repeats party 1,
    # and party 7 contributes the zero matrix. No random choice is needed.
    a, b = [[3, 5]], [[7, 0, 11]]
    for r, c in [(0,0), (0,1), (0,2), (1,0), (1,1), (0,0), (None,0), (1,2)]:
        a.append([int(i == r) for i in range(2)])
        b.append([int(i == c) for i in range(3)])
    return dict(n=8, p=101, k=2, l=3, budget=4, A=a, B=b)


def toy_cases():
    t = [[1,21], [3,33], [4,35], [8,55]]
    dense = [21,0,33,35,0,0,0,55]
    yield "sparse", {"terms": t}, True
    yield "reversed", t[::-1], True
    yield "dense", dense, True
    yield "alternate support", [[6,21]] + t[1:], True
    yield "negative", [[1,-80]] + t[1:], True
    yield "large residue", [21 + 101 * (2**192)] + dense[1:], True
    yield "very large negative", [21 - 101 * (10**5000)] + dense[1:], True
    yield "split weight", [[1,-1], [1,22]] + t[1:], True
    yield "zero modulo p", t + [[2,101], [5,-202], [7,0]], True
    yield "cancel duplicates", t + [[6,50], [6,-50]], True
    yield "exact but 5 parties", [[1,1], [6,20]] + t[1:], False
    yield "exact but null row counts", t + [[7,1]], False
    yield "wrong single cell", [[1,22]] + t[1:], False
    yield "missing last cell", t[:-1], False
    yield "zero vector", [0]*8, False
    yield "empty", [], False
    yield "dense short", dense[:-1], False
    yield "dense long", dense + [0], False
    yield "malformed pair", t + [[7,0,0]], False
    yield "target as party", [[0,1]], False
    yield "negative party", t + [[-1,0]], False
    yield "oversize party", t + [[9,0]], False
    yield "bool party", [[True,21]] + t[1:], False
    yield "bool weight", t + [[7,False]], False
    yield "dense bool", dense[:1] + [False] + dense[2:], False
    yield "float party", [[1.0,21]] + t[1:], False
    yield "float weight", [[1,21.0]] + t[1:], False
    yield "string weight", [[1,"21"]] + t[1:], False
    yield "non-list", {"terms": None}, False


def add_disjoint_relation(d, w):
    """Add a nonzero null vector on unused parties to exceed a saturated cap.

    Among k*l+1 unused parties a linear dependence must exist. Stop at the
    first dependent column and solve only that triangular subsystem. In the
    full instance all products below are safely representable in int64.
    """
    p = d["p"]
    m = d["k"] * d["l"]
    unused = [i for i, x in enumerate(w, 1) if not x][:m+1]
    if len(unused) != m+1 or sum(x != 0 for x in w) != d["budget"]:
        raise ValueError("control requires a saturated support and k*l+1 unused parties")
    a = np.asarray(d["A"], dtype=np.int64)[unused]
    b = np.asarray(d["B"], dtype=np.int64)[unused]
    mat = ((a[:, :, None] * b[:, None, :]) % p).reshape(m+1, m).T.copy()
    for j in range(m+1):
        nz = np.flatnonzero(mat[j:, j])
        if not len(nz):
            break
        row = j + int(nz[0])
        mat[[j, row]] = mat[[row, j]]
        mat[j, j:] = (mat[j, j:] * pow(int(mat[j, j]), -1, p)) % p
        mat[j+1:, j:] = (mat[j+1:, j:] - mat[j+1:, j:j+1] * mat[j, j:]) % p
    u = np.zeros(j+1, dtype=np.int64)
    u[j] = 1
    for i in reversed(range(j)):
        u[i] = -(mat[i, i+1:j+1] @ u[i+1:]) % p
    result = w.copy()
    for idx, delta in zip(unused, u):
        result[idx-1] = int(delta)
    status = check(d, result)
    if status["mismatches"] != 0 or status["support"] <= d["budget"]:
        raise AssertionError("failed to generate exact over-budget control")
    return result


def real_cases(d, answer):
    p, n = d["p"], d["n"]
    w = weights(n, p, answer)
    t = [[i, x] for i, x in enumerate(w, 1) if x]
    i, x = t[0]
    if not (any(d["A"][i]) and any(d["B"][i])):
        raise AssertionError("choose a first term with a nonzero outer product")
    j = w.index(0) + 1
    yield "given valid answer", answer, True
    yield "dense centered", [a if a <= p//2 else a-p for a in w], True
    yield "reordered and split", t[:0:-1] + [[i, x+p*(2**128)-1], [i, 1]], True
    yield "unused cancels", {"terms": t + [[j, -137], [j,137]]}, True
    if len(t) == d["budget"] and n - len(t) > d["k"] * d["l"]:
        yield "exact over-budget", add_disjoint_relation(d, w), False
    yield "one coefficient +1", [[i, x+1]] + t[1:], False
    yield "remove one party", t[1:], False
    yield "target row", [[0,1]], False
    yield "illegal extension", t + [[n+1,p]], False


def exercise(label, d, cases):
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        inp, out = Path(tmp)/"input.json", Path(tmp)/"output.json"
        inp.write_text(json.dumps(d), encoding="utf8")
        for name, obj, expected in cases:
            out.write_text(json.dumps(obj), encoding="utf8")
            independent = check(d, obj)
            proc = subprocess.run([sys.executable, str(PUBLIC), str(inp), str(out)],
                                  capture_output=True, text=True, timeout=30)
            public = json.loads(proc.stdout)
            agreement = all(independent[k] == public.get(k) for k in ("ok", "support", "mismatches"))
            if (not agreement or proc.returncode != int(not expected)
                    or independent["ok"] != expected):
                raise AssertionError((label, name, expected, independent, proc.returncode,
                                      proc.stdout, proc.stderr))
            rows.append(dict(case=name, expected=expected, public_exit=proc.returncode,
                             independent=independent))
    return rows


def main():
    if len(sys.argv) not in (1, 3):
        raise SystemExit("Usage: python3 tests/controls.py [INSTANCE VALID_ANSWER]")
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    results = {"toy": exercise("toy", miniature(), toy_cases())}
    if len(sys.argv) == 3:
        d, answer = [json.loads(Path(arg).read_text(encoding="utf8")) for arg in sys.argv[1:]]
        results["full"] = exercise("full", d, real_cases(d, answer))
    print(json.dumps(dict(passed=sum(map(len, results.values())), groups=results),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

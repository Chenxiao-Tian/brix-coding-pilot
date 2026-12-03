#!/usr/bin/env python3
"""Record upstream regression behavior before a new feature is authored.

This is a reviewer tool, not a model attempt. It never patches package files.
The reporter adaptation only records native test outcomes without changing
their assertions or converting expected failures into extra requirements.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
import traceback

sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--package-parent", type=Path)
    args = ap.parse_args()
    if args.package_parent:
        sys.path.insert(0, str(args.package_parent.resolve()))
    import sympy
    from sympy.testing import runtests
    package = Path(sympy.__file__).resolve().parent
    if args.package_parent and package != args.package_parent.resolve() / "sympy":
        raise RuntimeError("Wrong SymPy source tree imported")
    args.output.mkdir(parents=True, exist_ok=False)
    selected = [
        "core/tests/test_basic.py", "core/tests/test_function.py",
        "core/tests/test_subs.py", "core/tests/test_args.py",
        "core/tests/test_symbol.py", "core/tests/test_expr.py",
        "printing/tests/test_repr.py", "printing/tests/test_numpy.py",
        "printing/tests/test_lambdarepr.py", "simplify/tests/test_cse.py",
        "utilities/tests/test_lambdify.py", "utilities/tests/test_pickling.py",
    ] + [p.relative_to(package).as_posix() for p in sorted(
        (package / "matrices/expressions/tests").glob("test_*.py"))]
    for p in selected:
        if not (package / p).is_file():
            raise RuntimeError(f"Missing baseline regression file: {p}")
    before = {p.relative_to(package).as_posix(): sha(p)
              for p in sorted(package.rglob("*.py"))}
    rows = []
    NativeReporter = runtests.PyTestReporter

    class RecordingReporter(NativeReporter):
        def record(self, result, detail=None):
            row = {"file": self._active_file,
                   "test": getattr(self._active_f, "__name__", None),
                   "outcome": result}
            if detail is not None:
                row["detail"] = str(detail)
            rows.append(row)

        def test_pass(self, char="."):
            self.record("PASS")
            return super().test_pass(char)

        def test_xfail(self):
            self.record("XFAIL")
            return super().test_xfail()

        def test_xpass(self, value):
            self.record("XPASS", value)
            return super().test_xpass(value)

        def test_fail(self, exc_info):
            self.record("FAIL", exc_info[1])
            return super().test_fail(exc_info)

        def test_exception(self, exc_info):
            self.record("EXCEPTION", exc_info[1])
            return super().test_exception(exc_info)

        def test_skip(self, value=None):
            self.record("SKIP", value)
            return super().test_skip(value)

        def import_error(self, filename, exc_info):
            rows.append({"file": str(filename), "test": None,
                         "outcome": "IMPORT_ERROR", "detail": str(exc_info[1])})
            return super().import_error(filename, exc_info)

    runtests.PyTestReporter = RecordingReporter
    started = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    c0 = time.process_time()
    returned = None
    error = None
    with (args.output / "stdout.txt").open("w", encoding="utf-8") as out, \
            (args.output / "stderr.txt").open("w", encoding="utf-8") as err:
        with redirect_stdout(out), redirect_stderr(err):
            try:
                returned = runtests.test(
                    *("sympy/" + p for p in selected), subprocess=False,
                    seed=0, colors=False, verbose=True, slow=False,
                    tb="short", timeout=False, sort=True)
            except Exception as exc:
                error = {"type": type(exc).__name__, "message": str(exc)}
                traceback.print_exc()
            finally:
                runtests.PyTestReporter = NativeReporter
    after = {p.relative_to(package).as_posix(): sha(p)
             for p in sorted(package.rglob("*.py"))}
    changed = [p for p in sorted(before.keys() | after.keys())
               if before.get(p) != after.get(p)]
    counts = dict(Counter(row["outcome"] for row in rows))
    record = {
        "kind": "unmodified_baseline_regression_preflight_not_model_attempt",
        "started_at_utc": started,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "package": str(package), "version": sympy.__version__,
        "python": sys.version, "runner": "sympy.testing.runtests.test",
        "runner_sha256": before["testing/runtests.py"],
        "script_sha256": sha(Path(__file__)),
        "seed": 0, "subprocess": False, "slow": False,
        "selected_files": selected, "selected_file_count": len(selected),
        "selected_file_hashes": {p: before[p] for p in selected},
        "returned_success": returned, "harness_exception": error,
        "wall_seconds": time.monotonic() - t0,
        "cpu_seconds": time.process_time() - c0,
        "max_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "counts": counts, "tests": rows,
        "source_files_hashed": len(before), "source_changes": changed,
        "baseline_python_manifest_sha256": hashlib.sha256(json.dumps(
            before, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "interpretation": "Exact baseline observations. Any existing failures, skips or expected failures must be investigated and handled explicitly before a candidate regression contract is frozen. No new feature has been evaluated here."
    }
    (args.output / "report.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: record[k] for k in (
        "returned_success", "harness_exception", "selected_file_count", "counts",
        "wall_seconds", "cpu_seconds", "max_rss_kib", "source_changes")}, indent=2))


if __name__ == "__main__":
    main()

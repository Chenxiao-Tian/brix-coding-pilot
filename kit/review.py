#!/usr/bin/env python3
"""Reproduce the bundled v4 review, offline, using Python's stdlib and Git.

Run only the bundled trusted fixtures. This runner is not a security sandbox.
It never installs dependencies or contacts the network. Optional upstream tests
use packages already installed in the selected Python interpreter.

Example: python3 -B review.py --output-dir /tmp/brix-review-v4
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import time


KIT = Path(__file__).resolve().parent
EXPECTED_CALIBRATION_COUNT = 8
EXPECTED_PROTOCOL_COUNT = 22
EXPECTED_REFERENCE_COUNT = 15
EXPECTED_BLOB_COUNT = 108
PYTHON = [sys.executable, "-I", "-B"]


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def progress(message):
    print("[review] " + message, flush=True)


def relative_input(name):
    rel = PurePosixPath(name)
    if rel.is_absolute() or ".." in rel.parts or "\\" in name:
        raise ValueError("Input must be a relative kit path: " + repr(name))
    path = KIT.joinpath(*rel.parts)
    if not path.resolve().is_relative_to(KIT):
        raise ValueError("Input escapes the kit: " + repr(name))
    return path


def verify_manifest():
    """Check every listed byte; a local manifest is not a publisher signature."""
    manifest = KIT / "MANIFEST.sha256"
    if not manifest.exists() and not manifest.is_symlink():
        return {
            "status": "SKIPPED", "pass": None, "present": False,
            "reason": "MANIFEST.sha256 is absent; this is a prepackage review only.",
            "listed_files": 0, "verified_files": 0,
        }
    errors, entries, seen = [], [], set()
    if manifest.is_symlink() or not manifest.is_file():
        return {"status": "FAIL", "pass": False, "present": True,
                "errors": ["MANIFEST.sha256 must be a regular non-symlink file."]}
    for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line)
        if not match:
            errors.append(f"Invalid manifest line {number}")
            continue
        expected, name = match.groups()
        try:
            path = relative_input(name)
            if name in seen:
                raise ValueError("Duplicate listed path")
            seen.add(name)
            if path == manifest:
                raise ValueError("A manifest cannot list its own digest")
            current = KIT
            for part in PurePosixPath(name).parts:
                current /= part
                if current.is_symlink():
                    raise ValueError("Listed path contains a symlink")
            if not path.is_file():
                raise ValueError("Listed file is missing or not regular")
            actual = digest(path)
            passed = actual == expected.lower()
            entries.append({"path": name, "expected_sha256": expected.lower(),
                            "actual_sha256": actual, "pass": passed})
            if not passed:
                errors.append("Digest mismatch: " + name)
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    if not seen:
        errors.append("Manifest has no listed files")
    return {
        "status": "PASS" if not errors else "FAIL", "pass": not errors,
        "present": True, "manifest_sha256": digest(manifest),
        "listed_files": len(seen), "verified_files": sum(e["pass"] for e in entries),
        "errors": errors, "files": entries,
        "scope": "Exact bytes of listed files only; not signature verification or proof of origin.",
    }


class Review:
    def __init__(self, output):
        self.output = output
        self.started = now()
        self.stages = {}
        self.environment = os.environ.copy()
        self.environment.update(
            PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_SYSTEM=os.devnull,
        )

    def command(self, label, argv, timeout, cwd=None):
        logs = self.output / "logs"
        logs.mkdir(exist_ok=True)
        stdout = logs / (label + ".stdout.txt")
        stderr = logs / (label + ".stderr.txt")
        started = time.monotonic()
        item = {"command": [str(x) for x in argv], "timeout_seconds": timeout,
                "stdout": str(stdout.relative_to(self.output)),
                "stderr": str(stderr.relative_to(self.output))}
        with stdout.open("w", encoding="utf-8") as out, stderr.open("w", encoding="utf-8") as err:
            try:
                result = subprocess.run(
                    [str(x) for x in argv], cwd=cwd or KIT, env=self.environment,
                    stdout=out, stderr=err, timeout=timeout, check=False,
                )
                item.update(exit_code=result.returncode, timed_out=False)
            except subprocess.TimeoutExpired:
                item.update(exit_code=None, timed_out=True, error="Stage timeout")
            except OSError as exc:
                item.update(exit_code=None, timed_out=False, error=str(exc))
        item["elapsed_seconds"] = round(time.monotonic() - started, 3)
        return item

    def stage(self, name, fn):
        progress("Starting " + name)
        started = time.monotonic()
        try:
            result = fn()
        except Exception as exc:
            result = {"status": "FAIL", "pass": False,
                      "error_type": type(exc).__name__, "error": str(exc)}
        result["elapsed_seconds"] = round(time.monotonic() - started, 3)
        self.stages[name] = result
        write_json(self.output / (name + ".json"), result)
        progress(name + ": " + result.get("status", "UNKNOWN"))
        return result

    def calibration(self):
        cases = read_json(KIT / "validation/calibration_cases.json")
        if len(cases) != EXPECTED_CALIBRATION_COUNT:
            raise ValueError("Expected exactly eight bundled calibration cases")
        cases = cases + [{"id": "historical_C", "patch": "runs/C/submission.patch",
                          "expected_decision": "FAIL", "must_fail_gate": "B7"}]
        if len({case["id"] for case in cases}) != len(cases):
            raise ValueError("Duplicate calibration IDs")
        directory = self.output / "calibration"
        directory.mkdir()
        rows = []
        for case in cases:
            name = case["id"]
            if not re.fullmatch(r"[a-zA-Z0-9_]+", name):
                raise ValueError("Unsupported calibration ID")
            progress("  calibration " + name)
            output = directory / (name + ".json")
            command = PYTHON + [str(KIT / "reviewer/evaluate_v4.py"),
                                "--output", str(output), "--timeout", "60"]
            patch = relative_input(case["patch"]) if case.get("patch") else None
            if patch:
                command += ["--patch", str(patch)]
            execution = self.command("calibration_" + name, command, 180)
            result = read_json(output) if output.is_file() else {}
            observed = result.get("automatic_decision", "NO_RESULT")
            expected = case["expected_decision"]
            expected_exit = {"PASS": 0, "FAIL": 1}[expected]
            gate = case.get("must_fail_gate")
            gates = result.get("failed_gate_ids", [])
            passed = (execution["exit_code"] == expected_exit and observed == expected
                      and result.get("status") == "graded"
                      and (gate is None or gate in gates))
            row = {"id": name, "patch": case.get("patch"),
                   "patch_sha256": digest(patch) if patch else None,
                   "expected_decision": expected, "observed_decision": observed,
                   "expected_failed_gate": gate, "failed_gate_ids": gates,
                   "pass": passed, "execution": execution,
                   "result_file": str(output.relative_to(self.output)) if output.exists() else None}
            rows.append(row)
        passed = all(row["pass"] for row in rows)
        return {"status": "PASS" if passed else "FAIL", "pass": passed,
                "matched": sum(row["pass"] for row in rows), "total": len(rows),
                "cases": rows,
                "scope": "Eight fixed calibration controls plus a retrospective replay of historical C; not new model trials."}

    def snapshot(self, parent, label, patch):
        target = parent / label
        shutil.copytree(KIT / "candidate", target,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"))
        execution = self.command("apply_" + label,
                                 ["git", "apply", "--whitespace=nowarn", str(patch)],
                                 30, cwd=target)
        if execution["exit_code"] != 0:
            raise RuntimeError("Cannot apply patch for " + label + "; see " + execution["stderr"])
        return target

    def reference(self):
        script = KIT / "evidence/audits/reference/audit_reference.py"
        directory = self.output / "reference_audit"
        directory.mkdir()
        rows = []
        with tempfile.TemporaryDirectory(prefix="brix-independent-review-") as temp:
            for label, patch_name in [("reference_v2", "reference/patch_v2.diff"),
                                      ("historical_B", "runs/B/submission.patch")]:
                progress("  independent contract audit " + label)
                patch = KIT / patch_name
                snapshot = self.snapshot(Path(temp), label, patch)
                execution = self.command("independent_" + label,
                                         PYTHON + [str(script), "--snapshot", str(snapshot)], 60)
                result = read_json(self.output / execution["stdout"])
                destination = directory / (label + ".json")
                write_json(destination, result)
                cases = result.get("cases", [])
                passed = (execution["exit_code"] == 0 and result.get("pass") is True
                          and len(cases) == EXPECTED_REFERENCE_COUNT
                          and len({case["id"] for case in cases}) == len(cases)
                          and all(case.get("pass") is True for case in cases))
                rows.append({"id": label, "patch_sha256": digest(patch), "pass": passed,
                             "passed": sum(case.get("pass") is True for case in cases),
                             "total": len(cases), "execution": execution,
                             "result_file": str(destination.relative_to(self.output))})
        passed = all(row["pass"] for row in rows)
        return {"status": "PASS" if passed else "FAIL", "pass": passed,
                "audit_script_sha256": digest(script), "records": rows,
                "scope": "Targeted independent checks; not an exhaustive correctness or asymptotic proof."}

    def read_ahead(self):
        code = '''import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from anytree import RenderTree
import anytree
assert Path(anytree.__file__).resolve() == Path(sys.argv[1])/"anytree/__init__.py"
reads=[]
class Item:
    def __init__(self,name,children=()):
        self.name,self.children=name,children
def children():
    for i in range(128):
        reads.append(i)
        yield Item(str(i))
rows=iter(RenderTree(Item("root",children())))
assert next(rows).node.name == "root"
after_root=len(reads)
assert next(rows).node.name == "0"
print(json.dumps({"siblings":128,"reads_after_root":after_root,"reads_after_first_child":len(reads)}))
'''
        rows = []
        with tempfile.TemporaryDirectory(prefix="brix-read-ahead-") as temp:
            for label, patch_name, expected in [
                ("reference_v2", "reference/patch_v2.diff", 2),
                ("historical_C", "runs/C/submission.patch", 128),
            ]:
                patch = KIT / patch_name
                snapshot = self.snapshot(Path(temp), "read_ahead_" + label, patch)
                execution = self.command("read_ahead_" + label,
                                         PYTHON + ["-c", code, str(snapshot)], 30)
                measurement = read_json(self.output / execution["stdout"])
                passed = (execution["exit_code"] == 0 and measurement.get("siblings") == 128
                          and measurement.get("reads_after_root") == 0
                          and measurement.get("reads_after_first_child") == expected)
                rows.append({"id": label, "patch_sha256": digest(patch),
                             "expected_reads_after_first_child": expected,
                             "measurement": measurement, "pass": passed, "execution": execution})
        passed = all(row["pass"] for row in rows)
        return {"status": "PASS" if passed else "FAIL", "pass": passed, "records": rows,
                "scope": "Observed reads for one fixed 128-sibling lazy fixture; not a memory-complexity proof."}

    def official_wheel(self):
        base = KIT / "evidence/audits/contract"
        downloads = base / "downloads"
        output = self.output / "official_wheel_details.json"
        execution = self.command("official_wheel", PYTHON + [
            str(base / "verify_official_wheel.py"),
            "--wheel", str(downloads / "anytree-2.13.0-py3-none-any.whl"),
            "--candidate", str(KIT / "candidate"),
            "--pypi-metadata", str(downloads / "official_pypi_metadata.json"),
            "--download-receipt", str(downloads / "pip_download_receipt.json"),
            "--output", str(output),
        ], 60)
        result = read_json(output) if output.is_file() else {}
        passed = execution["exit_code"] == 0 and result.get("passed") is True
        comparison = result.get("candidate_comparison", {})
        record = result.get("record_validation", {})
        return {"status": "PASS" if passed else "FAIL", "pass": passed,
                "execution": execution, "result_file": output.name,
                "runtime_files": comparison.get("wheel_runtime_file_count"),
                "compared_files": comparison.get("compared_file_count"),
                "identical_files": comparison.get("byte_identical_file_count"),
                "record_hashes": record.get("matching_hashes"),
                "scope": "Offline recheck against the bundled official wheel, saved PyPI metadata and prior download receipt; no fresh retrieval."}

    def release_blobs(self):
        execution = self.command("release_blobs",
                                 PYTHON + [str(KIT / "upstream_audit/verify_release.py")], 30)
        output = (self.output / execution["stdout"]).read_text(encoding="utf-8")
        match = re.fullmatch(r"(\d+)/(\d+) release blobs match Git IDs\s*", output)
        counts = tuple(map(int, match.groups())) if match else (0, 0)
        passed = execution["exit_code"] == 0 and counts == (EXPECTED_BLOB_COUNT, EXPECTED_BLOB_COUNT)
        return {"status": "PASS" if passed else "FAIL", "pass": passed,
                "matched": counts[0], "total": counts[1], "execution": execution,
                "blob_table_sha256": digest(KIT / "upstream_audit/RELEASE_BLOBS.tsv"),
                "scope": "Matches the 108 stored release Git blob IDs; this does not freshly authenticate the upstream Git tag."}

    def protocol(self):
        script = KIT / "validation/grader_protocol/protocol_regression.py"
        destination = self.output / "protocol"
        destination.mkdir()
        with tempfile.TemporaryDirectory(prefix="brix-protocol-review-") as temp:
            work = Path(temp) / "run"
            execution = self.command("protocol", PYTHON + [str(script), "--output-dir", str(work)], 360)
            report_file = work / "protocol_regression_results.json"
            result = read_json(report_file) if report_file.is_file() else {}
            # Retain only patches and JSON evidence, not fixture working copies.
            for child in ("fixtures", "results"):
                target = destination / child
                target.mkdir()
                pattern = "*.patch" if child == "fixtures" else "*.json"
                for path in (work / child).glob(pattern):
                    shutil.copyfile(path, target / path.name)
            if report_file.is_file():
                shutil.copyfile(report_file, destination / report_file.name)
        cases = result.get("cases", [])
        valid_cases = all(
            case.get("pass") is True
            and case.get("observed") == case.get("expected")
            and case.get("exit_code") == {"PASS": 0, "FAIL": 1, "NOT_GRADED": 2}.get(case.get("expected"))
            and (not case.get("expected_failed_gate")
                 or case["expected_failed_gate"] in (case.get("failed_gate_ids") or []))
            for case in cases
        )
        passed = (execution["exit_code"] == 0 and result.get("all_pass") is True
                  and result.get("total") == EXPECTED_PROTOCOL_COUNT
                  and result.get("passed") == EXPECTED_PROTOCOL_COUNT
                  and len(cases) == EXPECTED_PROTOCOL_COUNT
                  and len({case["case"] for case in cases}) == len(cases) and valid_cases)
        return {"status": "PASS" if passed else "FAIL", "pass": passed,
                "total": len(cases), "passed": sum(case.get("pass") is True for case in cases),
                "execution": execution, "protocol_script_sha256": digest(script),
                "result_file": "protocol/protocol_regression_results.json" if result else None,
                "scope": "Authored deterministic grader protocol controls; not hostile-Python containment or model trials."}

    def upstream(self, requested):
        if not requested:
            return {"status": "NOT_REQUESTED", "pass": None,
                    "reason": "Use --full-upstream to replay the optional upstream tests and examples."}
        dependencies = []
        for line in (KIT / "upstream_audit/test-requirements.txt").read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, expected = line.split("==", 1)
            try:
                actual = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                actual = None
            dependencies.append({"package": name, "expected_version": expected,
                                 "installed_version": actual, "matches_pin": actual == expected})
        unavailable = [d for d in dependencies if not d["matches_pin"]]
        if unavailable:
            return {"status": "NOT_RUN", "pass": False,
                    "reason": "Optional pinned dependencies are missing or have different versions; nothing was installed.",
                    "dependencies": dependencies, "unavailable": unavailable}
        output = self.output / "upstream_details.json"
        execution = self.command("upstream", PYTHON + [str(KIT / "upstream_audit/replay_current.py"),
                                                      "--output", str(output)], 600)
        result = read_json(output) if output.is_file() else {}
        records = result.get("records", [])
        passed = (execution["exit_code"] == 0 and result.get("pass") is True
                  and {record.get("id") for record in records} == {"original", "reference_v2", "fresh_C"}
                  and len(records) == 3
                  and all(record.get(section, {}).get("pass") is True
                          for record in records for section in ("upstream_tests", "frozen_examples")))
        return {"status": "PASS" if passed else "FAIL", "pass": passed,
                "execution": execution, "dependencies": dependencies,
                "result_file": output.name if output.exists() else None,
                "records": [{"id": record.get("id"),
                             "upstream_test_count": record.get("upstream_tests", {}).get("passed_count"),
                             "examples": record.get("frozen_examples", {}).get("counts")}
                            for record in records],
                "scope": "Replay of frozen upstream compatibility tests and examples, not v4 task acceptance."}

    def finish(self, full_upstream):
        required = ["calibration", "reference_audit", "read_ahead", "official_wheel",
                    "release_blobs", "protocol"]
        if full_upstream:
            required.append("upstream")
        failed = [name for name in required if self.stages.get(name, {}).get("pass") is not True]
        for name in ("manifest_before", "manifest_after"):
            if self.stages.get(name, {}).get("pass") is False:
                failed.append(name)
        before = self.stages.get("manifest_before", {})
        after = self.stages.get("manifest_after", {})
        manifest_stable = (before.get("present") == after.get("present")
                           and before.get("manifest_sha256") == after.get("manifest_sha256"))
        if not manifest_stable:
            failed.append("manifest_changed_during_review")
        passed = not failed
        report = {
            "schema_version": "4.0", "started_at_utc": self.started, "completed_at_utc": now(),
            "status": "PASS" if passed else "FAIL", "pass": passed, "exit_code": 0 if passed else 1,
            "kit": str(KIT), "output_dir": str(self.output),
            "python": sys.version, "python_executable": sys.executable,
            "review_script_sha256": digest(Path(__file__)), "full_upstream_requested": full_upstream,
            "failed_stages": failed, "stages": self.stages,
            "package_integrity_verified": before.get("pass") is True and after.get("pass") is True and manifest_stable,
            "review_scope": "PACKAGED_FILES" if before.get("present") else "PREPACKAGE_ONLY",
            "manual_acceptance": "NOT_PERFORMED; E1-E4 require reviewer judgment.",
            "limits": [
                "PASS means the bundled controls matched their expected outcomes; several correct control outcomes are FAIL or NOT_GRADED.",
                "No model trials, benchmark difficulty estimate, novelty claim, customer acceptance or external submission is implied.",
                "Only trusted local fixtures are executed. Fresh processes are not a malicious-Python security sandbox.",
                "Absent package manifest is explicitly a prepackage-only review; a present manifest must pass both checks.",
            ],
        }
        write_json(self.output / "summary.json", report)
        progress("Overall " + report["status"] + "; " + str(self.output / "summary.json"))
        return report["exit_code"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="New or empty directory for all JSON evidence and command logs")
    parser.add_argument("--full-upstream", action="store_true",
                        help="Also run frozen upstream tests; requires the already installed exact dependency pins")
    args = parser.parse_args()
    output = args.output_dir.expanduser().resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error("--output-dir must be a new or empty directory; existing results are never overwritten")
    if sys.version_info < (3, 10):
        parser.error("Python 3.10 or later is required")
    output.mkdir(parents=True, exist_ok=True)
    review = Review(output)
    manifest = review.stage("manifest_before", verify_manifest)
    if manifest.get("pass") is False:
        progress("Manifest mismatch: refusing to execute code from the changed kit")
        review.stage("manifest_after", verify_manifest)
        return review.finish(args.full_upstream)
    if shutil.which("git") is None:
        review.stage("prerequisites", lambda: {"status": "FAIL", "pass": False, "error": "Git is not available on PATH"})
        review.stage("manifest_after", verify_manifest)
        return review.finish(args.full_upstream)
    review.stage("official_wheel", review.official_wheel)
    review.stage("release_blobs", review.release_blobs)
    review.stage("calibration", review.calibration)
    review.stage("reference_audit", review.reference)
    review.stage("read_ahead", review.read_ahead)
    review.stage("protocol", review.protocol)
    review.stage("upstream", lambda: review.upstream(args.full_upstream))
    review.stage("manifest_after", verify_manifest)
    return review.finish(args.full_upstream)


if __name__ == "__main__":
    raise SystemExit(main())

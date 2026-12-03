"""Versioned local acceptance: behavior AND tests, with separate review evidence.

Exit 0: automatic gates pass; 1: completed and failed; 2: not graded.
No result asserts upstream maintainer approval. Run only trusted patches here.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
BASE = KIT / 'candidate'


class CandidateInvalid(Exception):
    """A validly applied artifact has a deterministic compilation/import failure."""


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_digest(root):
    value = hashlib.sha256()
    for path in sorted((root / 'anytree').rglob('*.py')):
        value.update(path.relative_to(root).as_posix().encode() + b'\0')
        value.update(hashlib.sha256(path.read_bytes()).digest())
    return value.hexdigest()


def run_json(script, args, cwd, timeout):
    result = subprocess.run([sys.executable, '-I', '-B', str(script), *map(str, args)],
                            cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f'{script.name} exited {result.returncode}: {result.stderr[-2500:]}')
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--patch', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--timeout', type=int, default=90, help='Per-process timeout, seconds')
    args = parser.parse_args()
    start = time.monotonic()
    patch = args.patch.resolve() if args.patch else None
    report = {'schema_version': '3.0', 'status': 'not_graded',
              'automatic_decision': 'NOT_GRADED', 'manual_review': 'pending',
              'recorded_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'environment': {'python': sys.version, 'platform': platform.platform()},
              'patch_sha256': None}
    phase = 'read_inputs'
    try:
        report.update(patch_sha256=digest(patch) if patch else None,
                      base_tree_sha256=tree_digest(BASE),
                      rubric_sha256=digest(HERE / 'rubric_v3.md'),
                      verifier_sha256={name: digest(HERE / name) for name in
                          ['checks.py', 'upstream_examples.json', 'suite_probe.py',
                           'probes_v3.py', 'import_probe.py', 'evaluate_v3.py']})
        with tempfile.TemporaryDirectory(prefix='brix-v3-') as temp:
            phase = 'stage'
            temp = Path(temp)
            repo = temp / 'project'
            shutil.copytree(BASE, repo, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
            if patch:
                phase = 'apply_patch'
                applied = subprocess.run(['git', 'apply', '--whitespace=nowarn', str(patch)],
                                         cwd=repo, capture_output=True, text=True, timeout=30)
                if applied.returncode:
                    raise RuntimeError(applied.stderr[-2500:])
            report['submitted_tree_sha256'] = tree_digest(repo)
            changed_tests = sorted(p.relative_to(repo).as_posix() for p in (repo / 'tests').rglob('*.py')
                                   if not (BASE / p.relative_to(repo)).exists()
                                   or p.read_bytes() != (BASE / p.relative_to(repo)).read_bytes())
            report['changed_test_files'] = changed_tests

            phase = 'candidate_compilation'
            for source_file in sorted([*(repo / 'anytree').rglob('*.py'), *(repo / 'tests').rglob('*.py')]):
                try:
                    compile(source_file.read_bytes(), source_file.relative_to(repo).as_posix(), 'exec')
                except SyntaxError as error:
                    raise CandidateInvalid(f'{source_file.relative_to(repo)}: {error}') from error
            phase = 'candidate_import'
            imported = run_json(HERE / 'import_probe.py', [repo], repo, args.timeout)
            report['candidate_import'] = imported
            if not imported['pass']:
                raise CandidateInvalid(f"{imported['exception_type']}: {imported['message']}")

            phase = 'original_behavior_checks'
            old = run_json(HERE / 'checks.py', [repo], repo, args.timeout)
            report['legacy_v1'] = old
            phase = 'extended_behavior_checks'
            extended = run_json(HERE / 'probes_v3.py', ['--snapshot', repo], repo, args.timeout)
            report['extended_behavior'] = extended
            phase = 'immutable_public_tests'
            public = run_json(HERE / 'suite_probe.py', ['--snapshot', repo,
                              '--public-file', BASE / 'tests/test_public.py'], repo, args.timeout)
            report['frozen_public_suite'] = public
            phase = 'submitted_tests'
            submitted = run_json(HERE / 'suite_probe.py', ['--snapshot', repo], repo, args.timeout)
            report['submitted_suite'] = submitted

            gates = [{'id': g['id'], 'pass': g['pass'], 'source': 'legacy_v1.blockers'}
                     for g in old['blockers']]
            gates.append({'id': 'B7', 'pass': bool(extended['pass']),
                          'source': 'extended_behavior', 'requirement': 'streaming and exception contracts'})
            # The submitted command is explicitly part of TASK.md. Test quality is
            # reviewed separately, so a new ID, a file location or a coding style
            # is never used as a substitute for meaningful coverage.
            gates.append({'id': 'B8', 'pass': bool(public['pass'] and public['tests'] == 2
                          and submitted['pass'] and submitted['tests'] > 0 and changed_tests),
                          'source': 'frozen_public_suite + submitted_suite + changed_test_files',
                          'requirement': 'immutable reproduction passes; changed regression suite exists and runs'})
            report['gates'] = gates
            passed = all(g['pass'] for g in gates)
            report.update(status='graded', automatic_decision='PASS' if passed else 'FAIL',
                          automatic_gate_pass=passed,
                          failed_gate_ids=[g['id'] for g in gates if not g['pass']],
                          v1_raw_points=old['raw_automatic_points'],
                          composite_score=None if passed else 0)

            # Backward transfer is evidence only. A failing test could itself be
            # broken; the reviewer must inspect cause and match it to the defect.
            phase = 'test_transfer_evidence'
            baseline = temp / 'baseline_with_submitted_tests'
            shutil.copytree(BASE, baseline, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            shutil.rmtree(baseline / 'tests')
            shutil.copytree(repo / 'tests', baseline / 'tests', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            excluded = temp / 'original_test_ids.json'
            excluded.write_text(json.dumps(public['test_ids']))
            try:
                transferred = run_json(HERE / 'suite_probe.py', ['--snapshot', baseline,
                    '--exclude-ids', excluded], baseline, args.timeout)
                report['new_test_transfer_to_original'] = transferred
                report['new_test_transfer_note'] = (
                    'Original public test IDs excluded. Inspect failure causes; failures are not automatically proof '
                    'of test quality. Tests edited under an original ID require manual diff review.')
            except (RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
                report['new_test_transfer_to_original'] = {'status': 'unavailable', 'reason': str(error)}
    except CandidateInvalid as error:
        report.update(status='graded', automatic_decision='FAIL', automatic_gate_pass=False,
                      failed_gate_ids=['submission_validity'], failure_category='candidate_execution_error',
                      error_phase=phase, error_type=type(error).__name__, error=str(error),
                      composite_score=0)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        report.update(status='not_graded', automatic_decision='NOT_GRADED',
                      error_phase=phase, error_type=type(error).__name__, error=str(error))
    report['elapsed_seconds'] = round(time.monotonic() - start, 3)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + '\n', encoding='utf-8')
    print(rendered)
    return 2 if report['status'] != 'graded' else (0 if report['automatic_gate_pass'] else 1)


if __name__ == '__main__':
    sys.exit(main())

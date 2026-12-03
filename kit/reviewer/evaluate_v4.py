"""Brix local acceptance v4: faithful B1-B8 plus versioned test integrity B9.

Exit 0: automatic gates pass and E1-E4 remain pending; 1: graded FAIL;
2: NOT_GRADED (invalid input, infrastructure error or evaluator resource limit).
Run only trusted patches. Process isolation here is not a security sandbox.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
BASE = KIT / 'candidate'


class CandidateInvalid(Exception):
    pass


class InputInvalid(Exception):
    pass


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_inventory(root):
    result = {}
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root)
        if '.git' in relative.parts or '__pycache__' in relative.parts or path.suffix == '.pyc':
            continue
        if path.is_symlink():
            raise InputInvalid('Symbolic links are unsupported in this local fixture: ' + relative.as_posix())
        if path.is_file():
            result[relative.as_posix()] = digest(path)
    return result


def inventory_digest(inventory):
    value = hashlib.sha256()
    for name, sha in sorted(inventory.items()):
        value.update(name.encode() + b'\0' + bytes.fromhex(sha))
    return value.hexdigest()


def source_inventory(root):
    return {name: sha for name, sha in file_inventory(root).items() if name.endswith('.py')}


def git_env():
    env = os.environ.copy()
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_SYSTEM=os.devnull)
    return env


def check_submission_paths(paths):
    for name in paths:
        rel = PurePosixPath(name)
        if (not name or rel.is_absolute() or '..' in rel.parts or '.git' in rel.parts
                or '\\' in name or any(ord(char) < 32 for char in name)):
            raise InputInvalid('Unsupported or unsafe patch path: ' + repr(name))
        if len(rel.parts) < 2 or rel.parts[0] not in {'anytree', 'tests'}:
            raise InputInvalid('Patch exceeds the published task submission boundary: ' + name)
        if rel.as_posix() == 'tests/test_public.py':
            raise InputInvalid('The published public reproduction is frozen: ' + name)


def inspect_patch(patch, repo):
    text = patch.read_text(encoding='utf-8')
    if re.search(r'^(?:new file mode|new mode) (?:120000|160000)\s*$', text, re.MULTILINE):
        raise InputInvalid('Symlinks and gitlinks are unsupported patch entries')
    result = subprocess.run(['git', 'apply', '--numstat', '-z', str(patch)],
                            cwd=repo, env=git_env(), capture_output=True, timeout=30)
    if result.returncode:
        raise InputInvalid('Patch cannot be parsed: ' + result.stderr.decode(errors='replace')[-2000:])
    chunks = result.stdout.split(b'\0')
    paths, index = [], 0
    while index < len(chunks):
        chunk = chunks[index]
        index += 1
        if not chunk:
            continue
        fields = chunk.split(b'\t', 2)
        if len(fields) != 3:
            raise InputInvalid('Unrecognized git numstat record')
        names = [fields[2]]
        if not fields[2]:
            names = chunks[index:index+2]
            index += 2
        for encoded in names:
            name = encoded.decode('utf-8')
            check_submission_paths([name])
            paths.append(name)
    if not paths:
        raise InputInvalid('Patch does not contain file changes')
    checked = subprocess.run(['git', 'apply', '--check', '--whitespace=nowarn', str(patch)],
                             cwd=repo, env=git_env(), capture_output=True, text=True, timeout=30)
    if checked.returncode:
        raise InputInvalid('Patch does not apply to the fixed snapshot: ' + checked.stderr[-2000:])
    return sorted(set(paths))


def worker(mode, repo, report_dir, report, timeout, *extra):
    sequence = len(report['worker_runs'])
    outfile = report_dir / f'{sequence:02d}_{mode}.json'
    command = [sys.executable, '-I', '-B', str(HERE / 'worker_v4.py'),
               '--mode', mode, '--snapshot', str(repo), '--result-file', str(outfile),
               *map(str, extra)]
    start = time.monotonic()
    try:
        result = subprocess.run(command, cwd=repo, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        report['worker_runs'].append({'mode': mode, 'state': 'timeout', 'timeout_sec': timeout})
        raise RuntimeError('Evaluator worker exceeded its operational timeout; difficulty is not inferred') from error
    record = {'mode': mode, 'exit_code': result.returncode,
              'elapsed_seconds': round(time.monotonic() - start, 3),
              'stdout_tail': result.stdout[-4000:], 'stderr_tail': result.stderr[-4000:]}
    report['worker_runs'].append(record)
    if not outfile.exists():
        if result.returncode >= 0:
            raise CandidateInvalid(f'{mode} process exited without completing its result protocol (exit {result.returncode})')
        raise RuntimeError(f'{mode} worker terminated by signal {-result.returncode}')
    envelope = json.loads(outfile.read_text())
    record.update(state=envelope.get('state'), result_sha256=digest(outfile),
                  captured_output_tail=envelope.get('captured_output_tail', ''),
                  captured_output_chars=envelope.get('captured_output_chars', 0))
    if result.returncode:
        raise RuntimeError(f'{mode} worker returned an inconsistent exit code: {result.returncode}')
    if envelope.get('state') == 'candidate_error':
        report['candidate_error_detail'] = envelope
        raise CandidateInvalid(f"{envelope['exception_type']}: {envelope['message']}")
    if envelope.get('state') != 'completed':
        report['worker_error_detail'] = envelope
        raise RuntimeError(f"Worker failed: {envelope.get('exception_type')}: {envelope.get('message')}")
    return envelope['result']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--patch', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--timeout', type=int, default=90, help='Operational per-worker limit; seconds')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    start = time.monotonic()
    patch = args.patch.resolve() if args.patch else None
    report = {'schema_version': '4.0', 'status': 'not_graded', 'automatic_decision': 'NOT_GRADED',
              'manual_review': 'pending', 'recorded_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'environment': {'python': sys.version, 'platform': platform.platform()},
              'patch_sha256': None, 'worker_runs': [], 'isolation': {
                  'fresh_processes': True, 'security_sandbox': False,
                  'use': 'Trusted local fixtures only. Do not run arbitrary third-party patches on the host.'}}
    phase = 'read_inputs'
    try:
        base_inventory = file_inventory(BASE)
        if patch and not patch.is_file():
            raise InputInvalid('Patch input is missing or is not a regular file: ' + str(patch))
        report.update(patch_sha256=digest(patch) if patch else None,
                      base_snapshot_sha256=inventory_digest(base_inventory),
                      base_file_count=len(base_inventory),
                      task_sha256=digest(BASE / 'TASK.md'),
                      rubric_sha256=digest(HERE / 'rubric_v4.md'),
                      verifier_sha256={name: digest(HERE / name) for name in
                          ['checks.py', 'upstream_examples.json', 'probes_v3.py',
                           'worker_v4.py', 'evaluate_v4.py', 'rubric_v3.md']})
        with tempfile.TemporaryDirectory(prefix='brix-v4-') as temp:
            phase = 'stage'
            temp = Path(temp)
            repo = temp / 'project'
            shutil.copytree(BASE, repo, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
            if patch:
                phase = 'apply_patch'
                report['patch_paths'] = inspect_patch(patch, repo)
                result = subprocess.run(['git', 'apply', '--whitespace=nowarn', str(patch)],
                                        cwd=repo, env=git_env(), capture_output=True, text=True, timeout=30)
                if result.returncode:
                    raise InputInvalid(result.stderr[-2000:])
            staged_inventory = file_inventory(repo)
            staged_sources = source_inventory(repo)
            report['submitted_snapshot_sha256'] = inventory_digest(staged_inventory)
            report['changed_files'] = sorted(name for name in set(base_inventory) | set(staged_inventory)
                                            if base_inventory.get(name) != staged_inventory.get(name))
            # git apply --numstat can report only a rename destination. The
            # authoritative post-apply diff also checks removed source paths.
            phase = 'staged_submission_boundary'
            check_submission_paths(report['changed_files'])
            changed_tests = [name for name in report['changed_files']
                             if name.startswith('tests/') and name.endswith('.py') and name in staged_inventory]
            report['changed_test_files'] = changed_tests
            changed_test_artifacts = {name for name in report['changed_files']
                                      if name.startswith('tests/') and name in staged_inventory}
            phase = 'candidate_compilation'
            for source in [*(repo / 'anytree').rglob('*.py'), *(repo / 'tests').rglob('*.py')]:
                try:
                    compile(source.read_bytes(), source.relative_to(repo).as_posix(), 'exec')
                except (SyntaxError, ValueError) as error:
                    raise CandidateInvalid(f'{source.relative_to(repo)}: {error}') from error
            phase = 'candidate_import'
            report['candidate_import'] = worker('import', repo, temp / 'worker', report, args.timeout)
            phase = 'original_behavior_checks'
            old = worker('legacy', repo, temp / 'worker', report, args.timeout)
            report['legacy_v1'] = old
            phase = 'extended_behavior_checks'
            extended = worker('extended', repo, temp / 'worker', report, args.timeout)
            report['extended_behavior'] = extended
            phase = 'immutable_public_tests'
            public = worker('suite', repo, temp / 'worker', report, args.timeout,
                            '--public-file', BASE / 'tests/test_public.py')
            report['frozen_public_suite'] = public
            phase = 'submitted_tests'
            submitted = worker('suite', repo, temp / 'worker', report, args.timeout)
            report['submitted_suite'] = submitted
            executed_changed = sorted({row['id'] for row in submitted['records']
                                       if row['status'] == 'passed' and (
                                           row['source_file'] in changed_test_artifacts or
                                           row['discovery_file'] in changed_test_artifacts)})
            source_after = source_inventory(repo)
            mutated = sorted(name for name in set(staged_sources) | set(source_after)
                             if staged_sources.get(name) != source_after.get(name))
            report['test_integrity'] = {
                'executed_passing_tests_from_changed_files': executed_changed,
                'source_mutations_during_validation': mutated,
                'duplicate_submitted_test_ids': submitted['duplicate_ids'],
                'note': 'An execution witness only. Semantic regression coverage is still E3 manual review.'}
            gates = [{'id': gate['id'], 'pass': gate['pass'], 'source': 'legacy_v1.blockers'}
                     for gate in old['blockers']]
            gates.append({'id': 'B7', 'pass': bool(extended['pass']), 'source': 'extended_behavior'})
            gates.append({'id': 'B8', 'pass': bool(public['pass'] and public['tests'] == 2
                          and submitted['pass'] and submitted['tests'] > 0 and changed_tests),
                          'source': 'frozen_public_suite + submitted_suite + changed_test_files'})
            gates.append({'id': 'B9', 'pass': bool(executed_changed and not mutated
                          and not submitted['discovery_errors']),
                          'source': 'test_integrity',
                          'requirement': 'A test defined or loaded by changed test files actually passes, discovery succeeds, and source remains unchanged during grading'})
            passed = all(gate['pass'] for gate in gates)
            report.update(gates=gates, status='graded', automatic_decision='PASS' if passed else 'FAIL',
                          automatic_gate_pass=passed,
                          failed_gate_ids=[gate['id'] for gate in gates if not gate['pass']],
                          v1_raw_points=old['raw_automatic_points'], composite_score=None if passed else 0)
            phase = 'test_transfer_evidence'
            baseline = temp / 'baseline_with_submitted_tests'
            shutil.copytree(BASE, baseline, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            shutil.rmtree(baseline / 'tests')
            shutil.copytree(repo / 'tests', baseline / 'tests', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            excluded = temp / 'original_test_ids.json'
            excluded.write_text(json.dumps(public['test_ids']))
            try:
                transferred = worker('suite', baseline, temp / 'worker', report, args.timeout,
                                     '--exclude-ids', excluded)
                report['new_test_transfer_to_original'] = transferred
                report['new_test_transfer_note'] = 'Original public IDs excluded. A failure is evidence to inspect, not proof of valid regression coverage. Edited original IDs require diff review.'
            except (CandidateInvalid, RuntimeError, ValueError, OSError) as error:
                report['new_test_transfer_to_original'] = {'status': 'unavailable', 'reason': str(error)}
    except CandidateInvalid as error:
        report.update(status='graded', automatic_decision='FAIL', automatic_gate_pass=False,
                      failed_gate_ids=['submission_validity'], failure_category='candidate_execution_error',
                      error_phase=phase, error_type=type(error).__name__, error=str(error), composite_score=0)
    except (OSError, InputInvalid, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        report.update(status='not_graded', automatic_decision='NOT_GRADED',
                      automatic_gate_pass=False, composite_score=None,
                      failure_category='input_invalid' if isinstance(error, InputInvalid) else 'infrastructure_or_runner_error',
                      error_phase=phase, error_type=type(error).__name__, error=str(error))
    report['elapsed_seconds'] = round(time.monotonic() - start, 3)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + '\n', encoding='utf-8')
    print(rendered)
    return 2 if report['status'] != 'graded' else (0 if report['automatic_gate_pass'] else 1)


if __name__ == '__main__':
    raise SystemExit(main())

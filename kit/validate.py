"""Reproduce the eight calibration cases and optionally evaluate fresh trial C.

Calibration success means correct decisions on this finite fixture set only.
It is not a model pass rate or a proof that the verifier has no other blind spots.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

KIT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=KIT / 'validation' / 'replay')
    parser.add_argument('--jobs', type=int, default=2)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 4:
        parser.error('--jobs must be between 1 and 4')
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    cases = json.loads((KIT / 'validation/calibration_cases.json').read_text())
    prospective = KIT / 'runs/C/submission.patch'
    if prospective.exists():
        cases.append({'id': 'fresh_C', 'patch': 'runs/C/submission.patch'})

    def evaluate(case):
        outfile = output / (case['id'] + '.json')
        command = [sys.executable, '-B', str(KIT / 'reviewer/evaluate_v3.py'), '--output', str(outfile)]
        if case['patch']:
            command += ['--patch', str(KIT / case['patch'])]
        result = subprocess.run(command, capture_output=True, text=True, timeout=600)
        record = json.loads(result.stdout)
        calibration = None
        if 'expected_decision' in case:
            calibration = (record['status'] == 'graded'
                           and record['automatic_decision'] == case['expected_decision']
                           and result.returncode == (0 if case['expected_decision'] == 'PASS' else 1)
                           and (not case.get('must_fail_gate')
                                or case['must_fail_gate'] in record.get('failed_gate_ids', [])))
        return {'id': case['id'], 'patch_sha256': record['patch_sha256'],
                'status': record['status'], 'automatic_decision': record['automatic_decision'],
                'failed_gate_ids': record.get('failed_gate_ids'), 'v1_raw_points': record.get('v1_raw_points'),
                'public_tests': record.get('frozen_public_suite', {}).get('tests'),
                'public_pass': record.get('frozen_public_suite', {}).get('pass'),
                'submitted_tests': record.get('submitted_suite', {}).get('tests'),
                'submitted_pass': record.get('submitted_suite', {}).get('pass'),
                'expected_decision': case.get('expected_decision'),
                'calibration_matches': calibration, 'result_file': outfile.name,
                'result_sha256': hashlib.sha256(outfile.read_bytes()).hexdigest(),
                'cli_exit_code': result.returncode}

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        records = list(pool.map(evaluate, cases))
    protocol_checks = []
    with tempfile.TemporaryDirectory(prefix='brix-input-check-') as temp:
        for label, path, status, decision, code in [
                ('missing_input', Path(temp)/'not_created.patch', 'not_graded', 'NOT_GRADED', 2),
                ('candidate_syntax_error', KIT/'validation/controls/syntax_error.patch', 'graded', 'FAIL', 1)]:
            result = subprocess.run([sys.executable, '-B', str(KIT/'reviewer/evaluate_v3.py'),
                                     '--patch', str(path)], capture_output=True, text=True, timeout=120)
            report = json.loads(result.stdout)
            protocol_checks.append({'id': label, 'status': report['status'],
                'automatic_decision': report['automatic_decision'], 'exit_code': result.returncode,
                'pass': report['status'] == status and report['automatic_decision'] == decision
                        and result.returncode == code})
    summary = {'protocol': '3.0',
               'recorded_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'cases': records,
               'calibration_pass': all(r['calibration_matches'] for r in records
                                       if r['expected_decision'] is not None),
               'protocol_checks': protocol_checks,
               'protocol_pass': all(r['pass'] for r in protocol_checks),
               'warning': 'Adversarial calibration set; not random model trials or measured model pass rate.'}
    (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary['calibration_pass'] and summary['protocol_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())

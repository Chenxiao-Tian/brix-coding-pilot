"""Replay the frozen automatic rubric, then the two subsequently added audit probes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
KIT = HERE.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    subjects = {'unchanged': None, 'reference_v1': KIT/'reference/patch.diff',
                'blind_A': KIT/'runs/A/submission.patch', 'blind_B': KIT/'runs/B/submission.patch',
                'reference_v2': KIT/'reference/patch_v2.diff'}
    records = {}
    for label, path in subjects.items():
        arg = ['--patch', str(path)] if path else []
        frozen = json.loads(subprocess.check_output([sys.executable, '-B', str(HERE/'grade.py'), *arg], text=True))
        if frozen['status'] != 'graded':
            raise RuntimeError(f'Cannot grade {label}: {frozen.get("error")}')
        supplemental = json.loads(subprocess.check_output([sys.executable, '-B', str(HERE/'posthoc_probe.py'), *arg], text=True))
        records[label] = {'patch_sha256': frozen['patch_sha256'],
                          'v1_points_out_of_70': frozen['raw_automatic_points'],
                          'v1_gates_pass': frozen['automatic_gate_pass'],
                          'v1_1_lookahead': supplemental['additional_findings']['single_sibling_lookahead'],
                          'v1_1_callback_exception': supplemental['additional_findings']['child_stopiteration_visible'],
                          'v1_1_all_automatic_gates_pass': frozen['automatic_gate_pass'] and supplemental['supplemental_pass']}
    output = json.dumps(records, indent=2)
    if args.output:
        args.output.write_text(output+'\n')
    print(output)


if __name__ == '__main__':
    main()

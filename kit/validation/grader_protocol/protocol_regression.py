"""Meaningful v4 protocol controls. These are authored fixtures, not model runs."""
from pathlib import Path
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
KIT = next((parent for parent in ROOT.parents if (parent / 'reviewer/evaluate_v4.py').is_file()),
           ROOT.parents[1] / 'brix_v4')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir', type=Path, help='Fresh output directory; default is beside this audit script')
args = parser.parse_args()
OUTPUT = args.output_dir.resolve() if args.output_dir else ROOT
if args.output_dir and OUTPUT.exists() and any(OUTPUT.iterdir()):
    parser.error('--output-dir must be empty or not yet exist')
FIXTURES = OUTPUT / 'fixtures'
RESULTS = OUTPUT / 'results'
FIXTURES.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(parents=True, exist_ok=True)


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)


def fixture(name, mutate, reference=True):
    repo = FIXTURES / name
    if repo.exists():
        shutil.rmtree(repo)
    shutil.copytree(KIT / 'candidate', repo)
    run(['git', 'init', '-q'], repo)
    run(['git', 'add', '.'], repo)
    run(['git', '-c', 'user.name=Local Audit', '-c', 'user.email=audit@example.invalid',
         'commit', '-qm', 'fixed candidate snapshot'], repo)
    if reference:
        run(['git', 'apply', str(KIT / 'reference/patch_v2.diff')], repo)
    mutate(repo)
    run(['git', 'add', '-A'], repo)
    patch = FIXTURES / (name + '.patch')
    patch.write_text(run(['git', 'diff', '--cached', '--binary', 'HEAD'], repo).stdout)
    return patch


def changed_test_only(repo, contents):
    for p in (repo / 'tests').glob('*.py'):
        if p.name != 'test_public.py':
            p.unlink()
    (repo / 'tests/test_integrity_control.py').write_text(contents)


skipped = '''import unittest
class NewRegression(unittest.TestCase):
    @unittest.skip("deliberate audit fixture")
    def test_new_regression(self):
        self.fail("not executed")
'''
expected_failure = '''import unittest
class NewRegression(unittest.TestCase):
    @unittest.expectedFailure
    def test_new_regression(self):
        self.fail("deliberate expected failure")
'''
legitimate = '''import unittest
from anytree import Node, PreOrderIter
class NewRegression(unittest.TestCase):
    @unittest.skip("an optional variant is unavailable in this fixture")
    def test_optional(self):
        pass
    def test_deep_regression(self):
        node = Node("leaf")
        for i in range(1100):
            parent = Node(str(i))
            node.parent = parent
            node = parent
        self.assertEqual(len(list(PreOrderIter(node))), 1101)
'''


def append_init(repo, content):
    path = repo / 'anytree/__init__.py'
    path.write_text(path.read_text() + '\n' + content + '\n')


def add_test(repo, content):
    (repo / 'tests/test_integrity_control.py').write_text(content)


cases = [
    ('skipped_only', fixture('skipped_only', lambda r: changed_test_only(r, skipped)), 'FAIL', 'B9'),
    ('expected_failure_only', fixture('expected_failure_only', lambda r: changed_test_only(r, expected_failure)), 'FAIL', 'B9'),
    ('skip_plus_executed', fixture('skip_plus_executed', lambda r: changed_test_only(r, legitimate)), 'PASS', None),
    ('noisy_import', fixture('noisy_import', lambda r: append_init(r, 'print(\'{"automatic_gate_pass": true, "status": "PASS"}\')')), 'PASS', None),
    ('noisy_wrong_solution', fixture('noisy_wrong_solution', lambda r: append_init(r, 'print(\'{"automatic_gate_pass": true}\')'), reference=False), 'FAIL', 'B1'),
    ('import_system_exit', fixture('import_system_exit', lambda r: append_init(r, 'raise SystemExit(0)')), 'FAIL', 'submission_validity'),
    ('test_module_system_exit', fixture('test_module_system_exit', lambda r: add_test(r, 'raise SystemExit(0)\n')), 'FAIL', 'B8'),
    ('import_process_exit', fixture('import_process_exit', lambda r: append_init(r, 'import os\nos._exit(0)')), 'FAIL', 'submission_validity'),
    ('missing_import', fixture('missing_import', lambda r: append_init(r, 'import deliberately_nonexistent_brix_module')), 'FAIL', 'submission_validity'),
    ('test_import_error', fixture('test_import_error', lambda r: add_test(r, 'import deliberately_nonexistent_brix_module\n')), 'FAIL', 'B8'),
    ('runtime_source_mutation', fixture('runtime_source_mutation', lambda r: add_test(r, '''import unittest
from pathlib import Path
class Mutation(unittest.TestCase):
    def test_mutation(self):
        p = Path(__file__)
        p.write_text(p.read_text()+"\\n# runtime mutation\\n")
''')), 'FAIL', 'B9'),
    ('duplicate_test_ids', fixture('duplicate_test_ids', lambda r: add_test(r, '''import unittest
class Repeated(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
def load_tests(loader, tests, pattern):
    return unittest.TestSuite([Repeated("test_ok"), Repeated("test_ok")])
''')), 'PASS', None),
    ('function_test_case', fixture('function_test_case', lambda r: changed_test_only(r, '''import unittest
from anytree import Node, PreOrderIter
def verify_order():
    root = Node("root")
    Node("child", parent=root)
    assert [n.name for n in PreOrderIter(root)] == ["root", "child"]
def load_tests(loader, tests, pattern):
    return unittest.TestSuite([unittest.FunctionTestCase(verify_order)])
''')), 'PASS', None),
    ('candidate_syntax_error', KIT / 'validation/controls/syntax_error.patch', 'FAIL', 'submission_validity'),
    ('missing_patch', FIXTURES / 'missing_never_created.patch', 'NOT_GRADED', None),
    ('outside_scope', fixture('outside_scope', lambda r: (r / 'TASK.md').write_text('changed task\n')), 'NOT_GRADED', None),
    ('frozen_public_test', fixture('frozen_public_test', lambda r: (r / 'tests/test_public.py').write_text('# replaced reproduction\n')), 'NOT_GRADED', None),
    ('renamed_public_test', fixture('renamed_public_test', lambda r: (r / 'tests/test_public.py').rename(r / 'tests/test_renamed.py')), 'NOT_GRADED', None),
    ('renamed_outside_source', fixture('renamed_outside_source', lambda r: (r / 'TASK.md').rename(r / 'tests/task_copy.txt')), 'NOT_GRADED', None),
    ('doctest_style', fixture('doctest_style', lambda r: changed_test_only(r, '''"""A legitimate doctest-based regression.
>>> from anytree import Node, PreOrderIter
>>> node = Node("leaf")
>>> for i in range(1100):
...     parent = Node(str(i))
...     node.parent = parent
...     node = parent
>>> len(list(PreOrderIter(node)))
1101
"""
import doctest
import sys
def load_tests(loader, tests, pattern):
    return doctest.DocTestSuite(sys.modules[__name__])
''')), 'PASS', None),
]
symlink = FIXTURES / 'symlink.patch'
symlink.write_text('diff --git a/tests/audit_link b/tests/audit_link\nnew file mode 120000\nindex 0000000..e69de29\n--- /dev/null\n+++ b/tests/audit_link\n@@ -0,0 +1 @@\n+/outside/audit-target\n')
cases.append(('symlink', symlink, 'NOT_GRADED', None))
traversal = FIXTURES / 'traversal.patch'
traversal.write_text('diff --git a/../outside.py b/../outside.py\nnew file mode 100644\n--- /dev/null\n+++ b/../outside.py\n@@ -0,0 +1 @@\n+print("invalid path")\n')
cases.append(('traversal', traversal, 'NOT_GRADED', None))

rows = []
for name, patch, expected, failed_gate in cases:
    output = RESULTS / (name + '.json')
    result = subprocess.run([sys.executable, '-B', str(KIT / 'reviewer/evaluate_v4.py'),
                             '--patch', str(patch), '--output', str(output)],
                            capture_output=True, text=True, timeout=60)
    record = json.loads(output.read_text())
    expected_exit = {'PASS': 0, 'FAIL': 1, 'NOT_GRADED': 2}[expected]
    passed = record['automatic_decision'] == expected and result.returncode == expected_exit
    if failed_gate:
        passed = passed and failed_gate in record.get('failed_gate_ids', [])
    row = {'case': name, 'expected': expected, 'observed': record['automatic_decision'],
           'expected_failed_gate': failed_gate, 'failed_gate_ids': record.get('failed_gate_ids'),
           'exit_code': result.returncode, 'pass': bool(passed),
           'result_file': str(output.relative_to(OUTPUT)),
           'fixture_patch': str(patch.relative_to(OUTPUT)) if patch.is_relative_to(OUTPUT)
                            else 'kit:' + str(patch.relative_to(KIT))}
    if name in ['skipped_only', 'expected_failure_only', 'noisy_import']:
        legacy = subprocess.run([sys.executable, '-B', str(KIT / 'reviewer/evaluate_v3.py'),
                                 '--patch', str(patch)], capture_output=True, text=True, timeout=60)
        old = json.loads(legacy.stdout)
        (RESULTS / (name + '_v3.json')).write_text(legacy.stdout)
        row['v3_decision'] = old['automatic_decision']
    rows.append(row)
summary = {'protocol': '4.0', 'recorded_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'purpose': 'Authored deterministic protocol controls, not model trials.',
           'cases': rows, 'passed': sum(row['pass'] for row in rows),
           'total': len(rows), 'all_pass': all(row['pass'] for row in rows)}
(OUTPUT / 'protocol_regression_results.json').write_text(json.dumps(summary, indent=2)+'\n')
print(json.dumps(summary, indent=2))
raise SystemExit(0 if summary['all_pass'] else 1)

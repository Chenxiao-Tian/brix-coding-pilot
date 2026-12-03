"""Run immutable public tests, the submitted suite, or newly added test IDs.

This is a trusted local fixture runner, not a sandbox for external code.
Each invocation is run in a fresh interpreter by evaluate_v3.py.
"""
import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import traceback
import unittest


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({'id': test.id(), 'status': 'passed'})

    def _record(self, test, err, status):
        self.records.append({'id': test.id(), 'status': status,
                             'exception_type': err[0].__name__,
                             'message': str(err[1])[:400],
                             'traceback': ''.join(traceback.format_exception(*err))[-2500:]})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._record(test, err, 'failed')

    def addError(self, test, err):
        super().addError(test, err)
        self._record(test, err, 'error')

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.records.append({'id': test.id(), 'status': 'skipped', 'reason': reason})

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._record(test, err, 'expected_failure')

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.records.append({'id': test.id(), 'status': 'unexpected_success'})

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err:
            self._record(subtest, err, 'failed' if issubclass(err[0], test.failureException) else 'error')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--tests', type=Path)
    parser.add_argument('--public-file', type=Path)
    parser.add_argument('--exclude-ids', type=Path)
    args = parser.parse_args()
    snapshot = args.snapshot.resolve()
    sys.path.insert(0, str(snapshot))
    import anytree
    if Path(anytree.__file__).resolve() != snapshot / 'anytree' / '__init__.py':
        raise RuntimeError('Unexpected anytree import location')
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        if args.public_file:
            spec = importlib.util.spec_from_file_location('test_public', args.public_file.resolve())
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        else:
            test_root = (args.tests or snapshot / 'tests').resolve()
            suite = unittest.defaultTestLoader.discover(str(test_root))
        tests = list(flatten(suite))
        if args.exclude_ids:
            excluded = set(json.loads(args.exclude_ids.read_text()))
            tests = [test for test in tests if test.id() not in excluded]
        ids = [test.id() for test in tests]
        result = unittest.TextTestRunner(stream=output, resultclass=RecordedResult).run(unittest.TestSuite(tests))
    report = {'status': 'completed', 'test_ids': ids, 'tests': result.testsRun,
              'pass': result.wasSuccessful(), 'errors': len(result.errors),
              'failures': len(result.failures), 'skipped': len(result.skipped),
              'expected_failures': len(result.expectedFailures),
              'unexpected_successes': len(result.unexpectedSuccesses),
              'records': result.records, 'log_tail': output.getvalue()[-5000:]}
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()

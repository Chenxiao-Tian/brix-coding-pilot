"""Trusted local grading worker; isolates processes, not filesystem privileges.

The result-file protocol prevents ordinary candidate prints from corrupting JSON.
It is NOT a sandbox against deliberately malicious submitted Python.
"""
import argparse
import contextlib
import doctest
import importlib.util
import inspect
import io
import json
import os
from pathlib import Path
import runpy
import sys
import traceback
import unittest

HERE = Path(__file__).resolve().parent


class TailBuffer(io.TextIOBase):
    def __init__(self, limit=12000):
        self.limit, self.tail, self.total = limit, '', 0

    def write(self, value):
        self.total += len(value)
        self.tail = (self.tail + value)[-self.limit:]
        return len(value)

    def flush(self):
        pass


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def test_source(test, snapshot):
    try:
        if isinstance(test, doctest.DocTestCase):
            return Path(test._dt_test.filename).resolve().relative_to(snapshot).as_posix()
        method = (getattr(test, '_testFunc', None) if isinstance(test, unittest.FunctionTestCase)
                  else getattr(test, getattr(test, '_testMethodName', ''), None))
        filename = inspect.getsourcefile(method or type(test))
        return Path(filename).resolve().relative_to(snapshot).as_posix()
    except (TypeError, ValueError, OSError):
        return None


class RecordedResult(unittest.TextTestResult):
    snapshot = None
    discovery_origins = None
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def record(self, test, status, err=None, reason=None):
        row = {'id': test.id(), 'status': status,
               'source_file': test_source(test, self.snapshot),
               'discovery_file': self.discovery_origins.get(id(test))}
        if err:
            row.update(exception_type=err[0].__name__, message=str(err[1])[:500],
                       traceback=''.join(traceback.format_exception(*err))[-3000:])
        if reason is not None:
            row['reason'] = str(reason)
        self.records.append(row)

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, 'passed')

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, 'failed', err)

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, 'error', err)

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.record(test, 'skipped', reason=reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.record(test, 'expected_failure', err)

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.record(test, 'unexpected_success')

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err:
            self.record(subtest, 'failed' if issubclass(err[0], test.failureException) else 'error', err)


def suite_report(args, snapshot, captured):
    import anytree
    if Path(anytree.__file__).resolve() != snapshot / 'anytree/__init__.py':
        raise ImportError('The submitted anytree package was not imported')
    class TrackingLoader(unittest.TestLoader):
        # load_tests may legitimately return doctests, function tests, or tests
        # defined in helpers. Record which discovered module supplied each test.
        def __init__(self):
            super().__init__()
            self.origins = {}

        def loadTestsFromModule(self, module, *positional, **keywords):
            loaded = super().loadTestsFromModule(module, *positional, **keywords)
            try:
                origin = Path(module.__file__).resolve().relative_to(snapshot).as_posix()
            except (AttributeError, TypeError, ValueError):
                origin = None
            for test in flatten(loaded):
                self.origins.setdefault(id(test), origin)
            return loaded

    loader = TrackingLoader()
    if args.public_file:
        spec = importlib.util.spec_from_file_location('test_public', args.public_file.resolve())
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite = loader.loadTestsFromModule(module)
    else:
        suite = loader.discover(str(snapshot / 'tests'))
    tests = list(flatten(suite))
    if args.exclude_ids:
        excluded = set(json.loads(args.exclude_ids.read_text()))
        tests = [test for test in tests if test.id() not in excluded]
    ids = [test.id() for test in tests]
    files = {test.id(): test_source(test, snapshot) for test in tests}
    RecordedResult.snapshot = snapshot
    RecordedResult.discovery_origins = loader.origins
    result = unittest.TextTestRunner(stream=captured, resultclass=RecordedResult).run(unittest.TestSuite(tests))
    return {'status': 'completed', 'test_ids': ids, 'test_sources': files,
            'tests': result.testsRun, 'pass': bool(result.wasSuccessful() and not loader.errors),
            'errors': len(result.errors), 'failures': len(result.failures),
            'skipped': len(result.skipped), 'expected_failures': len(result.expectedFailures),
            'unexpected_successes': len(result.unexpectedSuccesses),
            'passed_tests': sum(row['status'] == 'passed' for row in result.records),
            'duplicate_ids': sorted({i for i in ids if ids.count(i) > 1}),
            'discovery_errors': [str(error)[-2000:] for error in loader.errors],
            'records': result.records}


def perform(args, snapshot, captured):
    sys.path.insert(0, str(snapshot))
    if args.mode == 'import':
        import anytree
        if Path(anytree.__file__).resolve() != snapshot / 'anytree/__init__.py':
            raise ImportError('The submitted anytree package was not imported')
        for name in ('AbstractStyle', 'AsciiStyle', 'ContRoundStyle', 'DoubleStyle', 'Node',
                     'PostOrderIter', 'PreOrderIter', 'RenderTree', 'findall', 'findall_by_attr'):
            getattr(anytree, name)
        return {'pass': True}
    if args.mode == 'legacy':
        sys.argv = [str(HERE / 'checks.py'), str(snapshot)]
        namespace = runpy.run_path(str(HERE / 'checks.py'), run_name='brix_frozen_checks')
        # Legacy assess also runs submitted tests for historical diagnostics.
        # This result is not used in place of the independent v4 suite worker.
        return namespace['assess']()
    if args.mode == 'extended':
        sys.argv = [str(HERE / 'probes_v3.py'), '--snapshot', str(snapshot)]
        # Capture only this trusted module's print, not submitted-code stdout.
        # The original file remains byte-for-byte unchanged for historical replay.
        namespace = runpy.run_path(str(HERE / 'probes_v3.py'), run_name='brix_extended_checks')
        objects = []
        def record_trusted_result(value, *args, **kwargs):
            objects.append(json.loads(value))
        namespace['main'].__globals__['print'] = record_trusted_result
        namespace['main']()
        if len(objects) != 1:
            raise RuntimeError('Trusted probe did not produce one final structured result')
        return objects[0]
    return suite_report(args, snapshot, captured)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['import', 'legacy', 'extended', 'suite'], required=True)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--result-file', type=Path, required=True)
    parser.add_argument('--public-file', type=Path)
    parser.add_argument('--exclude-ids', type=Path)
    args = parser.parse_args()
    snapshot = args.snapshot.resolve()
    captured = TailBuffer()
    report = {'worker_schema': '4.0', 'mode': args.mode, 'state': 'completed'}
    try:
        with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
            report['result'] = perform(args, snapshot, captured)
    except BaseException as error:
        frames = traceback.extract_tb(error.__traceback__)
        candidate_frame = any(Path(frame.filename).resolve().is_relative_to(snapshot) for frame in frames)
        candidate_error = args.mode == 'import' or candidate_frame or isinstance(error, SystemExit)
        report.update(state='candidate_error' if candidate_error else 'worker_error',
                      exception_type=type(error).__name__, message=str(error)[:1000],
                      traceback=''.join(traceback.format_exception(error))[-5000:])
    report.update(captured_output_tail=captured.tail, captured_output_chars=captured.total)
    args.result_file.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.result_file.with_suffix('.tmp')
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, args.result_file)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

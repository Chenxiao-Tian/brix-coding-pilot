#!/usr/bin/env python3
"""Run every declared shared-chain configuration on the full source project."""
from pathlib import Path
import argparse
import ast
import inspect
import json
import math
import pickle
import resource
import sys
import time
import traceback

from source_guard import verify_sympy_origins
from workloads.shared_chain import shared_chain


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, default=Path(__file__).parent/'project')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--lengths', nargs='+', type=int, default=[16,32,64,128])
    parser.add_argument('--diagnostics',action='store_true',
                        help='Optional non-grading source/AST measurements; disabled in official grading.')
    options = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(options.project.resolve()))
    import sympy as sp
    verify_sympy_origins(options.project)
    expected = json.loads((Path(__file__).parent/'workloads'/'shared_expected.json').read_text())
    expected = {(row['length'], row['nested']): row for row in expected['profiles']}
    rows = []
    started = time.process_time()
    status = 'PASS'
    exception = None
    try:
        for length in options.lengths:
            for nested in (False, True):
                begin = time.process_time()
                (x, y), expression = shared_chain(sp, length, nested)
                outputs = [expression, sp.diff(expression,x), sp.diff(expression,y),
                           sp.diff(expression,x,x), sp.diff(expression,x,y),
                           sp.diff(expression,y,x), sp.diff(expression,y,y)]
                outputs = pickle.loads(pickle.dumps(outputs))
                derivative_seconds = time.process_time()-begin
                for cse in (False, True):
                    for dummify in (False, True):
                        calls = [0]
                        def counted(function):
                            def wrapped(value):
                                calls[0] += 1
                                return function(value)
                            return wrapped
                        begin_compile = time.process_time()
                        function = sp.lambdify((x,y), outputs,
                            modules=[{'sin':counted(math.sin), 'cos':counted(math.cos)}, 'math'],
                            cse=cse, dummify=dummify, docstring_limit=0)
                        compile_seconds = time.process_time()-begin_compile
                        diagnostics = {'source_ast_diagnostics_requested':options.diagnostics}
                        if options.diagnostics:
                            try:
                                source = inspect.getsource(function)
                                diagnostics['generated_source_bytes'] = len(source.encode())
                                try:
                                    diagnostics['generated_ast_nodes'] = sum(1 for _ in ast.walk(ast.parse(source)))
                                except Exception as exc:
                                    diagnostics['generated_ast_nodes'] = None
                                    diagnostics['generated_ast_diagnostic_error'] = '%s: %s' % (type(exc).__name__,exc)
                            except Exception as exc:
                                diagnostics['generated_source_bytes'] = None
                                diagnostics['generated_ast_nodes'] = None
                                diagnostics['generated_source_diagnostic_error'] = '%s: %s' % (type(exc).__name__,exc)
                        errors = []
                        counts = []
                        for point in expected[(length,nested)]['points']:
                            calls[0] = 0
                            actual = function(*point['inputs'])
                            assert len(actual)==7
                            for value, target in zip(actual,point['outputs']):
                                value = float(value)
                                assert math.isfinite(value)
                                error = abs(value-target)
                                assert error <= 2e-10*(1+abs(target)), (value,target)
                                errors.append(error)
                            assert calls[0] <= 400*length+1024, calls[0]
                            counts.append(calls[0])
                        row = dict(length=length,nested=nested,cse=cse,dummify=dummify,
                            derivative_cpu_seconds=derivative_seconds,
                            compile_cpu_seconds=compile_seconds,
                            primitive_calls=counts,max_abs_error=max(errors),**diagnostics)
                        rows.append(row)
                        print(json.dumps(row),flush=True)
    except Exception as exc:
        status = 'WORKER_ERROR_UNCLASSIFIED' if isinstance(exc,MemoryError) else 'FUNCTIONAL_FAIL'
        exception = dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        if isinstance(exc,MemoryError):
            exception['resource_indication']='MemoryError requires resource/context review; not a pure semantic failure.'
    origins = verify_sympy_origins(options.project)
    report = dict(kind='non_grading_shared_workload_diagnostics' if options.diagnostics else 'public_shared_workload',
        diagnostics_enabled=options.diagnostics,status=status,exception=exception,
        project=str(options.project.resolve()),profiles=rows,
        cpu_seconds=time.process_time()-started,
        max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        sympy_module_origins=origins)
    if options.report:
        if options.report.exists():
            raise RuntimeError('Refusing to overwrite workload evidence')
        options.report.parent.mkdir(parents=True,exist_ok=True)
        options.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':status,'profiles':len(rows),'cpu_seconds':report['cpu_seconds']}))
    return 0 if status=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())

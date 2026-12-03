"""Classify import/API failure in a staged submission before running the grader."""
import contextlib
import io
import json
from pathlib import Path
import sys

snapshot = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(snapshot))
captured = io.StringIO()
try:
    with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
        import anytree
        if Path(anytree.__file__).resolve() != snapshot / 'anytree' / '__init__.py':
            raise ImportError('The submitted anytree package was not imported')
        for name in ('AbstractStyle', 'AsciiStyle', 'ContRoundStyle', 'DoubleStyle', 'Node',
                     'PostOrderIter', 'PreOrderIter', 'RenderTree', 'findall', 'findall_by_attr'):
            getattr(anytree, name)
except BaseException as error:
    result = {'pass': False, 'exception_type': type(error).__name__, 'message': str(error)}
else:
    result = {'pass': True}
result['captured_output'] = captured.getvalue()[-1000:]
print(json.dumps(result))

"""Report source origins without constraining legitimate generated Python."""
from pathlib import Path
import sys


def verify_sympy_origins(project):
    root = (Path(project).resolve() / 'sympy').resolve()
    origins = {}
    violations = {}
    for name, module in sorted(sys.modules.items()):
        if name != 'sympy' and not name.startswith('sympy.'):
            continue
        filename = getattr(module, '__file__', None)
        paths = [filename] if filename else list(getattr(module, '__path__', ()))
        resolved = [str(Path(path).resolve()) for path in paths]
        origins[name] = resolved
        if any(not Path(path).is_relative_to(root) for path in resolved):
            violations[name] = resolved
    if not origins.get('sympy'):
        violations['sympy'] = ['missing package origin']
    if violations:
        raise RuntimeError('SymPy source origin violation: %r' % violations)
    return origins

"""Read-only AST check for a known omitted build hook. Never imports firmware modules."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSIONS = ('W166-LAB', 'W204-LAB', 'W205-LAB', 'W206-LAB')


def check_source(source):
    tree = ast.parse(source)
    build = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'build']
    hook = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'install']
    if len(build) != 1 or len(hook) != 1:
        return {'status': 'UNKNOWN', 'reason': 'Expected one top-level build and install definition'}
    # Only count direct call statements in build. Nested calls/conditional paths are not proof.
    direct = [n.lineno for n in build[0].body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
              and isinstance(n.value.func, ast.Name) and n.value.func.id == 'install']
    nested = [n.lineno for n in ast.walk(build[0]) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == 'install']
    return {'status': 'DIRECT_CALL_PRESENT' if direct else ('CONDITIONAL_OR_UNKNOWN' if nested else 'NO_DIRECT_OR_NESTED_CALL'),
            'direct_lines': direct, 'other_call_lines': sorted(set(nested)-set(direct)),
            'build_definition': build[0].lineno, 'install_definition': hook[0].lineno}


def main():
    result = {}
    for version in VERSIONS:
        path = ROOT / version / 'firmware87.py'
        try:
            raw = path.read_bytes()
            result[version] = {'sha256': hashlib.sha256(raw).hexdigest(), **check_source(raw)}
        except (OSError, SyntaxError) as exc:
            result[version] = {'status': 'UNKNOWN', 'reason': str(exc)}
    print(json.dumps({'scope': 'static_source_only', 'physical_wireless_lock_proven': False, 'versions': result}, indent=2))


if __name__ == '__main__':
    main()

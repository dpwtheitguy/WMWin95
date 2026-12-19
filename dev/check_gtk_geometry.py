#!/usr/bin/env python3
"""Reject Gdk.Rectangle constructor arguments that PyGObject silently ignores."""
import argparse
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def inspect_source(text):
    tree = ast.parse(text)
    modules = {'Gdk'}
    rectangles = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.module == 'gi.repository':
                modules.update(alias.asname or alias.name for alias in node.names if alias.name == 'Gdk')
            elif node.module == 'gi.repository.Gdk':
                rectangles.update(alias.asname or alias.name for alias in node.names if alias.name == 'Rectangle')
    calls, failures = 0, []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        function = node.func
        matched = (isinstance(function, ast.Attribute) and function.attr == 'Rectangle'
                   and isinstance(function.value, ast.Name) and function.value.id in modules)
        matched |= isinstance(function, ast.Name) and function.id in rectangles
        if matched:
            calls += 1
            if node.args or node.keywords:
                failures.append(node.lineno)
    return calls, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    args = parser.parse_args()
    calls, failures = 0, []
    for path in sorted(args.source.rglob('*.py')):
        count, lines = inspect_source(path.read_text())
        calls += count
        failures.extend({'path': str(path.relative_to(args.source)), 'line': line}
                        for line in lines)
    print(json.dumps({'passed': not failures, 'rectangle_calls_examined': calls,
                      'violations': failures}))
    raise SystemExit(bool(failures))


if __name__ == '__main__':
    main()

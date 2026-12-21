#!/usr/bin/env python3
"""Verify generated decimal C byte arrays against independent source payloads.

This checks the narrow declaration format used by native capture generators,
not arbitrary C semantics or the compiled program. Compile the exact checked
source and bind its binary separately. Never derive expectations from the
generated array being checked.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def check(source, expected):
    rows = {}
    for name, payload in expected.items():
        if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', name) or type(payload) is not bytes:
            raise ValueError('Expected a named immutable source payload.')
        declarations = re.findall(
            r'(?m)^[ \t]*static unsigned char '+re.escape(name)+
            r'\[\]\s*=\s*\{([^}]*)\}\s*;', source)
        if len(declarations) != 1:
            raise ValueError('Expected exactly one embedded declaration: '+name)
        fields = declarations[0].strip().rstrip(',').split(',')
        if not fields or any(not re.fullmatch(r'\s*[0-9]+\s*', f) for f in fields):
            raise ValueError('Invalid decimal byte declaration: '+name)
        values = [int(f) for f in fields]
        if any(v > 255 for v in values):
            raise ValueError('Embedded byte outside range: '+name)
        actual = bytes(values)
        if actual != payload:
            raise ValueError('Embedded source payload changed: '+name)
        rows[name] = dict(bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    if not rows:
        raise ValueError('At least one independent payload is required.')
    return dict(passed=True, arrays=rows,
                scope='Generated source byte identity only;not compiled/native feature acceptance.')



def check_runtime_payload(before_hex, after_hex, expected):
    """Verify a native call's canonical hex inputs against independent bytes.

    This accepts the measured payload only. It does not prove API behavior or
    native capture conditions, and expectations must not come from the trace.
    """
    if type(expected) is not bytes or not expected:
        raise ValueError('Independent nonempty immutable source bytes are required.')
    canonical = expected.hex()
    if (type(before_hex) is not str or type(after_hex) is not str or
            before_hex != canonical or after_hex != canonical):
        raise ValueError('Native payload differs before or after the call.')
    return dict(bytes=len(expected), sha256=hashlib.sha256(expected).hexdigest(), unchanged=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--payload', action='append', required=True, metavar='NAME=FILE')
    args = parser.parse_args();expected = {}
    for item in args.payload:
        name, separator, path = item.partition('=')
        if not separator or name in expected:parser.error('Use unique NAME=FILE payloads.')
        expected[name] = Path(path).read_bytes()
    print(json.dumps(check(args.source.read_text(), expected), indent=2))


if __name__ == '__main__':main()

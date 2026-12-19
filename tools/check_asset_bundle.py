#!/usr/bin/env python3
"""Check published asset records against a complete external file inventory.

This checks bundle consistency, not original-media rights, visual fidelity, or
whether a setup producer can reproduce the assets. Run those gates separately.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

from candidate_scope import inventory


def published_inventory(root):
    # Source inventories intentionally ignore Python caches. Published assets
    # have no such exception: a cache or link is an unexpected bundle member.
    for path in Path(root).rglob('*'):
        if path.is_symlink() or '__pycache__' in path.relative_to(root).parts or path.suffix in ('.pyc', '.pyo'):
            raise ValueError('Unexpected cache or link in published assets.')
        if not path.is_dir() and not path.is_file():
            raise ValueError('Unexpected nonregular asset member.')
    return inventory(root)


def validate_bundle(root, expected):
    root = Path(root)
    before = published_inventory(root)
    if before != expected:
        raise ValueError('Asset tree differs from its external inventory.')
    document = json.loads((root / 'manifest.json').read_bytes())
    if document.get('schema') != 2 or document.get('inventory_excludes') != ['manifest.json']:
        raise ValueError('Unsupported bundle inventory schema.')
    rows = document.get('assets')
    groups = document.get('input_groups')
    code = document.get('setup_code_sha256')
    if not isinstance(rows, list) or not isinstance(groups, dict) or not isinstance(code, dict) or not code:
        raise ValueError('Missing asset or producer inventory.')
    if type(document.get('records')) is not int or document['records'] != len(rows):
        raise ValueError('Stale bundle record count.')
    seen = set()
    for row in rows:
        name = row.get('output')
        if not isinstance(name, str):
            raise ValueError('Missing asset path.')
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or str(path) != name or name in ('', '.', 'manifest.json'):
            raise ValueError('Unsafe asset path.')
        if name in seen:
            raise ValueError('Duplicate asset record: ' + name)
        seen.add(name)
        if not row.get('source') or not row.get('type') or row.get('owner') not in groups:
            raise ValueError('Missing asset provenance binding: ' + name)
        if name not in before or row.get('sha256') != before[name]['sha256']:
            raise ValueError('Asset digest mismatch: ' + name)
    if seen != set(before) - {'manifest.json'}:
        raise ValueError('Incomplete bundle member coverage.')
    if published_inventory(root) != before:
        raise ValueError('Asset tree changed during validation.')
    return {'status': 'pass', 'assets': len(rows), 'files': len(before),
            'manifest_sha256': hashlib.sha256((root / 'manifest.json').read_bytes()).hexdigest(),
            'scope': 'Bundle member/provenance binding consistency only; no setup reproduction or feature acceptance.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--inventory', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(validate_bundle(args.assets, json.loads(args.inventory.read_bytes()))))


if __name__ == '__main__':
    main()

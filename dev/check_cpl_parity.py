#!/usr/bin/env python3
"""Run retained Control Panel input/visual gates on owned displays.

This accepts only the included controls and states, not whole applet parity.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from candidate_scope import inventory


def verify_source_receipt(name, destination, proof, before):
    """Reject receipts for a different loaded implementation."""
    if name.startswith('keyboard_'):
        if name == 'keyboard_driver_info':
            expected = before['win95lx/apps/keyboard.py']['sha256']
            if proof.get('keyboard_sha256') != expected:
                raise RuntimeError(f'{name} loaded an unexpected Keyboard implementation')
        else:
            sidecar = json.loads(Path(str(destination) + '.source.json').read_text())
            if sidecar != before:
                raise RuntimeError(f'{name} tested a different source inventory')
        return
    modules = proof.get('modules')
    if (not isinstance(modules, dict) or 'win95lx/apps/regional.py' not in modules
            or any(key not in before or before[key] != value for key, value in modules.items())):
        raise RuntimeError(f'{name} loaded unexpected Regional modules')
    if name == 'regional_navigation':
        if proof.get('source_inventory') != before:
            raise RuntimeError('Regional navigation tested a different source inventory')
        required = {'win95lx/control_panel/regional_preferences.py', 'win95lx/shell/text_entry.py'}
        if not required.issubset(modules):
            raise RuntimeError('Regional navigation is missing loaded module receipts')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--jobs', type=int, choices=range(1, 5), default=2)
    args = parser.parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    if output.is_relative_to(source):
        parser.error('Evidence must be outside the tested source tree.')
    output.mkdir(parents=True, exist_ok=False)
    before = inventory(source)
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    for key in ('DISPLAY', 'WAYLAND_DISPLAY', 'PYTHONPATH', 'PYTHONOPTIMIZE'):
        environment.pop(key, None)
    cases = [(name, size) for name in
             ('regional_pages', 'regional_edit', 'regional_numeric',
              'regional_visual', 'regional_roster', 'regional_navigation',
              'keyboard_tabstrip', 'keyboard_driver_info')
             for size in ('800x600', '1280x720')]

    def check(case):
        name, size = case
        tag = name + '-' + size
        script = ROOT / 'dev' / ('check_' + name + '.py')
        keyboard = name.startswith('keyboard_')
        destination = output / (tag + '.json' if keyboard else tag)
        argv = [sys.executable, '-B', str(script),
                '--source' if keyboard else '--src', str(source),
                '--size', size, '--output', str(destination)]
        if name == 'regional_roster':
            argv.append('--all')
        log = output / (tag + '.log')
        with log.open('w') as stream:
            result = subprocess.run(argv, cwd=ROOT, env=environment,
                                    stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=210)
        if result.returncode:
            raise RuntimeError(f'{tag} failed; see {log}')
        receipt = destination if keyboard else destination / 'report.json'
        proof = json.loads(receipt.read_text())
        if not proof.get('passed') or Path(proof['source']).resolve() != source:
            raise RuntimeError(f'{tag} did not establish a passing source receipt')
        if not keyboard and proof.get('size') != size:
            raise RuntimeError(f'{tag} did not establish the requested display size')
        verify_source_receipt(name, destination, proof, before)
        return {'case': tag, 'script_sha256': hashlib.sha256(script.read_bytes()).hexdigest(),
                'receipt': str(receipt.relative_to(output)),
                'receipt_sha256': hashlib.sha256(receipt.read_bytes()).hexdigest()}

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(check, cases))
    if before != inventory(source):
        raise RuntimeError('Tested source changed during the gates.')
    proof = {'passed': True, 'source': str(source), 'source_inventory': before,
             'cases': results, 'scope': 'Included controls/states only; not full applet or release parity'}
    (output / 'accepted.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(f'PASS: {len(results)} control suites; source unchanged. Evidence: {output}')


if __name__ == '__main__':
    main()

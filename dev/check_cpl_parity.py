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
        if name == 'keyboard_speed_keys':
            required = {'win95lx/apps/keyboard.py', 'win95lx/apps/property_sheet.py',
                        'win95lx/control_panel/keyboard_preferences.py', 'win95lx/shell/text_entry.py'}
            loaded = proof.get('modules')
            if (not isinstance(loaded, dict) or set(loaded) != required
                    or any(key not in before or value != before[key] for key, value in loaded.items())):
                raise RuntimeError('Keyboard Speed loaded unexpected modules')
            config = ROOT / 'config/keyboard-speed-reference.json'
            if proof.get('config_sha256') != hashlib.sha256(config.read_bytes()).hexdigest():
                raise RuntimeError('Keyboard Speed used a different reference configuration')
            spec = json.loads(config.read_text())
            profiles = spec['profiles']
            expected = {(profile, label) for profile, row in profiles.items() for label in row['states']}
            expected.update((profile, label) for profile in profiles for label in spec['edit_states'] + spec['paste_states'])
            late = ['typing', 'same-edit-click', 'away-and-back', 'focus-out',
                    'empty-reply', 'superseded', 'duplicate-reply', 'destroyed']
            transports = ['UTF8_STRING', 'STRING', 'COMPOUND_TEXT', 'text/plain;charset=utf-8',
                          'invalid UTF8_STRING']
            edits = proof.get('edit_states')
            pastes = proof.get('pastes')
            if (proof.get('clipboard_transports') != transports
                    or proof.get('external_copy') != 'abc def' or proof.get('late_pastes') != late
                    or not isinstance(pastes, list) or any(not isinstance(r, dict) for r in pastes)
                    or [r.get('label') for r in pastes] != spec['paste_states']
                    or not isinstance(edits, list) or any(not isinstance(r, dict) for r in edits)
                    or [r.get('label') for r in edits] != spec['edit_states']):
                raise RuntimeError('Keyboard Speed edit receipts are incomplete')
            rows = proof.get('comparisons')
            if (not isinstance(rows, list) or len(rows) != len(expected)
                    or any(not isinstance(row, dict) or row.get('different_pixels') != 0 for row in rows)
                    or {(row.get('profile'), row.get('state')) for row in rows} != expected):
                raise RuntimeError('Keyboard Speed comparisons are incomplete or differ')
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
              'keyboard_tabstrip', 'keyboard_driver_info', 'keyboard_speed_keys')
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
        if (not keyboard or name == 'keyboard_speed_keys') and proof.get('size') != size:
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

#!/usr/bin/env python3
"""Verify year60 native discovery receipts; does not accept the Linux control."""
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED = {
    'A00': ('1997', 0, 1997),
    'B00': ('1997', 262144, 1997),
    'C00': ('1997', 0, 1997),
    'D00': ('2000', 262148, 1997),
    'E00': ('2000', 0, 2000),
    'F00': ('1997', 0, 1997),
    'G00': ('', 0, 1997),
    'H00': ('2099', 0, 2099),
}


def verify(root):
    root = Path(root).resolve()
    observed = {}

    def raw(path, expected=None):
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if expected is not None and digest != expected:
            raise ValueError('Evidence digest differs: ' + str(path))
        observed[str(path)] = digest
        return data

    def document(path):
        return json.loads(raw(path))

    results = []
    for profile in ('classic', 'ie4', 'plus'):
        folder = root / (profile + '-year60')
        receipt = document(folder / 'receipt.json')
        if receipt['profile'] != profile or not receipt['done']['complete']:
            raise ValueError('Incomplete or mismatched native run.')
        for field, name in (('source', 'probe.c'), ('binary', 'DTPR2.EXE'),
                            ('build', 'build.py'), ('capture', 'capture.py'),
                            ('media_export', 'media.img')):
            raw(folder / name, receipt[field])
        if set(receipt['states']) != set(EXPECTED):
            raise ValueError('Native state inventory differs.')
        for state, expected in EXPECTED.items():
            pin = receipt['states'][state]
            raw(folder / ('state-' + state.lower() + '.png'), pin['png_sha256'])
            data = json.loads(raw(folder / (state.lower() + '.json'), pin['meta_sha256']))
            controls = {item['id']: item for item in data['controls']}
            year = controls[706]
            if (year['message_text'], year['selection_raw'], data['local_time'][0]) != expected:
                raise ValueError('Year state differs: ' + profile + '/' + state)
            if controls[12321]['enabled'] != 0:
                raise ValueError('Text-only operation unexpectedly enabled Apply.')
            if (data['screen'], data['bpp'], data['dpi'], data['lcid']) != ([800, 600], 8, 96, 1033):
                raise ValueError('Native environment differs.')
            if year['rect'] != [225, 189, 63, 21] or controls[718]['rect'] != [288, 189, 16, 20]:
                raise ValueError('Year geometry differs.')
            # The probe intentionally avoids UDM_GETPOS: its getter must not
            # be responsible for blank-field normalization on focus loss.
            if controls[718]['position_raw'] != 0:
                raise ValueError('Unexpected spinner position instrumentation.')
            if state in ('B00', 'D00', 'G00'):
                caret = [1, 1] if state == 'G00' else [25, 1]
                if not data['caret_valid'] or data['caret_client'] != caret or data['caret_blink_ms'] != 500:
                    raise ValueError('Native caret state differs.')
                for phase in range(16):
                    raw(folder / ('phase-' + state.lower() + '-' + str(phase) + '.png'))
        restored = document(folder / 'restore-diff.json')
        if not (restored['loaded'] and restored['dimensions_match'] and restored['media_equal']) or restored['different_pixels'] != 0:
            raise ValueError('Reference restoration was not exact.')
        raw(folder / 'before.png', restored['before_sha256'])
        raw(folder / 'restored.png', restored['restored_sha256'])
        if restored['before_sha256'] != restored['restored_sha256']:
            raise ValueError('Reference restoration image differs.')
        if not document(folder / 'final-status.json')['running']:
            raise ValueError('Reference did not resume.')
        results.append({'profile': profile, 'states': len(EXPECTED), 'phase_frames': 48,
                        'restored_pixels_different': 0})
    for path, digest in observed.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise ValueError('Evidence changed during verification: ' + path)
    return {'passed': True, 'scope': 'Native year60 discovery only; no Linux pixel or input acceptance.',
            'profiles': results, 'inputs': observed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.root)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'inputs'}))


if __name__ == '__main__':
    main()

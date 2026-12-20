#!/usr/bin/env python3
"""Check named stock WINVER regions against three independent native captures.

This gate does not accept the adapted identity text strings or whole window,
Office95 System Information, pressed states, or other themes/releases.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from compare import compare_images, crop
from pixels import read, write


def check(reference_root, actual, metadata, output):
    config = json.loads((ROOT / 'config/winver-reference-profiles.json').read_text())
    actual = Path(actual); output = Path(output); output.mkdir(exist_ok=False, parents=True)
    meta = json.loads(Path(metadata).read_text())
    if meta['title'] != 'Windows' or meta['bounds'][2:] != [306, 155] or not meta['active']:
        raise ValueError('Expected independently observed active306x155 stock Winver window')
    if meta['colors']['ButtonFace'] != [192, 192, 192] or meta['colors']['ActiveTitle'] != [0, 0, 128]:
        raise ValueError('This gate accepts only the recorded stock color state')
    if meta.get('icon_rect') != [141,56,32,32] or meta.get('body_fields') != [[3,30,300,16],[3,98,300,16]]:
        raise ValueError('Winver icon and adapted text fields must retain their independently measured native bounds')
    actual_image = read(actual); actual_digest = hashlib.sha256(actual.read_bytes()).hexdigest()
    results = []
    for profile in config['profiles']:
        path = Path(reference_root) / profile['image']
        if hashlib.sha256(path.read_bytes()).hexdigest() != profile['sha256']:
            raise ValueError('Changed native reference: ' + profile['id'])
        reference = read(path)
        for name, relative in config['regions'].items():
            x, y, width, height = relative
            expected = crop(reference, [profile['origin'][0] + x, profile['origin'][1] + y, width, height])
            observed = crop(actual_image, [meta['bounds'][0] + x, meta['bounds'][1] + y, width, height])
            result, diff = compare_images(expected, observed, [])
            ident = profile['id'] + '-' + name
            write(output / (ident + '-diff.png'), width, height, diff)
            result.update(profile=profile['id'], region=name, native_sha256=profile['sha256'],
                          actual_sha256=actual_digest, actual_origin=meta['bounds'][:2])
            results.append(result)
    report = dict(passed=all(row['passed'] for row in results), regions=len(results),
                  results=results, scope=__doc__)
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('reference-root', 'actual', 'metadata', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    report = check(args.reference_root, args.actual, args.metadata, args.output)
    print(json.dumps({key: report[key] for key in ('passed', 'regions', 'scope')}))
    raise SystemExit(not report['passed'])

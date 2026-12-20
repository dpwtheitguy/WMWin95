#!/usr/bin/env python3
"""Prepare the authorized period NE WINVER icon; all outputs remain private."""
import hashlib
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'src')]
from resources import extract
from pixels import write
from win95lx.assets.bitmap import icon_dib

SOURCE_SHA256 = '180b6d9f52a8142e9365e239e5903f436516fc367a85dbc54a1ba9666821941a'
RESOURCE_SHA256 = '57a69130d8f3f9dd4bea6bfdd9c8b4d66b9af414c67296c23fe02c4fbab75cff'


def decode(data):
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError('The qualified Windows95 WINVER.EXE source identity changed')
    resources = list(extract(data))
    groups = [raw for kind, ident, _language, raw, fmt in resources
              if kind == 14 and ident == 'WINVER' and fmt == 'NE']
    if len(groups) != 1:
        raise ValueError('Missing or ambiguous NE WINVER icon group')
    group = groups[0]
    reserved, kind, count = struct.unpack_from('<HHH', group)
    if (reserved, kind, count) != (0, 1, 2):
        raise ValueError('Unexpected WINVER icon-group layout')
    candidates = []
    for index in range(count):
        width, height, colors, _reserved, planes, bits, size, ident = struct.unpack_from('<BBBBHHIH', group, 6 + 14 * index)
        if (width, height, colors, planes, bits) == (32, 32, 16, 1, 4):
            candidates.append((ident, size))
    if candidates != [(2, 744)]:
        raise ValueError('Qualified32px16-color WINVER icon is missing')
    images = [raw for kind, ident, _language, raw, fmt in resources if kind == 3 and ident == 2 and fmt == 'NE']
    if len(images) != 1 or hashlib.sha256(images[0]).hexdigest() != RESOURCE_SHA256:
        raise ValueError('Qualified WINVER ICON2 bytes changed')
    dib = images[0]
    width, height, pixels = icon_dib(dib)
    if (width, height) != (32, 32):
        raise ValueError('Unexpected WINVER icon dimensions')
    # Preserve raw AND/XOR data, and permit alpha only after verifying that no
    # masked pixel carries an inversion/XOR color. This resource passes exactly.
    if any(pixel[3] == 0 and pixel[:3] != (0, 0, 0) for pixel in pixels):
        raise ValueError('WINVER inversion pixels require a plane-aware renderer')
    return dib, pixels


def stage(output, *, project_root=ROOT):
    output = Path(output); project_root = Path(project_root)
    if not output.resolve().is_relative_to((project_root / 'private').resolve()):
        raise ValueError('Original artwork must remain inside private/')
    source = project_root / 'private/cabsets/windows95/winver.exe'
    dib, pixels = decode(source.read_bytes())
    output.mkdir(parents=True, exist_ok=True)
    write(output / 'winver-icon-32.png', 32, 32, pixels)
    (output / 'winver-icon-32.dib').write_bytes(dib)
    common = dict(source='private/cabsets/windows95/winver.exe', source_sha256=SOURCE_SHA256,
                  resource_type='NE ICON', resource_id=2, group_name='WINVER',
                  resource_sha256=RESOURCE_SHA256, dimensions=[32, 32],
                  conversion='Unscaled original4bpp DIB; AND/XOR retained; transparent XOR pixels verified black',
                  reference='private/system-information-native-20261220/sealed/',
                  native_control_rect=[141,56,32,32])
    records = []
    for name, kind in (('winver-icon-32.png', 'PERIOD_WINVER_ICON'), ('winver-icon-32.dib', 'ORIGINAL_ICON_PLANES')):
        records.append(dict(common, type=kind, output=name, sha256=hashlib.sha256((output / name).read_bytes()).hexdigest()))
    path = output / 'winver-icon-provenance.json'
    path.write_text(json.dumps(records, indent=2) + '\n')
    return records + [dict(common, type='WINVER_ICON_PROVENANCE', output=path.name,
                           sha256=hashlib.sha256(path.read_bytes()).hexdigest())]


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--project-root', type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(stage(args.output, project_root=args.project_root), indent=2))

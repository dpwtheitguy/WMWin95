"""Build coverage for the original opaque Start flag from paired Win95 captures."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

import cairo
from pixels import write

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = Path('private/appearance-semantic-color-20261218')
PROVENANCE = '3e48f85dfcef107ca4dc56a54edaba5e7335f361628e2de11fe58c9529e80577'
MASK = '2ba560f99e14502d80e20196f546ef63a1f8ad8b1e96e20016d4e2d40634688d'
PROFILES = ('classic', 'ie4', 'plus')


def verified(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected private input digest for {path.name}')
    return data


def rectangle(data, screen, x, y):
    from io import BytesIO
    image = cairo.ImageSurface.create_from_png(BytesIO(data))
    if (image.get_width(), image.get_height()) != screen:
        raise ValueError('Unexpected source image dimensions')
    raw = image.get_data()
    result = []
    for yy in range(y, y + 16):
        for xx in range(x, x + 16):
            i = yy * image.get_stride() + 4 * xx
            pixel = int.from_bytes(raw[i:i+4], sys.byteorder)
            if image.get_format() == cairo.FORMAT_ARGB32 and pixel >> 24 != 255:
                raise ValueError('Unexpected transparent source pixel')
            r, g, b = (pixel >> 16) & 255, (pixel >> 8) & 255, pixel & 255
            result.append(r | g << 8 | b << 16)
    return result


def coverage(flag, frames, faces):
    if len(set(faces)) != 3 or any(len(frame) != 256 for frame in [flag, *frames]):
        raise ValueError('Three distinct, complete color observations are required')
    result = []
    for source, *samples in zip(flag, *frames, strict=True):
        if samples == faces:
            result.append(False)
        elif samples == [source] * 3:
            result.append(True)
        else:
            raise ValueError('Flag pixel disagrees with the artwork or system face')
    return result


def stage(output):
    output = Path(output)
    root = ROOT / EVIDENCE
    provenance = verified(root / 'mask-provenance.json', PROVENANCE)
    proof = json.loads(provenance)
    flag = rectangle(verified(output / 'start-flag.png', proof['source']), (16, 16), 0, 0)
    agreed = None
    for profile in PROFILES:
        item = proof['profiles'][profile]
        evidence = item['evidence']
        folder = root / 'native' / (profile + '-cal1')
        receipt = json.loads(verified(folder / 'receipt.json', evidence['receipt']))
        if receipt['profile'] != profile or evidence['restored'] != 0 or item['native_rect'] != [6, 579, 16, 16]:
            raise ValueError('Unexpected calibration provenance')
        frames, faces = [], []
        for step in ('s01', 's04', 's07'):
            record = receipt['states'][step.upper()]
            meta = json.loads(verified(folder / (step + '.json'), record['meta_sha256']))
            if meta['colors'] != meta['requested'] or record['png_sha256'] != item['frames'][step]:
                raise ValueError('Unverified Windows system colors or frame')
            frame = verified(folder / (step + '.png'), record['png_sha256'])
            frames.append(rectangle(frame, (800, 600), 6, 579))
            faces.append(meta['colors'][15])  # COLOR_BTNFACE
        mask = coverage(flag, frames, faces)
        if agreed is not None and mask != agreed:
            raise ValueError('Start flag coverage differs between reference profiles')
        agreed = mask
    with TemporaryDirectory(dir=output) as temp:
        path = Path(temp) / 'start-flag-mask.png'
        write(path, 16, 16, [(0, 0, 0, 255 if ink else 0) for ink in agreed])
        verified(path, MASK)
        sidecar = path.with_name('start-flag-mask-provenance.json')
        sidecar.write_bytes(provenance)
        records = []
        for source, digest in [(path, MASK), (sidecar, PROVENANCE)]:
            source.replace(output / source.name)
            records.append(dict(source=str(EVIDENCE), type='START_FLAG_COVERAGE',
                                output=source.name, sha256=digest))
        return records

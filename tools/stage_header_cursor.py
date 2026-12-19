"""Stage the two original file-header cursors independently of user pointer schemes."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import struct

from pixels import write
from resources import extract
from win95lx.assets.cursors import dib_frame

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path('private/cabsets/windows95/comctl32.dll')
DLL = '414ad041beda71f38aadf843b18e994d2a5c1f18d606be4a40c893f971896dca'
# The two group records select a single US-English cursor member each.
# Keep the PNG digest tied to the installed reader as well as the input bytes.
CURSORS = (
    ('comctl32-header-divider.png', 106, 4,
     'ff47a48c11c234903a7d625cb8b62101909f735ad84266c98dd4834549452c39',
     '8b9ea067f735ad42547c0edc68c830ebbded488fdcbf88967ad1d1f19200fbdd',
     '7b4ecff0fce2967f5b93e029020ab5033dc1656da332cb40c6eeb0e14177b19d'),
    ('comctl32-header-divider-open.png', 107, 5,
     'a0adcedb82b57089f64e2857f97cefd6cf25f4d27eefc6648bda83fd5fef66bb',
     '4be3783128b10d839e259b2cd1210ef8bd80d767b1d9c6b8d7304e2395689a71',
     '03439b7fe81813a9bdd7cba56cd631b49f7fbf898c5d4c802b610271c830be9b'),
)


def resource(records, kind, number, digest):
    data, = [raw for t, n, lang, raw, _ in records if (t, n, lang) == (kind, number, 1033)]
    if sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected COMCTL32 header cursor resource')
    return data


def stage(output):
    output = Path(output)
    if not output.resolve().is_relative_to((ROOT / 'private').resolve()):
        raise ValueError('Original cursors must remain inside private/')
    data = (ROOT / SOURCE).read_bytes()
    if sha256(data).hexdigest() != DLL:
        raise ValueError('Unexpected original Windows 95 common controls library')
    records = list(extract(data))
    output.mkdir(parents=True, exist_ok=True)
    result = []
    # Validate both conversions before publishing either file.
    with TemporaryDirectory(dir=output) as folder:
        for name, group, member, group_sha, member_sha, png_sha in CURSORS:
            directory = resource(records, 12, group, group_sha)
            if struct.unpack_from('<H', directory, 18)[0] != member:
                raise ValueError('Unexpected header cursor group member')
            raw = resource(records, 1, member, member_sha)
            frame = dib_frame(raw[4:], struct.unpack_from('<HH', raw))
            if (frame.width, frame.height, tuple(frame.hotspot)) != (32, 32, (9, 9)) or frame.invert:
                raise ValueError('Unqualified header cursor geometry or inversion')
            path = Path(folder) / name
            write(path, frame.width, frame.height, frame.pixels)
            if sha256(path.read_bytes()).hexdigest() != png_sha:
                raise ValueError('Header cursor conversion differs from the installed reader')
            path.chmod(0o644)
            result.append(dict(source=str(SOURCE), source_sha256=DLL, type='CURSOR_FRAME',
                               group_id=group, group_sha256=group_sha, member=member,
                               resource_sha256=member_sha, language=1033, hotspot=[9, 9],
                               dimensions=[32, 32], output=name, sha256=png_sha))
        for row in result:
            (Path(folder) / row['output']).replace(output / row['output'])
    return result

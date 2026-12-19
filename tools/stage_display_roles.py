"""Verify and copy the private, source-bound Display coordinate planes at setup."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib


ROOT = Path(__file__).resolve().parents[1]
PACKET = Path('private/display-body-roles-v1-20261219')
RECEIPT = 'role-stage.json'
RECEIPT_SHA = '5c6595a1f439cd73a7131311ca548e079da584617ee6530ec6602af325707bf8'
INDEX = 'display-role-planes.json'
INDEX_SHA = '8b27321e291ef22336667b8fd41200fb410241caae2529ac4489ce9ad2f25967'
FRAMES = {
    'background': ('background-frame-clean.png', 'background-frame-clouds.png'),
    'settings': ('display-settings.png',),
    'saver': ('display-screen-saver.png',),
}


def _verified(path, digest):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Missing or linked Display input: ' + path.name)
    with path.open('rb') as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024 or sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected Display input: ' + path.name)
    return data


def _plane(data):
    decoder = zlib.decompressobj()
    cells = decoder.decompress(data, 404 * 448 + 1)
    if (len(cells) != 404 * 448 or not decoder.eof or decoder.unused_data
            or not set(cells) <= {*range(25), 254}):
        raise ValueError('Invalid Display role coordinates')


def stage(output, *, root=ROOT):
    """Bind all eight planes and the index to the four existing setup outputs."""
    root = Path(root).resolve()
    packet = root / PACKET
    output = Path(output).resolve()
    if (not output.is_relative_to(root / 'private') or packet.resolve() != packet
            or (packet / 'assets').is_symlink() or output.is_relative_to(packet)
            or packet.is_relative_to(output)):
        raise ValueError('Keep Display output separate from the private source packet')
    receipt = json.loads(_verified(packet / RECEIPT, RECEIPT_SHA))
    payload = {INDEX: _verified(packet / 'assets' / INDEX, INDEX_SHA)}
    index = json.loads(payload[INDEX])
    if (index['items'] != receipt['source_fingerprints'] or not index['validated_sources']
            or set(index['items']) != FRAMES.keys()):
        raise ValueError('Inconsistent Display source bindings')
    records = []
    for page, pngs in FRAMES.items():
        item = index['items'][page]
        if item['dimensions'] != [404, 448] or tuple(r['source_png'] for r in item['sources']) != pngs:
            raise ValueError('Unexpected Display frame list')
        for row in item['sources']:
            _verified(output / row['source_png'], row['source_png_sha256'])
            for prefix in ('', 'preview_'):
                name, digest = row[prefix + 'path'], row[prefix + 'sha256']
                if Path(name).name != name or not name.endswith('.zlib') or name in payload:
                    raise ValueError('Invalid Display plane name')
                data = _verified(packet / 'assets' / name, digest)
                _plane(data)
                payload[name] = data
                records.append(dict(type='DISPLAY_ROLE_PLANE', output=name, sha256=digest,
                                    source_png=row['source_png'], source_png_sha256=row['source_png_sha256'],
                                    surface_sha256=row['surface_sha256']))
    records.append(dict(type='DISPLAY_ROLE_INDEX', output=INDEX, sha256=INDEX_SHA))
    if [r['output'] for r in records] != receipt['runtime_files']:
        raise ValueError('Unexpected Display outputs')
    # Publish the index last. A missing, changed or linked input rejects the
    # entire packet before any destination is replaced.
    with TemporaryDirectory(dir=output) as folder:
        for row in records:
            name = row['output']
            if (output / name).is_symlink() or ((output / name).exists() and not (output / name).is_file()):
                raise ValueError('Unsafe Display output: ' + name)
            row.update(source=str(PACKET / 'assets' / name), source_sha256=row['sha256'])
            path = Path(folder) / name
            path.write_bytes(payload[name])
            path.chmod(0o644)
        for row in records:
            name = row['output']
            (Path(folder) / name).replace(output / name)
    return records

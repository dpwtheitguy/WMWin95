"""Immutable Apply-time wallpaper derivatives; resizing is not native pixel proof.

Call only when committing Theme Apply, never from desktop drawing or a display
resize callback. Keep source metadata alongside the selected baked path so a
later Apply can start from original artwork rather than a prior derivative.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import tempfile
import struct
from functools import lru_cache

VERSION = 1
MAX_SOURCE_BYTES = 64 * 1024 * 1024
MAX_PIXELS = 64 * 1024 * 1024
MAX_AXIS = 16384
MAX_OUTPUT_BYTES = MAX_PIXELS * 4 + 1024 * 1024


@lru_cache(maxsize=1)
def _tool_identity():
    import gi
    gi.require_version('GdkPixbuf', '2.0')
    from gi.repository import GdkPixbuf
    return {'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'gdkpixbuf_version': GdkPixbuf.PIXBUF_VERSION,
            'converter': 'gdkpixbuf-bilinear-functional-not-native-qualified'}


def _size(value):
    if not isinstance(value, (tuple, list)) or len(value) != 2 or any(type(n) is not int or not 0 < n <= MAX_AXIS for n in value) or value[0] * value[1] > MAX_PIXELS:
        raise ValueError('Unsupported wallpaper dimensions.')
    return tuple(value)


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def _canonical(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError('Invalid wallpaper recipe identity.') from exc
    if len(raw) > 65536:
        raise ValueError('Wallpaper recipe identity is too large.')
    return raw


def _png_matches(data, size):
    return (len(data) >= 33 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR" and struct.unpack(">II", data[16:24]) == size)


def _convert(data, desktop_size):
    # Loader dimensions are checked before decoding full pixels. Gdk's size
    # request can downsample large JPEGs without materializing their full raster.
    if not (data.startswith(b'BM') or data.startswith(b'\xff\xd8') or data.startswith(b'\x89PNG\r\n\x1a\n') or data.startswith((b'GIF87a', b'GIF89a'))):
        raise ValueError('Unsupported wallpaper raster format.')
    import gi
    gi.require_version('GdkPixbuf', '2.0')
    from gi.repository import GdkPixbuf
    loader = GdkPixbuf.PixbufLoader.new()
    rejected = []
    def dimensions(current, width, height):
        try:
            _size((width, height))
        except ValueError:
            rejected.append(True)
            current.set_size(1, 1)
            return
        current.set_size(*desktop_size)
    loader.connect('size-prepared', dimensions)
    try:
        loader.write(data)
        loader.close()
        if rejected:
            raise ValueError('Wallpaper source dimensions exceed supported limits.')
        image = loader.get_pixbuf()
        if image is None:
            raise ValueError('The wallpaper could not be decoded.')
        if (image.get_width(), image.get_height()) != desktop_size:
            image = image.scale_simple(*desktop_size, GdkPixbuf.InterpType.BILINEAR)
        if image is None:
            raise ValueError('The wallpaper could not be resized.')
        okay, result = image.save_to_bufferv('png', [], [])
        if not okay:
            raise ValueError('The wallpaper could not be encoded.')
        return bytes(result)
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError('The wallpaper could not be converted.') from exc


def _atomic(path, data):
    fd, temporary = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def prepare(source_path, desktop_size, cache_dir, recipe=None, palette_identity=None) -> Path:
    """Return a verified immutable PNG baked for this Apply's desktop size.

    ``recipe`` and ``palette_identity`` are JSON identities, not instructions to
    execute. This implementation is functional GdkPixbuf scaling, explicitly
    *not* original MSJPEG32 quantization or native palette realization. No user
    settings are modified; callers commit the returned path only after success.
    """
    size = _size(desktop_size)
    source = Path(source_path).resolve(strict=True)
    if not source.is_file() or not 0 < source.stat().st_size <= MAX_SOURCE_BYTES:
        raise ValueError('Unsupported wallpaper source size.')
    with source.open('rb') as stream:
        data = stream.read(MAX_SOURCE_BYTES + 1)
    if not 0 < len(data) <= MAX_SOURCE_BYTES:
        raise ValueError('Unsupported wallpaper source size.')
    source_hash = _hash(data)
    expected_hash = recipe.get('source_sha256') if isinstance(recipe, dict) else None
    if expected_hash is not None and expected_hash != source_hash:
        raise ValueError('The original theme wallpaper has changed.')
    identity = {'version': VERSION, 'source_sha256': source_hash, 'size': list(size),
                'recipe': recipe, 'palette_identity': palette_identity,
                'tool_identity': _tool_identity()}
    key = _hash(_canonical(identity))
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    output, metadata = cache / (key + '.png'), cache / (key + '.json')
    try:
        if metadata.stat().st_size > 131072 or output.stat().st_size > MAX_OUTPUT_BYTES:
            raise ValueError('Invalid wallpaper cache size.')
        with metadata.open('rb') as stream: encoded = stream.read(131073)
        if len(encoded) > 131072: raise ValueError('Invalid wallpaper cache size.')
        saved = json.loads(encoded)
        if not isinstance(saved, dict): raise ValueError('Invalid wallpaper cache metadata.')
        with output.open('rb') as stream: raw = stream.read(MAX_OUTPUT_BYTES + 1)
        if len(raw) > MAX_OUTPUT_BYTES: raise ValueError('Invalid wallpaper cache size.')
        if saved.get('identity') == identity and saved.get('output_sha256') == _hash(raw) and _png_matches(raw, size):
            return output
    except (OSError, ValueError, TypeError, RecursionError):
        pass
    converted = _convert(data, size)
    if len(converted) > MAX_OUTPUT_BYTES or not _png_matches(converted, size):
        raise ValueError('Wallpaper converter did not produce PNG.')
    descriptor = {'identity': identity, 'output_sha256': _hash(converted),
                  'native_pixel_accepted': False, 'original_source': str(source)}
    _atomic(output, converted)
    _atomic(metadata, _canonical(descriptor) + b'\n')
    return output

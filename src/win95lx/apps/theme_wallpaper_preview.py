"""Prepare original indexed theme artwork without discarding palette intent.

Only uncompressed Windows BITMAPINFOHEADER 8-bit files are admitted here.
JPEG/custom image decoding remains a separate, unqualified rendering path.
"""
import struct
import sys
import json
import hashlib
from pathlib import Path
from collections import OrderedDict
from dataclasses import dataclass, field
from win95lx.assets.experimental_palette_model import IndexedLayer, PaletteContext
from win95lx.assets.qualified_surface import PreparedQualifiedSurface, INDEXED_ART


class NativePreviewCatalog:
    """Bounded source-derived decoder output from the original Plus! engine.

    This catalog contains wallpaper-only bitmaps, never captured sample chrome.
    Their hashes/visible source rectangles are fixed by asset preparation.
    Loading and validation happen on explicit preparation, never in paint().
    """
    def __init__(self, assets):
        self.assets = Path(assets).resolve()
        catalog = self.assets / 'themes-preview-indexed.json'
        self.source_root = catalog.resolve().parent
        data = catalog.read_bytes()
        if len(data) > 65536:
            raise ValueError('The native theme preview catalog is too large.')
        value = json.loads(data)
        if (not isinstance(value, dict) or value.get('schema') != 1 or value.get('palette') != 1
                or not isinstance(value.get('themes'), dict) or len(value['themes']) > 64):
            raise ValueError('Invalid native theme preview catalog.')
        self.entries = value['themes']
        self.cache = OrderedDict()
        self.contexts = {}
        self.realization_data = {}
        for name, entry in self.entries.items():
            if (not isinstance(name, str) or not 1 <= len(name) <= 100
                    or not isinstance(entry, dict)):
                raise ValueError('Invalid native theme preview entry.')
            if entry.get('no_wallpaper') is True:
                if entry.get('file') is not None:raise ValueError('An empty preview cannot retain a bitmap.')
                continue
            if (not isinstance(entry.get('file'), str)
                    or Path(entry['file']).name != entry['file']
                    or not isinstance(entry.get('sha256'), str)
                    or len(entry['sha256']) != 64
                    or any(c not in '0123456789abcdef' for c in entry['sha256'])
                    or not isinstance(entry.get('clip'), list) or len(entry['clip']) != 4):
                raise ValueError('Invalid native theme preview entry.')

    def palette(self, name):
        """The engine-selected logical palette, distinct from BMP indices."""
        if name in self.contexts:return self.contexts[name]
        entry=self.entries.get(name,{})
        filename=entry.get('palette_file')
        if filename is None:return None
        if (not isinstance(filename,str) or Path(filename).name!=filename
                or (self.assets/filename).resolve().parent not in (self.assets,self.source_root)):
            raise ValueError('Invalid native theme preview palette path.')
        raw=(self.assets/filename).read_bytes()
        if (len(raw)>65535*4 or hashlib.sha256(raw).hexdigest()!=entry.get('palette_sha256')):
            raise ValueError('The native theme preview palette has changed.')
        from win95lx.assets.qualified_palette import selected_palette
        context=selected_palette(raw)
        self.contexts[name]=context
        return context

    def realization(self,name,kind,logical):
        entry=self.entries.get(name,{})
        filename=entry.get('realization_file')
        if filename is None:return None
        if (not isinstance(filename,str)or Path(filename).name!=filename
                or(self.assets/filename).resolve().parent not in(self.assets,self.source_root)
                or entry.get('realization_profile')!=name):
            raise ValueError('Invalid source realization identity.')
        from win95lx.assets.palette_realization import load_realization,MAX_BYTES
        if name not in self.realization_data:
            with(self.assets/filename).open('rb')as stream:data=stream.read(MAX_BYTES+1)
            if len(data)>MAX_BYTES:raise ValueError('Source realization descriptor is too large.')
            self.realization_data[name]=data
        return load_realization(self.realization_data[name],
            expected_sha256=entry.get('realization_sha256'),expected_profile=name,
            kind=kind,logical=logical)

    def overlay_palette(self,name):
        """Controls select THEME20, independently of the image palette."""
        context=self.palette(name)
        if context is None:return None
        logical=context.logical[:20]
        if len(logical)!=20:raise ValueError('Incomplete theme-system palette.')
        return PaletteContext(logical,self.realization(name,'overlay',logical))

    def load(self, name):
        if name not in self.entries:
            return None
        if name in self.cache:
            self.cache.move_to_end(name)
            return self.cache[name]
        entry = self.entries[name]
        if entry.get('no_wallpaper') is True:return None
        path = self.assets / entry['file']
        if path.resolve().parent not in (self.assets,self.source_root):
            raise ValueError('The native theme preview is outside its catalog.')
        with path.open('rb') as stream:
            data = stream.read(16777216 + 2048)
            if stream.read(1):
                raise ValueError('The native theme preview is too large.')
        if hashlib.sha256(data).hexdigest() != entry['sha256']:
            raise ValueError('The native theme preview source has changed.')
        layer = indexed_bitmap(data)
        realization=self.realization(name,'bitmap',layer.palette.logical)
        if realization is not None:
            layer=IndexedLayer(layer.width,layer.height,layer.indices,
                PaletteContext(layer.palette.logical,realization))
        x, y, w, h = entry['clip']
        if (any(type(n) is not int for n in (x, y, w, h)) or x < 0 or y < 0
                or (w, h) != (392, 332) or x + w > layer.width or y + h > layer.height):
            raise ValueError('Invalid native theme preview source rectangle.')
        indices = b''.join(layer.indices[(y + row) * layer.width + x:
                                        (y + row) * layer.width + x + w] for row in range(h))
        result = IndexedLayer(w, h, indices, layer.palette)
        self.cache[name] = result
        while len(self.cache) > 16:
            self.cache.popitem(last=False)
        return result


@dataclass(frozen=True)
class PreparedWallpaper:
    """Opaque prepared background plus independent final-filter coverage."""
    qualified: PreparedQualifiedSurface
    _storage: object = field(init=False, repr=False, compare=False)
    _surface: object = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        import cairo
        if type(self.qualified) is not PreparedQualifiedSurface:
            raise TypeError('A prepared wallpaper requires qualified pixel data.')
        data = self.qualified.rgb
        storage = bytearray(self.qualified.width * self.qualified.height * 4)
        for i in range(self.qualified.width * self.qualified.height):
            r, g, b = data[i * 3:i * 3 + 3]
            storage[i * 4:i * 4 + 4] = (bytes((b, g, r, 0)) if sys.byteorder == 'little'
                                         else bytes((0, r, g, b)))
        object.__setattr__(self, '_storage', storage)
        object.__setattr__(self, '_surface', cairo.ImageSurface.create_for_data(
            storage, cairo.FORMAT_RGB24, self.qualified.width, self.qualified.height))

    def paint(self, painter, x, y):
        # Occluded pixels must still form the backdrop for partial-alpha art.
        # Only restoration coverage has holes; the initial background does not.
        painter.image(self._surface, x, y)


def crop_occlusion(coverage, width, height, rect):
    x, y, w, h = rect
    if (not isinstance(coverage, bytes) or len(coverage) != width * height
            or any(type(v) is not int for v in (width, height, x, y, w, h))
            or x < 0 or y < 0 or w < 1 or h < 1 or x + w > width or y + h > height):
        raise ValueError('Invalid theme preview coverage rectangle.')
    return b''.join(coverage[(y + row) * width + x:(y + row) * width + x + w]
                    for row in range(h))


def background_layout(source_size,desktop_size,mode,size=(392,332)):
    """Measured Plus pending-image sizing, panel placement and visible crop."""
    source_w,source_h=source_size;width,height=desktop_size;w,h=size
    if (any(type(n)is not int or not 1<=n<=16384
            for n in(source_w,source_h,width,height,w,h))
            or mode not in('center','tile','stretch')):
        raise ValueError('Invalid theme preview placement.')
    panel_w,panel_h=w+4,h+4
    if mode=='stretch':backing_w,backing_h=panel_w,panel_h
    else:backing_w,backing_h=max(1,source_w*panel_w//width),max(1,source_h*panel_h//height)
    if backing_w*backing_h>16777216:raise ValueError('Theme preview backing exceeds its preparation limit.')
    left,top=((panel_w-backing_w)//2,(panel_h-backing_h)//2)if mode=='center'else(0,0)
    return {'panel_size':(panel_w,panel_h),'backing_size':(backing_w,backing_h),
            'panel_origin':(left,top),'visible_clip':(2,2,w,h)}


def prepare_background(image, desktop_size, mode, background, size=(392, 332)):
    """Prepare fallback image placement; this is not a native JPEG decoder.

    Reduce the source to an integer backing bitmap using logical desktop and
    panel sizes, then Center/Tile it in the panel and clip its two-pixel inset.
    Native converter output, when available, bypasses this fallback entirely.
    """
    import cairo
    from win95lx.shell.widgets import Painter
    width, height = desktop_size
    w, h = size
    if (any(type(n) is not int or n < 1 or n > 16384 for n in (width, height, w, h))
            or w * h > 16777216 or mode not in ('center', 'tile', 'stretch')):
        raise ValueError('Invalid theme preview placement.')
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    cr = cairo.Context(surface); painter = Painter(cr, None)
    painter.fill(0, 0, w, h, background)
    if image is not None:
        layout=background_layout((image.get_width(),image.get_height()),desktop_size,mode,size)
        bw,bh=layout['backing_size']
        backing=cairo.ImageSurface(cairo.FORMAT_RGB24,bw,bh);bc=cairo.Context(backing)
        bc.scale(bw/image.get_width(),bh/image.get_height());bc.set_source_surface(image)
        bc.get_source().set_filter(cairo.FILTER_NEAREST);bc.paint()
        if mode=='tile':
            pattern=cairo.SurfacePattern(backing);pattern.set_extend(cairo.EXTEND_REPEAT)
            pattern.set_filter(cairo.FILTER_NEAREST);pattern.set_matrix(cairo.Matrix(x0=2,y0=2))
            cr.set_source(pattern);cr.paint()
        else:
            left,top=layout['panel_origin'];painter.image(backing,left-2,top-2)
    surface.flush()
    return surface


def indexed_bitmap(data):
    """Read a bounded BMP snapshot; preserve logical colors and source indices."""
    if not isinstance(data, bytes) or len(data) < 54 or data[:2] != b'BM':
        raise ValueError('Unsupported indexed theme bitmap.')
    size, _, _, offset = struct.unpack_from('<IHHI', data, 2)
    header, width, height, planes, depth, compression = struct.unpack_from('<IiiHHI', data, 14)
    if (not 54 <= size <= len(data) or header != 40 or planes != 1 or depth != 8
            or compression != 0 or not 0 < width <= 16384
            or not 0 < abs(height) <= 16384 or width * abs(height) > 16777216):
        raise ValueError('Unsupported indexed theme bitmap.')
    colors = struct.unpack_from('<I', data, 46)[0] or 256
    if not 1 <= colors <= 256 or offset < 54 + colors * 4:
        raise ValueError('Invalid indexed theme palette.')
    stride = (width + 3) & ~3
    rows = abs(height)
    if offset + stride * rows > size:
        raise ValueError('Truncated indexed theme bitmap.')
    palette = tuple(tuple(data[54 + i * 4 + j] for j in (2, 1, 0))
                    for i in range(colors))
    indices = b''.join(data[offset + row * stride:offset + row * stride + width]
                       for row in (range(rows - 1, -1, -1) if height > 0 else range(rows)))
    return IndexedLayer(width, rows, indices, PaletteContext(palette))


def sample_indexed(layer, columns, rows, *, occlusion=None):
    """Resolve a supplied source-cell map without RGB resampling/quantization.

    The caller must establish its sampling map from the native operation.
    This function deliberately does not assume a scaling or placement policy.
    Opaque overlay coverage removes qualification, so final palette restoration
    cannot repaint wallpaper over sample windows, text or icons.
    """
    columns, rows = tuple(columns), tuple(rows)
    if (not columns or not rows or len(columns) > 4096 or len(rows) > 4096
            or any(type(x) is not int or not 0 <= x < layer.width for x in columns)
            or any(type(y) is not int or not 0 <= y < layer.height for y in rows)):
        raise ValueError('Invalid theme wallpaper source-cell map.')
    count = len(columns) * len(rows)
    if occlusion is not None and (not isinstance(occlusion, bytes) or len(occlusion) != count):
        raise ValueError('Invalid theme preview overlay coverage.')
    table = tuple(bytes(layer.palette.index(i)) for i in range(len(layer.palette.logical)))
    rgb = b''.join(table[layer.indices[y * layer.width + x]] for y in rows for x in columns)
    operations = (bytes(INDEXED_ART if not alpha else 0 for alpha in occlusion)
                  if occlusion is not None else bytes((INDEXED_ART,)) * count)
    return PreparedQualifiedSurface(len(columns), len(rows), rgb, operations)


def place_indexed(layer, desktop_size, columns, rows, *, mode, background,
                  occlusion=None):
    """Place Center/Tile art in desktop coordinates before native sampling.

    Columns/rows describe the sampled logical desktop, not image coordinates.
    Background pixels remain unqualified until their brush operation is proven.
    """
    width, height = desktop_size
    columns, rows = tuple(columns), tuple(rows)
    if (type(width) is not int or type(height) is not int or width < 1 or height < 1
            or mode not in ('center', 'tile') or not columns or not rows
            or any(type(x) is not int or not 0 <= x < width for x in columns)
            or any(type(y) is not int or not 0 <= y < height for y in rows)):
        raise ValueError('Invalid theme wallpaper placement.')
    if len(columns) > 4096 or len(rows) > 4096:
        raise ValueError('Theme preview dimensions exceed the preparation limit.')
    if (len(background) != 3
            or any(type(c) is not int or not 0 <= c <= 255 for c in background)):
        raise ValueError('Invalid theme background color.')
    count = len(columns) * len(rows)
    if occlusion is not None and (not isinstance(occlusion, bytes) or len(occlusion) != count):
        raise ValueError('Invalid theme preview overlay coverage.')
    left, top = int((width - layer.width) / 2), int((height - layer.height) / 2)
    table = tuple(bytes(layer.palette.index(i)) for i in range(len(layer.palette.logical)))
    pixels, operations = [], bytearray()
    for y in rows:
        for x in columns:
            xx, yy = ((x % layer.width, y % layer.height) if mode == 'tile'
                      else (x - left, y - top))
            inside = 0 <= xx < layer.width and 0 <= yy < layer.height
            pixels.append(table[layer.indices[yy * layer.width + xx]] if inside else bytes(background))
            index = len(operations)
            operations.append(INDEXED_ART if inside and not (occlusion and occlusion[index]) else 0)
    return PreparedQualifiedSurface(len(columns), len(rows), b''.join(pixels), bytes(operations))

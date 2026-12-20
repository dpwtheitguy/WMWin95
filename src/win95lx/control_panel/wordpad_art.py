"""Prepared WordPad bitmap lifetime operations, measured on original8-bit GDI.

The cached marker DDB retains device indices from window creation. Ordinary
coordinate roles still follow the current system brush realization. Preparation
happens on appearance changes; draw callbacks only consume finished surfaces.
"""
import hashlib
import json
from pathlib import Path
import struct
import zlib
import cairo
from win95lx.apps.theme_frame import FIXED, SYSTEM_COLORS
from win95lx.control_panel.property_frames import load as load_roles, RenderedSprite
from win95lx.control_panel.theme_preferences import native_256_component


def device_rgb(state, index):
    if not (0 <= index < 10 or 246 <= index <= 255):
        raise ValueError('Unqualified middle device-palette index.')
    return tuple(native_256_component(v) for v in state.palette[index if index < 10 else index - 236])


def read_plane(assets, entry, size):
    name = entry['file']
    if Path(name).name != name:
        raise ValueError('Invalid WordPad lifetime plane path.')
    packed = (assets / name).read_bytes()
    if hashlib.sha256(packed).hexdigest() != entry['sha256']:
        raise ValueError('WordPad lifetime plane identity changed.')
    decoder = zlib.decompressobj()
    cells = decoder.decompress(packed, size[0] * size[1] + 1)
    if (len(cells) != size[0] * size[1] or not decoder.eof or decoder.unused_data
            or not set(cells) <= set(range(25)) | {FIXED}):
        raise ValueError('Invalid WordPad lifetime plane.')
    return cells


class LifetimeFrame:
    def __init__(self, base, birth, xor, extras=()):
        self.base = base
        self.size = base.size
        if len(birth) != self.size[0] * self.size[1] or len(xor) != len(birth):
            raise ValueError('Invalid WordPad lifetime dimensions.')
        if any(a != FIXED and b != FIXED for a, b in zip(birth, xor)):
            raise ValueError('Overlapping WordPad lifetime operations.')
        self.operations = tuple((i, a, b) for i, (a, b) in enumerate(zip(birth, xor))
                                if a != FIXED or b != FIXED)
        if not isinstance(extras,(list,tuple))or len(extras)>8:
            raise ValueError('Invalid WordPad fringe set.')
        self.extra_spec=[]
        for extra in extras:
            if not isinstance(extra,dict)or set(extra)!={'rect','birth_role'}:
                raise ValueError('Invalid WordPad fringe operation.')
            rect=extra['rect'];role=extra['birth_role']
            if (not isinstance(rect,(list,tuple))or len(rect)!=4
                    or any(type(v)is not int for v in rect)or type(role)is not int or not 0<=role<25):
                raise ValueError('Invalid WordPad fringe geometry.')
            x,y,w,h=rect
            if min(x,y)<0 or min(w,h)<1 or x+w>self.size[0]or y+h>self.size[1]+16 or w*h>4096:
                raise ValueError('WordPad fringe escaped its control.')
            self.extra_spec.append((tuple(rect),role))
        self.extra_spec=tuple(self.extra_spec)
        self.extras=()
        self.birth = None
        self.coverage = None
        self._key = self._surface = self._coverage = None
        self.unqualified_lifetime = False

    def surface(self, palette, active, *, state=None):
        base = self.base.surface(palette, active, state=state)
        self.coverage = self.base.coverage
        key = (id(base), state)
        if key == self._key:
            self.coverage = self._coverage
            return self._surface
        if self.birth is None:
            if state is None:
                # Do not invent truecolor or cross-mode DDB realization.
                self.birth = False
            else:
                roles = {a for _, a, _ in self.operations if a != FIXED} | {18} | {role for _,role in self.extra_spec}
                self.birth = {role: state.indices.get(SYSTEM_COLORS[role]) for role in roles}
        if state is None or self.birth is False:
            self.extras=()
            self.unqualified_lifetime = True
            self._key, self._surface, self._coverage = key, base, self.coverage
            return base
        resolved = []
        try:
            for index, birth_role, xor_role in self.operations:
                x, y = index % self.size[0], index // self.size[0]
                cell = (y % 8) * 8 + x % 8
                if birth_role != FIXED:
                    tile = self.birth[birth_role]
                    if tile is None or len(tile) != 64 or len(set(tile)) != 1:
                        raise ValueError('Unqualified birth brush.')
                    code = tile[cell]
                else:
                    ink = self.birth[18]
                    tile = state.indices.get(SYSTEM_COLORS[xor_role])
                    if ink is None or tile is None or len(ink) != 64 or len(tile) != 64 or len(set(ink)) != 1 or len(set(tile)) != 1:
                        raise ValueError('Unqualified XOR brush.')
                    code = tile[cell] ^ ink[cell]
                resolved.append((index, device_rgb(state, code)))
            extras=[]
            for (x,y,w,h),role in self.extra_spec:
                tile=self.birth[role]
                if tile is None or len(tile)!=64 or len(set(tile))!=1:
                    raise ValueError('Unqualified fringe birth brush.')
                rgb=device_rgb(state,tile[0])
                surface=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);cr=cairo.Context(surface)
                cr.set_source_rgb(*(v/255 for v in rgb));cr.paint()
                coverage=None
                if state.dynamic:
                    coverage=cairo.ImageSurface(cairo.FORMAT_A8,w,h);cr=cairo.Context(coverage)
                    cr.set_source_rgb(1,1,1);cr.paint()
                extras.append(RenderedSprite(surface,coverage,x,y))
        except ValueError:
            self.extras=()
            self.unqualified_lifetime = True
            self._key, self._surface, self._coverage = key, base, self.coverage
            return base
        self.extras=tuple(extras)
        self.unqualified_lifetime = False
        result = cairo.ImageSurface(cairo.FORMAT_RGB24, *self.size)
        ctx = cairo.Context(result)
        ctx.set_source_surface(base)
        ctx.paint()
        result.flush()
        data = result.get_data()
        stride = result.get_stride()
        for index, (r, g, b) in resolved:
            x, y = index % self.size[0], index // self.size[0]
            struct.pack_into('=I', data, y * stride + x * 4, (r << 16) | (g << 8) | b)
        result.mark_dirty()
        if state.dynamic:
            coverage = cairo.ImageSurface(cairo.FORMAT_A8, *self.size)
            cr = cairo.Context(coverage)
            if self.coverage is not None:
                cr.set_source_surface(self.coverage)
                cr.paint()
            cr.set_source_rgb(1, 1, 1)
            for index, _ in resolved:
                cr.rectangle(index % self.size[0], index // self.size[0], 1, 1)
            cr.fill()
            self.coverage = coverage
        self._key, self._surface, self._coverage = key, result, self.coverage
        return result


def control_names(document, scroll_width):
    """Select measured birth-metric frames once, before window construction.

    Keep unsupported widths on the stock source path; the consumer exposes that
    qualification gap. Never rebuild unchanged controls for live metric changes.
    """
    frames=document['frames']
    variants={}
    for name,entry in frames.items():
        if 'birth_scroll_width' not in entry:continue
        if entry['birth_scroll_width']!=13 or entry.get('source')not in frames:
            raise ValueError('Unqualified WordPad metric variant.')
        variants[entry['source']]=name
    chosen=[]
    for name,entry in frames.items():
        if 'birth_scroll_width' in entry:
            if scroll_width==13:chosen.append(name)
        elif scroll_width!=13 or name not in variants:chosen.append(name)
    return tuple(sorted(chosen))


def load(assets, names, originals):
    assets = Path(assets)
    document = json.loads((assets / 'wordpad-color-roles.json').read_bytes())
    names = tuple(names)
    model = load_roles(assets, names, originals, catalogue='wordpad-color-roles.json')
    if model is None:
        return None
    renderers = []
    for name, base in zip(names, model.renderers):
        entry = document['frames'][name]
        lifetime = entry.get('lifetime')
        if lifetime is not None:
            if lifetime.get('operation') != 'birth-device-indices-xor-birth-buttontext':
                raise ValueError('Unknown WordPad lifetime operation.')
            birth = read_plane(assets, lifetime['birth'], base.size)
            xor = read_plane(assets, lifetime['xor'], base.size)
            base = LifetimeFrame(base, birth, xor,lifetime.get('extras',()))
        renderers.append(base)
    model.renderers = tuple(renderers)
    return model

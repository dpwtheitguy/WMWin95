"""Measured OSR2.5 stock 8-bit DC. Separate from pending preview palettes."""
from dataclasses import dataclass
from collections.abc import Mapping
from hashlib import sha256
import json
from types import MappingProxyType

from win95lx.control_panel.display_preferences import VGA
from win95lx.control_panel.theme_preferences import native_256_component

# GetSysColor preserves these raw inputs. Other roles resolve to solids.
RAW = frozenset(('Background', 'ActiveBorder', 'InactiveBorder', 'AppWorkspace',
                 'ButtonFace', 'ButtonShadow', 'ButtonHilight', 'InfoWindow'))
SLOTS = ('ButtonShadow', 'ButtonFace', 'ButtonHilight')
EXTRA = ((192,220,192), (166,202,240), (255,251,240), (160,160,164))
TILE_SHA256 = 'f8e3667e992c78a9974c297a89c6f313a276529b412b7346fd397eed3d349d95'


def load_tiles(path):
    """Load operation data once at session startup. Unknown brushes stay unqualified."""
    with path.open('rb') as f:
        raw = f.read(8193)
    if sha256(raw).hexdigest() != TILE_SHA256:
        raise ValueError('Invalid stock system-brush data.')
    data = json.loads(raw)
    # Convert stored 16-color nibbles to the physical 256-entry device indices.
    result = {}
    for key, code in data['tiles'].items():
        color = tuple(map(int, key.split(',')))
        result[color] = bytes(n if n < 8 else n + 240 for n in map(lambda c: int(c, 16), code))
    return MappingProxyType(result)


def nearest(color, palette):
    if color in palette:
        return color
    return min(VGA, key=lambda other: sum((a-b)**2 for a,b in zip(color,other)))


def _physical(color):
    return tuple(map(native_256_component, color))


def _pattern(pixels):
    import cairo
    import struct
    data = bytearray(256)
    for i, (r,g,b) in enumerate(pixels):
        struct.pack_into('=I', data, 4*i, (r<<16)|(g<<8)|b)
    surface = cairo.ImageSurface.create_for_data(data,cairo.FORMAT_RGB24,8,8)
    pattern = cairo.SurfacePattern(surface)
    pattern.set_extend(cairo.EXTEND_REPEAT)
    pattern.set_filter(cairo.FILTER_NEAREST)
    return pattern


@dataclass(frozen=True)
class SystemColors:
    """One transactional realization. The API and brush views can disagree.

    Cached system brushes keep their previous device indices if the effective
    logical color is unchanged, including when a button slot is reassigned.
    """
    palette: tuple
    effective: Mapping
    indices: Mapping
    display: Mapping
    brushes: Mapping
    unqualified: frozenset
    dynamic: bool

    @classmethod
    def prepare(cls, colors, tiles, previous=None):
        raw = {name: tuple(rgb) for name,rgb in colors.items()}
        slots = tuple(EXTRA[i] if raw[name] in VGA else raw[name]
                      for i,name in enumerate(SLOTS))
        palette = VGA[:8] + slots + EXTRA[3:] + VGA[8:]
        hardware = tuple(map(_physical, palette))
        effective, indices, display, brushes = {}, {}, {}, {}
        unknown = set()
        for name, color in raw.items():
            match = nearest(color, palette)
            value = color if name in RAW else match
            effective[name] = value
            display[name] = _physical(match)
            if previous is not None and previous.effective[name] == value and name in previous.indices:
                tile = previous.indices[name]
            elif value in palette:
                index = palette.index(value)
                tile = bytes([index if index < 10 else index+236])*64
            else:
                tile = tiles.get(value)
            if tile is None:
                # Retain the requested custom color with legacy conversion.
                unknown.add(name)
                brushes[name] = value
                continue
            indices[name] = tile
            pixels = [hardware[n if n < 10 else n-236] for n in tile]
            brushes[name] = pixels[0] if len(set(pixels)) == 1 else _pattern(pixels)
        # VGA16 is invariant under the legacy >256 converter. Extra slot
        # colors require a tagged layer to protect them from that conversion.
        dynamic = any(v not in VGA for v in display.values()) or any(
            isinstance(v,tuple) and v not in VGA and role not in unknown
            for role,v in brushes.items())
        return cls(palette, *(MappingProxyType(d) for d in
                   (effective, indices, display, brushes)), frozenset(unknown), dynamic)


def css_colors(runtime):
    """Override only explicit Win95 controls. Leave unrelated GTK widgets alone."""
    from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
    from win95lx.shell.scrollbar_colors import css as scrollbar_css
    if runtime.values['colors']==DEFAULT_COLORS:
        return scrollbar_css(runtime)
    c={k:'#%02x%02x%02x'%runtime.display_color(k) for k in runtime.values['colors']}
    return ('''
.win95-accessory-frame, .win95-file, .win95-native-file {{
    background-color:{ButtonFace}; color:{ButtonText};
}}
.win95-accessory-frame, .win95-file button, .win95-app-menu {{
    border-color:{ButtonHilight} {ButtonDkShadow} {ButtonDkShadow} {ButtonHilight};
}}
.win95-file button {{background-color:{ButtonFace};color:{ButtonText};}}
.win95-file entry, .win95-native-file entry, .win95-file treeview, .win95-native-file treeview {{
    background-color:{Window};color:{WindowText};
}}
.win95-app-menu, .win95-app-menubar {{
    background-color:{Menu};color:{MenuText};
}}
.win95-app-menubar > menuitem:hover, .win95-app-menu > menuitem:hover,
.win95-file treeview:selected, .win95-native-file treeview:selected,
.win95-file entry selection, .win95-native-file entry selection {{
    background-color:{Hilight};color:{HilightText};
}}
.win95-app-menu > menuitem:disabled, .win95-file button:disabled {{color:{GrayText};}}
.win95-app-menu > separator {{background-color:{ButtonShadow};}}
.win95-file .caption {{background-color:{ActiveTitle};color:{TitleText};}}
'''.format(**c)).encode('ascii')+scrollbar_css(runtime)

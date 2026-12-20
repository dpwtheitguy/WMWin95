"""Persist Win95LX rendering preferences independently of the guest's X11 depth."""

from dataclasses import asdict, dataclass
from functools import lru_cache
import json

PALETTES = ('16 Color', '256 Color', 'High Color (16 bit)', 'True Color (24 bit)')
FONT_SIZES = ('Small Fonts', 'Large Fonts', 'Other...')


@dataclass(frozen=True)
class DisplayPreferences:
    palette: int = 1
    dpi: int = 96
    tray: bool = False

    @classmethod
    def load(cls, path):
        try:
            settings = cls(**json.loads(path.read_text()))
            if (type(settings.palette) is int and 0 <= settings.palette < len(PALETTES)
                    and type(settings.dpi) is int and 96 <= settings.dpi <= 120
                    and type(settings.tray) is bool):
                return settings
        except (OSError, ValueError, TypeError):
            pass
        return cls()

    def save(self, path):
        # Use the same unique, mode-preserving staging as system appearance.
        from win95lx.control_panel.theme_appearance import _replace_appearance_bytes
        _replace_appearance_bytes(path, (json.dumps(asdict(self))+'\n').encode('utf-8'))


def display_file(path):
    """Keep absent, malformed and noncanonical preferences distinct."""
    import stat
    try:
        meta = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(meta.st_mode):
        raise OSError('Display settings must be a regular file.')
    return path.read_bytes(),stat.S_IMODE(meta.st_mode)


def restore_display_file(path, stored):
    """A pre-replacement failure needs no second write on a full disk."""
    if display_file(path) == stored:
        return
    if stored is None:
        path.unlink(missing_ok=True)
        return
    from win95lx.control_panel.theme_appearance import _replace_appearance_bytes
    data, mode = stored
    _replace_appearance_bytes(path, data)
    path.chmod(mode)


def color_surface(surface, palette):
    """Apply the selected palette to an entire opaque rendered surface."""
    import cairo
    from array import array

    if palette == 3:
        return surface
    width, height = surface.get_width(), surface.get_height()
    if palette == 2:
        converted = cairo.ImageSurface(cairo.FORMAT_RGB16_565, width, height)
        context = cairo.Context(converted)
        context.set_source_surface(surface, 0, 0)
        context.paint()
        return converted
    from win95lx.assets.native_palette import convert
    accelerated=convert(surface,palette)
    if accelerated is not None:return accelerated
    surface.flush()
    values = array('I')
    values.frombytes(surface.get_data())
    unique = set(values)
    if palette == 1 and len(unique) <= 256:
        return surface
    if palette == 0:
        mapping = {value: packed_color(nearest_vga((value>>20)&15,(value>>12)&15,(value>>4)&15))
                   for value in unique}
    else:
        mapping = {value: packed_color(color_256(value)) for value in unique}
    pixels = array('I',(mapping[value] for value in values))
    return cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_RGB24, width, height)


def packed_color(color):
    red,green,blue = color
    return red<<16 | green<<8 | blue


@lru_cache(maxsize=65536)
def color_256(value):
    color = (value>>16&255,value>>8&255,value&255)
    if color in VGA:
        return color
    # Reserve the classic UI colors, with a 216-color cube and a gray ramp.
    cube = tuple(round(channel/51)*51 for channel in color)
    gray = round(sum(color)/3/255*23)*255//23
    options = (*VGA,cube,(gray,gray,gray))
    return min(options,key=lambda candidate:sum((before-after)**2 for before,after in zip(color,candidate)))


def install_palette_filter(widget, preferences, *, qualified_regions=None, begin_frame=None):
    """Quantize GTK accessory/dialog contents after children have rendered."""
    import cairo,math
    # Owned popup windows share the live provider, not a copied palette value.
    widget.win95_palette_preferences=preferences
    state = []

    def before(_widget, context):
        if begin_frame is not None:begin_frame()
        palette = preferences()
        state.append(palette)
        if palette != 3:
            context.push_group()
        return False

    def after(_widget, context):
        palette = state.pop()
        if palette == 3:
            return False
        pattern = context.pop_group()
        left=top=0;full_width=width=widget.get_allocated_width();full_height=height=widget.get_allocated_height()
        if palette in(0,2):
            # These conversions are pointwise. Avoid quantizing a full window
            # for a caret-sized GTK damage clip. The256-color path retains its
            # whole-surface color-count and qualified-region semantics.
            x1,y1,x2,y2=context.clip_extents()
            if x1>=x2 or y1>=y2:return False
            # Retain neighboring samples used when Cairo filters a scaled
            # source. A tight crop changes edge interpolation into transparency.
            left=max(0,min(width,math.floor(x1)-2));top=max(0,min(height,math.floor(y1)-2))
            right=max(left,min(width,math.ceil(x2)+2));bottom=max(top,min(height,math.ceil(y2)+2))
            width=right-left;height=bottom-top
            if not width or not height:return False
        image = cairo.ImageSurface(cairo.FORMAT_RGB24,width,height)
        canvas = cairo.Context(image)
        canvas.translate(-left,-top)
        canvas.set_source(pattern)
        canvas.paint()
        converted=color_surface(image,palette)
        if qualified_regions is not None:
            from win95lx.assets.qualified_surface import preserve_qualified
            converted=preserve_qualified(converted,palette,qualified_regions(),original=image)
        if(left,top,width,height)!=(0,0,full_width,full_height):
            # Keep Cairo's original source geometry and sampling phase,
            # including RGB565 edge rounding under fractional scaling. Only
            # damage pixels were quantized; untouched group pixels are black.
            frame=cairo.ImageSurface(converted.get_format(),full_width,full_height)
            frame_context=cairo.Context(frame)
            frame_context.set_source_surface(converted,left,top)
            frame_context.rectangle(left,top,width,height);frame_context.fill()
            converted=frame
        context.set_source_surface(converted,0,0)
        context.paint()
        return False

    widget.connect('draw',before)
    widget.connect_after('draw',after)


VGA = ((0,0,0),(128,0,0),(0,128,0),(128,128,0),
       (0,0,128),(128,0,128),(0,128,128),(192,192,192),
       (128,128,128),(255,0,0),(0,255,0),(255,255,0),
       (0,0,255),(255,0,255),(0,255,255),(255,255,255))


@lru_cache(maxsize=4096)
def nearest_vga(red, green, blue):
    return min(VGA, key=lambda color: sum((sample*17-value)**2
                                         for sample,value in zip((red,green,blue),color)))

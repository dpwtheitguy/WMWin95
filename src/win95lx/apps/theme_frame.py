"""Desktop Themes 4.40 frame. Roles are measured per coordinate, never by RGB."""
import zlib

import cairo


# Serialized in Win32 GetSysColor order (not AppearanceProvider export order).
SYSTEM_COLORS = tuple(
    'Scrollbar Background ActiveTitle InactiveTitle Menu Window WindowFrame '
    'MenuText WindowText TitleText ActiveBorder InactiveBorder AppWorkspace '
    'Hilight HilightText ButtonFace ButtonShadow GrayText ButtonText '
    'InactiveTitleText ButtonHilight ButtonDkShadow ButtonLight InfoText InfoWindow'.split()
)
SIZE = (591, 451)
FIXED = 254


class RoleFrame:
    """Prepare A8 coverage once and cache the last palette's complete frame."""

    def __init__(self, original, size, cells, *, required_roles=(2,9)):
        self.size = size
        w, h = size
        codes = set(cells) - {FIXED}
        try:required=set(required_roles)
        except TypeError:raise ValueError('Invalid dialog color roles.')from None
        if ((original.get_width(), original.get_height()) != size or len(cells) != w * h
                or not required or any(type(code)is not int for code in required)
                or not required.issubset(range(len(SYSTEM_COLORS)))
                or not codes.issubset(range(len(SYSTEM_COLORS))) or not required <= codes):
            raise ValueError('Invalid dialog color roles.')
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
        padding = bytes([FIXED]) * (stride - w)
        padded = b''.join(cells[i:i + w] + padding for i in range(0, len(cells), w))
        self.masks = {}
        for code in sorted(codes):
            lookup = bytearray(256)
            lookup[code] = 255
            alpha = bytearray(padded.translate(lookup))
            self.masks[SYSTEM_COLORS[code]] = cairo.ImageSurface.create_for_data(
                alpha, cairo.FORMAT_A8, w, h, stride)
        self.original = original
        self._key = self._surface = None

    def surface(self, palette, active, *, state=None):
        # Inactive title roles apply to the physical caption only. Preserve
        # active and inactive sample windows within the live preview.
        key = (tuple(tuple(palette[name]) for name in SYSTEM_COLORS), active, state)
        if key == self._key:
            return self._surface
        surface = cairo.ImageSurface(cairo.FORMAT_RGB24, *self.size)
        ctx = cairo.Context(surface)
        ctx.set_source_surface(self.original)
        ctx.paint()
        self.coverage = None
        if state is not None and state.dynamic:
            self.coverage = cairo.ImageSurface(cairo.FORMAT_A8, *self.size)
            tags = cairo.Context(self.coverage)
            # win95lx-theme-allow[color]: because this A8 coverage mask uses white alpha tags, not a visible themed surface.
            tags.set_source_rgb(1,1,1)
        def set_role(name):
            value = state.brushes[name] if state is not None else palette[name]
            if isinstance(value,cairo.Pattern):ctx.set_source(value)
            else:ctx.set_source_rgb(*(v / 255 for v in value))
        for name, mask in self.masks.items():
            if self.coverage is not None and name not in state.unqualified:
                tags.mask_surface(mask,0,0)
            set_role(name)
            ctx.mask_surface(mask, 0, 0)
        if not active:
            ctx.rectangle(3, 3, self.size[0]-6, 18)
            ctx.clip()
            for name in ('ActiveTitle', 'TitleText'):
                role = 'InactiveTitle' if name == 'ActiveTitle' else 'InactiveTitleText'
                set_role(role)
                ctx.mask_surface(self.masks[name], 0, 0)
        self._surface = surface
        self._key = key
        return surface


class ThemeFrame(RoleFrame):
    def __init__(self, assets, original):
        w, h = SIZE
        if (original.get_width(), original.get_height()) != SIZE:
            raise ValueError('The Desktop Themes frame must be 591 by 451 pixels.')
        data = (assets / 'themes-main-roles.bin.zlib').read_bytes()
        decoder = zlib.decompressobj()
        cells = decoder.decompress(data, w * h + 1)
        if (len(cells) != w * h or not decoder.eof or decoder.unused_data
                or 1 not in cells):
            raise ValueError('Invalid Desktop Themes semantic role map.')
        super().__init__(original, SIZE, cells)

    def wallpaper(self, ctx, image):
        """Only the measured desktop behind sample icons/windows is transparent."""
        ctx.save()
        ctx.rectangle(16, 70, 392, 332)
        ctx.clip()
        ctx.set_source(image)
        ctx.mask_surface(self.masks['Background'], 0, 0)
        ctx.restore()

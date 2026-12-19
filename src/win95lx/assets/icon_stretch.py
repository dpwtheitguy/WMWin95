"""Measured Win95 8-bit DrawIconEx icon-plane stretch, not RGBA interpolation.

The 16→20 color and mask rows have different native sample maps. Preserve the
AND mask and XOR palette index separately: interpolating PNG alpha loses real
background-dependent fringe pixels. Other source/destination sizes and source
colors require their own native qualification.
"""
from dataclasses import dataclass,field
from win95lx.control_panel.display_preferences import VGA

_IDENTITY=tuple(range(16))
_COLOR_X=(0,1,1,2,3,4,5,5,6,7,8,9,9,10,11,12,13,13,14,15)
_COLOR_Y=(0,1,2,2,3,4,5,6,6,7,8,9,10,10,11,12,13,14,14,15)
_MASK_X=_COLOR_X
_MASK_Y=_COLOR_X
_INDEX={color:(n if n<8 else n+240)for n,color in enumerate(VGA)}


@dataclass(frozen=True)
class PreparedIcon:
    size:int
    and_mask:bytes
    xor_indices:bytes

    def __post_init__(self):
        if type(self.size)is not int or self.size not in(16,20):raise ValueError('Unqualified icon size.')
        if type(self.and_mask)is not bytes or type(self.xor_indices)is not bytes:
            raise TypeError('Immutable icon planes are required.')
        if len(self.and_mask)!=self.size*self.size or len(self.xor_indices)!=self.size*self.size:
            raise ValueError('Incomplete icon planes.')
        if any(n not in(0,255)for n in self.and_mask)or any(n not in _INDEX.values()for n in self.xor_indices):
            raise ValueError('Unqualified icon plane values.')

    def composite_indices(self,background_index):
        """8-bit SRCAND then SRCINVERT; never XOR physical RGB channels."""
        if type(background_index)is not int or not 0<=background_index<256:
            raise ValueError('A physical background palette index is required.')
        return bytes((background_index&mask)^color for mask,color in zip(self.and_mask,self.xor_indices))

    def rgb(self,background_index,palette):
        """Resolve through an explicit256-entry physical display palette.

        The caller owns palette realization/provenance. No assumed color is
        substituted for unused, dynamically assigned or picture-owned entries.
        Returned bytes are physical RGB, not logical colors for re-quantization.
        """
        if not isinstance(palette,(tuple,list))or len(palette)!=256:raise ValueError('A complete physical palette is required.')
        if any(not isinstance(c,(tuple,list))or len(c)!=3 or any(type(v)is not int or not 0<=v<=255 for v in c)for c in palette):
            raise ValueError('Invalid physical palette entry.')
        return bytes(v for i in self.composite_indices(background_index)for v in palette[i])


    def resolve(self,background_index,palette):
        """Prepare a qualified opaque sprite once, outside paint callbacks.

        Palette ownership and native profile validation belong to the producer.
        Re-resolve when the background index or any palette entry changes.
        """
        from win95lx.assets.qualified_surface import PreparedQualifiedSurface,INDEXED_ART
        data=PreparedQualifiedSurface(self.size,self.size,self.rgb(background_index,palette),bytes([INDEXED_ART])*(self.size*self.size))
        return ResolvedIcon(data)


@dataclass(frozen=True)
class ResolvedIcon:
    prepared:object
    _surface:object=field(init=False,repr=False,compare=False)
    _mask:object=field(init=False,repr=False,compare=False)
    _pixels:object=field(init=False,repr=False,compare=False)
    _coverage:object=field(init=False,repr=False,compare=False)

    def __post_init__(self):
        import cairo
        from win95lx.assets.qualified_surface import PreparedQualifiedSurface,INDEXED_ART
        p=self.prepared
        if type(p)is not PreparedQualifiedSurface or p.width!=p.height or p.width not in(16,20)or set(p.operations)!={INDEXED_ART}:
            raise ValueError('A fully resolved indexed icon sprite is required.')
        pixels=bytearray(p._argb);stride=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,p.width);coverage=bytearray([255])*(stride*p.height)
        object.__setattr__(self,'_pixels',pixels);object.__setattr__(self,'_coverage',coverage)
        object.__setattr__(self,'_surface',cairo.ImageSurface.create_for_data(pixels,cairo.FORMAT_ARGB32,p.width,p.height))
        object.__setattr__(self,'_mask',cairo.ImageSurface.create_for_data(coverage,cairo.FORMAT_A8,p.width,p.height,stride))

    def get_width(self):return self.prepared.width
    def get_height(self):return self.prepared.height
    def paint(self,p,x,y):
        from win95lx.assets.live_regions import LiveContext
        if any(type(n)is not int for n in(x,y)):raise ValueError('Icon placement requires integer pixels.')
        if isinstance(p.cr,LiveContext):p.cr.register(self._surface,self._mask)
        p.image(self._surface,x,y)


def prepare(pixels,*,source_size=16,size=20):
    """Prepare decoded original icon-DIB pixels outside drawing.

    Input is bitmap.icon_dib's XOR RGB + binary AND-derived alpha. Ordinary PNG
    alpha/transparent RGB cannot establish those original raster-operation bits.
    The current native evidence covers16×16 stock-VGA sources at16 and20px.
    """
    if type(source_size)is not int or source_size!=16 or type(size)is not int or size not in(16,20):
        raise ValueError('This source/destination icon size is not qualified.')
    if not isinstance(pixels,(tuple,list))or len(pixels)!=256:raise ValueError('An original16px icon plane is required.')
    for p in pixels:
        if not isinstance(p,(tuple,list))or len(p)!=4 or any(type(v)is not int or not 0<=v<=255 for v in p)or p[3]not in(0,255):
            raise ValueError('Invalid original icon-DIB pixel.')
        if tuple(p[:3])not in _INDEX:raise ValueError('This source icon palette is not qualified.')
    cx,cy,mx,my=(_IDENTITY,)*4 if size==16 else(_COLOR_X,_COLOR_Y,_MASK_X,_MASK_Y)
    mask=bytes(255 if pixels[my[y]*16+mx[x]][3]==0 else 0 for y in range(size)for x in range(size))
    color=bytes(_INDEX[tuple(pixels[cy[y]*16+cx[x]][:3])]for y in range(size)for x in range(size))
    return PreparedIcon(size,mask,color)

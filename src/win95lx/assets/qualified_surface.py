"""Opt-in operation-qualified pixels surviving the legacy whole-window filter.

Producers resolve logical palettes/DAC/brush patterns before constructing this
object. A nonzero tag asserts that exact opaque pixel's operation is qualified;
zero keeps legacy conversion. This boundary does not infer semantics from RGB.
"""
from dataclasses import dataclass,field
import sys

UNQUALIFIED=0
INDEXED_ART=1
NEAREST_DEFAULT=2
PALETTE_RGB=3
MEASURED_RGB_BRUSH=4
OPERATIONS=frozenset((UNQUALIFIED,INDEXED_ART,NEAREST_DEFAULT,PALETTE_RGB,MEASURED_RGB_BRUSH))

@dataclass(frozen=True)
class PreparedQualifiedSurface:
    width:int
    height:int
    rgb:bytes
    operations:bytes
    _argb:bytes=field(init=False,repr=False,compare=False)
    def __post_init__(self):
        if type(self.width)is not int or type(self.height)is not int or not 0<self.width<=4096 or not 0<self.height<=4096:raise ValueError('Invalid qualified surface size.')
        if not isinstance(self.rgb,bytes)or not isinstance(self.operations,bytes):raise TypeError('Qualified surfaces require immutable bytes.')
        if len(self.rgb)!=self.width*self.height*3 or len(self.operations)!=self.width*self.height:raise ValueError('Invalid qualified surface data.')
        if any(tag not in OPERATIONS for tag in self.operations):raise ValueError('Unknown qualified pixel operation.')
        argb=bytearray(self.width*self.height*4);little=sys.byteorder=='little'
        for index,operation in enumerate(self.operations):
            if operation:
                r,g,b=self.rgb[index*3:index*3+3]
                argb[index*4:index*4+4]=bytes((b,g,r,255))if little else bytes((255,r,g,b))
        object.__setattr__(self,'_argb',bytes(argb))

@dataclass(frozen=True)
class PreparedRegion:
    surface:PreparedQualifiedSurface
    x:int
    y:int
    def __post_init__(self):
        if type(self.surface)is not PreparedQualifiedSurface or type(self.x)is not int or type(self.y)is not int:raise TypeError('Invalid qualified region.')


def preserve_qualified(surface,palette,regions,*,original=None):
    """Copy qualified opaque pixels onto a fresh final 256-color surface.

    Region order is painter order, bounds clip, holes never overwrite, and the
    caller's filtered surface remains untouched. Other display modes are legacy.
    No file access, palette building, or color-count decisions occur here.
    """
    if palette!=1:return surface
    regions=tuple(regions)
    from win95lx.assets.live_regions import LiveRegion
    if any(type(region)not in (PreparedRegion,LiveRegion) for region in regions):raise TypeError('Unprepared qualified region.')
    if not regions:return surface
    import cairo
    width,height=surface.get_width(),surface.get_height()
    result=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height)
    context=cairo.Context(result);context.set_source_surface(surface,0,0);context.paint();result.flush()
    for region in regions:
        if type(region)is LiveRegion:
            if original is None:raise ValueError('Missing unconverted live source.')
            region.restore(context,original)
            continue
        prepared=region.surface
        # Preparation resolved color+coverage once; warm painting uses Cairo's
        # clipped opaque/transparent blit rather than walking Python pixels.
        overlay=cairo.ImageSurface.create_for_data(bytearray(prepared._argb),cairo.FORMAT_ARGB32,prepared.width,prepared.height)
        context.set_source_surface(overlay,region.x,region.y);context.paint()
    result.flush();return result

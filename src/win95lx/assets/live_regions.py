"""Painter-order operation coverage for live 96-dpi window composites.

Only explicitly resolved system roles set a tag. Later ordinary artwork removes
it according to actual source coverage. No color matching or frame readback.
"""
import cairo

_OPAQUE = bytes(255)+b'\xff'


class LiveRegion:
    def __init__(self,width,height,*,origin=(0,0)):
        if not isinstance(origin,tuple)or len(origin)!=2 or any(type(n)is not int for n in origin):
            raise ValueError('A live region needs an integer device origin.')
        self.x,self.y=origin
        self.mask=cairo.ImageSurface(cairo.FORMAT_A8,width,height)

    def restore(self,ctx,original):
        # A partially composited pixel has no proven opaque provenance.
        self.mask.flush()
        data=self.mask.get_data()
        data[:]=bytes(data).translate(_OPAQUE)
        self.mask.mark_dirty()
        ctx.set_source_surface(original,0,0)
        ctx.mask_surface(self.mask,self.x,self.y)


class LiveContext:
    """Mirror coverage on an A8 plane using Cairo's paths, transforms and clips."""
    def __init__(self,ctx,width,height,*,origin=(0,0)):
        self.native=ctx
        self.region=LiveRegion(width,height,origin=origin)
        self.tags=cairo.Context(self.region.mask)
        self.tags.set_antialias(ctx.get_antialias())
        self.tags.set_fill_rule(ctx.get_fill_rule())
        self._tag=False
        self._sources=[]
        self._masks={}
        self._image=None
        # Keep the inner glyph loop on the native rectangle method.
        self.rectangle=ctx.rectangle

    def __getattr__(self,key):
        return getattr(self.native,key)

    def register(self,surface,mask):
        self._masks[surface]=mask

    def save(self):
        self.native.save()
        self.tags.save()
        self._sources.append((self._tag,self._image))

    def restore(self):
        self.native.restore()
        self.tags.restore()
        self._tag,self._image=self._sources.pop()

    def set_antialias(self,mode):
        self.native.set_antialias(mode)
        self.tags.set_antialias(mode)

    def set_fill_rule(self,rule):
        self.native.set_fill_rule(rule)
        self.tags.set_fill_rule(rule)

    def _path(self):
        self.tags.set_matrix(self._matrix())
        self.tags.append_path(self.native.copy_path())

    def _matrix(self):
        m=self.native.get_matrix()
        return cairo.Matrix(m.xx,m.yx,m.xy,m.yy,m.x0-self.region.x,m.y0-self.region.y)

    def clip(self):
        self._path()
        self.tags.clip()
        self.native.clip()

    def reset_clip(self):
        self.native.reset_clip()
        self.tags.reset_clip()

    def set_source_rgb(self,*rgb):
        self._tag=False
        self._image=None
        self.native.set_source_rgb(*rgb)

    def set_source_rgba(self,*rgba):
        self._tag=False
        self._image=None
        self.native.set_source_rgba(*rgba)

    def set_source_surface(self,surface,x=0,y=0):
        self._tag=False
        self._image=(self._masks[surface],x,y) if surface in self._masks else None
        self.native.set_source_surface(surface,x,y)

    def set_source(self,source):
        self._tag=False
        self._image=None
        self.native.set_source(source)

    def qualify(self):
        self._tag=True

    def _coverage(self):
        self.tags.set_matrix(self._matrix())
        self.tags.set_operator(cairo.OPERATOR_OVER if self._tag else cairo.OPERATOR_DEST_OUT)
        self.tags.set_source(self.native.get_source())

    def paint(self):
        self._coverage()
        self.tags.paint()
        if self._image is not None:
            mask,x,y=self._image
            self.tags.set_operator(cairo.OPERATOR_OVER)
            self.tags.set_source_surface(mask,x,y)
            self.tags.paint()
        self.native.paint()

    def mask_surface(self,mask,x=0,y=0):
        self._coverage()
        self.tags.mask_surface(mask,x,y)
        self.native.mask_surface(mask,x,y)

    def fill(self):
        self._path()
        self._coverage()
        self.tags.fill()
        self.native.fill()

    def fill_preserve(self):
        self._path()
        self._coverage()
        self.tags.fill()
        self.native.fill_preserve()

    def stroke(self):
        self._path()
        self._coverage()
        self.tags.set_line_width(self.native.get_line_width())
        self.tags.set_line_cap(self.native.get_line_cap())
        self.tags.set_line_join(self.native.get_line_join())
        self.tags.set_dash(*self.native.get_dash())
        self.tags.stroke()
        self.native.stroke()


def tagged_context(ctx,width,height,state):
    return LiveContext(ctx,width,height) if state is not None and state.dynamic else ctx


def present(source,converted,palette,ctx):
    if converted is source or not isinstance(ctx,LiveContext):
        return converted
    from win95lx.assets.qualified_surface import preserve_qualified
    return preserve_qualified(converted,palette,(ctx.region,),original=source)

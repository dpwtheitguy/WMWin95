"""Shared classic controls drawn on integer pixels with original bitmap glyphs."""
import cairo
from dataclasses import dataclass
from functools import lru_cache
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS, RoleRGB
from win95lx.assets.live_regions import LiveContext
FACE=(192,192,192);LIGHT=(255,255,255);SHADOW=(128,128,128);BLACK=(0,0,0);NAVY=(0,0,128);TEAL=(0,128,128)
@dataclass(frozen=True)
class CaptionGlyph:
    """Prepared normal-state control glyph; coordinates include its button box.

    Source/API provenance is established by the private asset preparation gate.
    A glyph is not resized into a different native control rectangle.
    """
    symbol:str
    width:int
    height:int
    points:tuple
    def __post_init__(self):
        if (self.symbol not in ('close','minimize','maximize','restore')
                or any(type(n)is not int or not 6<=n<=128 for n in (self.width,self.height))
                or not isinstance(self.points,tuple)):
            raise ValueError('Invalid prepared caption glyph.')
        for point in self.points:
            if (not isinstance(point,tuple)or len(point)!=2
                    or any(type(n)is not int for n in point)
                    or not 0<=point[0]<self.width or not 0<=point[1]<self.height):
                raise ValueError('Caption glyph exceeds its control bounds.')


@lru_cache(maxsize=8)
def drag_mask(width,height):
    stride=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,width)
    pixels=bytearray(stride*height)
    for y in range(height):
        for x in range(width):
            pixels[y*stride+x]=255 if (x+y)%2==0 else 0
    return cairo.ImageSurface.create_for_data(pixels,cairo.FORMAT_A8,width,height,stride)


@lru_cache(maxsize=128)
def selected_icon_mask(image,phase=0):
    """Cache static asset alpha/checker masks; offset IE4 folder art uses phase1.

    Callers must supply immutable icon surfaces. A newly loaded asset gets a
    new key; the bounded cache does not retain every explored file thumbnail.
    If a caller deliberately changes source alpha, clear this cache first.
    """
    import sys
    if type(phase)is not int or phase not in(0,1):raise ValueError('Icon selection phase must be0 or1.')
    width,height=image.get_width(),image.get_height();stride=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,width)
    mask=bytearray(stride*height);data=image.get_data();source_stride=image.get_stride()
    for yy in range(height):
        for xx in range(width):
            alpha=255 if image.get_format()==cairo.FORMAT_RGB24 else data[yy*source_stride+xx*4+(3 if sys.byteorder=='little' else 0)]
            if (xx+yy)%2==phase:mask[yy*stride+xx]=alpha if isinstance(alpha,int)else alpha[0]
    return cairo.ImageSurface.create_for_data(mask,cairo.FORMAT_A8,width,height,stride)


def uses_standard_colors(*roles):
    return all(appearance.color(role)==tuple(DEFAULT_COLORS[role]) for role in roles)


def menu_frame(p,x,y,width,height):
    """A three-pixel 3D rim encloses the distinct system menu surface."""
    p.window_frame(x,y,width,height)
    p.fill(x+3,y+3,width-6,height-6,'Menu')


def widget_painter(widget,cr,font,*,indexed_art=False,bounds=None):
    """Collect only known paint operations in a bounded child-device plane.

    Prepared indexed art can retain device colors after returning to the stock
    theme, so its callers also collect when the current state is not dynamic.
    This is not a widget-rectangle exemption: ordinary later paint still clears
    the corresponding coverage. Callers must not overlap independent planes
    with later unqualified child overlays.
    """
    owner=widget.get_toplevel()
    register=getattr(owner,'win95_register_qualified_region',None)
    state=appearance.color_state
    m=cr.get_matrix()
    width,height=widget.get_allocated_width(),widget.get_allocated_height()
    bx=by=0
    if bounds is not None:
        if (not isinstance(bounds,tuple)or len(bounds)!=4
                or any(type(v)is not int for v in bounds)):
            raise ValueError('A child paint region needs integer local bounds.')
        bx,by,bw,bh=bounds
        if min(bx,by)<0 or min(bw,bh)<1 or bx+bw>width or by+bh>height:
            raise ValueError('Child paint region exceeds its widget.')
        width,height=bw,bh
    if (state is not None and(state.dynamic or indexed_art)and callable(register)
            and width>0 and height>0 and(m.xx,m.yx,m.xy,m.yy)==(1,0,0,1)
            and m.x0==int(m.x0)and m.y0==int(m.y0)):
        cr=LiveContext(cr,width,height,origin=(int(m.x0)+bx,int(m.y0)+by))
        register(cr.region)
    return Painter(cr,font)


class Painter:
    def __init__(self,cr,font):self.cr=cr;self.font=font;cr.set_antialias(cairo.ANTIALIAS_NONE)
    def source(self,color,*,brush=False):
        role=color if isinstance(color,str) else color.role if isinstance(color,RoleRGB) else None
        state=appearance.color_state
        if role is None or state is None:
            rgb=appearance.color(role) if role is not None else color
            self.cr.set_source_rgb(*(v/255 for v in rgb))
            return
        value=state.brushes[role] if brush else state.display[role]
        if isinstance(value,tuple):self.cr.set_source_rgb(*(v/255 for v in value))
        else:self.cr.set_source(value)
        if isinstance(self.cr,LiveContext) and role not in state.unqualified:
            self.cr.qualify()

    def fill(self,x,y,w,h,color):
        self.source(color,brush=True);self.cr.rectangle(int(x),int(y),int(w),int(h));self.cr.fill()
    def selected_image(self,image,x,y,*,phase=0):
        self.image(image,x,y)
        self.cr.save();self.source('Hilight');self.cr.mask_surface(selected_icon_mask(image,phase),x,y);self.cr.restore()

    def text(self,text,x,y,color=BLACK,bold=False,role=None):
        font=appearance.font(role,self.font) if role else self.font
        self.source(color)
        for char in text:
            width,points=font.glyph(char)
            for xx,yy in points:self.cr.rectangle(int(x+xx),int(y+yy),2 if bold else 1,1)
            x+=width+int(bold)
        self.cr.fill()
    def menu_text(self,label,x,y,color='MenuText',mnemonic=None,*,underline_y=None):
        font=appearance.font('menu',self.font)
        self.text(label,x,y,color,role='menu')
        if mnemonic is not None and mnemonic != '':
            index=mnemonic if isinstance(mnemonic,int) else label.casefold().find(mnemonic.casefold())
            if 0<=index<len(label):
                line=min(getattr(font,'height',13)-1,12)if underline_y is None else underline_y
                self.fill(x+font.width(label[:index]),y+line,font.width(label[index]),1,color)

    def bevel(self,x,y,w,h,sunken=False):
        self.fill(x,y,w,h,'ButtonFace')
        a,b=('ButtonShadow','ButtonHilight') if sunken else ('ButtonHilight','ButtonDkShadow')
        self.fill(x,y,w,1,a);self.fill(x,y,1,h,a);self.fill(x+w-1,y,1,h,b);self.fill(x,y+h-1,w,1,b)
        if not sunken and w>3 and h>3:
            self.fill(x+1,y+1,w-3,1,'ButtonLight')
            self.fill(x+1,y+1,1,h-3,'ButtonLight')
        if not sunken:self.fill(x+w-2,y+1,1,h-2,'ButtonShadow');self.fill(x+1,y+h-2,w-2,1,'ButtonShadow')
    def window_frame(self, x, y, width, height):
        self.fill(x, y, width, height, 'ButtonFace')
        self.fill(x,y,width,1,'ButtonLight')
        self.fill(x,y,1,height,'ButtonLight')
        self.fill(x+1, y+1, width-2, 1, 'ButtonHilight')
        self.fill(x+1, y+1, 1, height-2, 'ButtonHilight')
        self.fill(x+width-2, y+1, 1, height-2, 'ButtonShadow')
        self.fill(x+1, y+height-2, width-2, 1, 'ButtonShadow')
        self.fill(x+width-1, y+1, 1, height-1, 'ButtonDkShadow')
        self.fill(x+1, y+height-1, width-1, 1, 'ButtonDkShadow')

    def caption_button(self, symbol, x, y, *, width=16, height=14, glyph=None):
        """Paint a caption command, keeping the established16×14 default.

        Native variable-size acceptance requires the matching prepared glyph.
        Without it, a larger frame centers the legacy glyph as a fallback;
        the return value is False for that unqualified size.
        """
        if any(type(n)is not int or not 6<=n<=128 for n in(width,height)):
            raise ValueError('Invalid caption button dimensions.')
        if glyph is not None and (type(glyph)is not CaptionGlyph
                or(glyph.symbol,glyph.width,glyph.height)!=(symbol,width,height)):
            raise ValueError('Caption glyph and command bounds differ.')
        self.cr.save();self.cr.rectangle(x,y,width,height);self.cr.clip()
        self.bevel(x, y, width, height)
        if glyph is not None:
            for xx,yy in glyph.points:self.fill(x+xx,y+yy,1,1,BLACK)
            self.cr.restore();return True
        x+=(width-16)//2;y+=(height-14)//2
        if symbol == 'minimize':
            self.fill(x+4, y+9, 6, 2, 'ButtonText')
        elif symbol == 'maximize':
            self.fill(x+3, y+2, 9, 9, 'ButtonText')
            self.fill(x+4, y+4, 7, 6, 'ButtonFace')
        elif symbol == 'restore':
            self.fill(x+5, y+2, 6, 6, 'ButtonText')
            self.fill(x+6, y+4, 4, 3, 'ButtonFace')
            self.fill(x+3, y+5, 6, 6, 'ButtonText')
            self.fill(x+4, y+7, 4, 3, 'ButtonFace')
        else:
            for row, offset in enumerate((0, 1, 2, 3, 2, 1, 0)):
                self.fill(x+4+offset, y+3+row, 2, 1, 'ButtonText')
                self.fill(x+10-offset, y+3+row, 2, 1, 'ButtonText')
        self.cr.restore()
        return(width,height)==(16,14)

    def button(self,label,x,y,w,h,pressed=False,default=False):
        if default:self.fill(x-1,y-1,w+2,h+2,'ButtonDkShadow')
        self.bevel(x,y,w,h,pressed);tx=x+(w-self.font.width(label))//2+int(pressed);self.text(label,tx,y+(h-self.font.height)//2+int(pressed),'ButtonText')
    def toolbar_band_edges(self,width,height,raised_width,top_extent=None,bottom_extent=None):
        if top_extent is not None and top_extent<width:
            self.fill(top_extent,0,width-top_extent,1,'ButtonFace')
        if bottom_extent is not None and bottom_extent<width:
            self.fill(bottom_extent,height-1,width-bottom_extent,1,'ButtonFace')
        self.fill(raised_width-2,1,1,height-2,'ButtonShadow')
        self.fill(raised_width-1,1,1,height-2,'ButtonHilight')

    def drag_image(self,surface,x,y):
        self.cr.save()
        self.cr.set_source_surface(surface,int(x),int(y))
        self.cr.mask_surface(drag_mask(surface.get_width(),surface.get_height()),int(x),int(y))
        self.cr.restore()

    def image(self,surface,x,y):self.cr.set_source_surface(surface,int(x),int(y));self.cr.paint()

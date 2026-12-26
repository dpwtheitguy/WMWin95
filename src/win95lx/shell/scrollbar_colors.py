"""Theme roles for GTK scrollbar gadgets; prepared only on appearance changes."""
from base64 import b64encode
from functools import lru_cache
import struct
import zlib

ROOTS = ('scrollbar.win95-app-scrollbar', '.win95-scrollbars scrollbar',
         'scrollbar.notepad-scrollbar', '.win95-wordpad scrollbar',
         '.win95-file scrollbar', '.win95-native-file scrollbar')
WHITE_TRACKS = ROOTS[2:]


def draw_thumb(p, x, y, width, height):
    """Paint the existing GTK CSS thumb box as explicit device-color roles.

    Keep its allocation, range and input owned by GtkRange. Explicit operations
    allow the final256-color compositor to preserve these colors without
    exempting the scrollbar or neighbouring document pixels from conversion.
    """
    def fill(x,y,w,h,role):
        if w>0 and h>0:
            p.source(role);p.cr.rectangle(x,y,w,h);p.cr.fill()
    fill(x,y,width,height,'ButtonFace')
    fill(x,y,width,1,'ButtonHilight');fill(x,y,1,height,'ButtonHilight')
    fill(x+width-1,y,1,height,'ButtonDkShadow');fill(x,y+height-1,width,1,'ButtonDkShadow')
    fill(x+width-2,y+1,1,height-2,'ButtonShadow')
    fill(x+1,y+height-2,width-2,1,'ButtonShadow')


def draw_stepper(p,x,y,width,height,*,vertical,forward,disabled=False,pressed=False):
    """A role-painted stepper using the shared native integer arrow raster."""
    draw_thumb(p,x,y,width,height)
    def fill(x,y,w,h,role):
        p.source(role);p.cr.rectangle(x,y,w,h);p.cr.fill()
    if pressed:
        fill(x,y,width,1,'ButtonShadow');fill(x,y,1,height,'ButtonShadow')
        fill(x+width-1,y,1,height,'ButtonHilight');fill(x,y+height-1,width,1,'ButtonHilight')
        fill(x+1,y+1,width-2,1,'ButtonDkShadow');fill(x+1,y+1,1,height-2,'ButtonDkShadow')
        fill(x+width-2,y+2,1,height-3,'ButtonFace');fill(x+2,y+height-2,width-3,1,'ButtonFace')
    widths=(1,3,5)if min(width,height)<=13 else(1,3,5,7)
    if forward:widths=tuple(reversed(widths))
    along=(height if vertical else width)//2-len(widths)//2+int(pressed)
    for row,length in enumerate(widths):
        across=(width if vertical else height)//2-length//2+int(pressed)
        if vertical:fill(x+across,y+along+row,length,1,'GrayText'if disabled else'ButtonText')
        else:fill(x+along+row,y+across,1,length,'GrayText'if disabled else'ButtonText')


@lru_cache(maxsize=16)
def track_image(face, light):
    """A bounded in-memory 2×2 tile, with the same phase as Cairo draw_track."""
    def chunk(kind, data):
        return struct.pack('>I', len(data))+kind+data+struct.pack('>I', zlib.crc32(kind+data))
    rows = b'\0'+bytes(light+face)+b'\0'+bytes(face+light)
    png = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>IIBBBBB',2,2,8,2,0,0,0))
           +chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
    return 'url("data:image/png;base64,'+b64encode(png).decode('ascii')+'")'


def css(runtime):
    """Override all color-bearing nodes, leaving geometry/input unchanged.

    Native editor/common-dialog white-track profiles remain explicit exceptions.
    Their color semantics are outside this thumb/button inheritance correction.
    """
    colors = {role: tuple(runtime.display_color(role)) for role in
              ('ButtonFace','ButtonHilight','ButtonDkShadow','ButtonShadow',
               'ButtonText','GrayText','Scrollbar')}
    c = {role:'#%02x%02x%02x'%rgb for role,rgb in colors.items()}
    def rule(suffix, body, roots=ROOTS):
        return ', '.join(root+suffix for root in roots)+' {'+body+'}\n'
    image = (track_image(colors['ButtonFace'],colors['ButtonHilight'])
             if colors['Scrollbar']==colors['ButtonFace'] else 'none')
    result = ''
    for node in ('',' contents',' trough'):
        result += rule(node,'background-color:{Scrollbar};background-image:'.format(**c)
                       +image+';background-repeat:repeat;background-size:2px 2px;')
    raised = ('background-color:{ButtonFace};background-image:none;'
              'border-color:{ButtonHilight} {ButtonDkShadow} {ButtonDkShadow} {ButtonHilight};'
              'box-shadow:inset -1px -1px {ButtonShadow};').format(**c)
    result += rule(' slider',raised)+rule(' button',raised+'color:{ButtonText};'.format(**c))
    result += rule(' button:disabled','color:{GrayText};'.format(**c))
    result += rule('.win95-unscrollable button','color:{GrayText};'.format(**c))
    result += rule('.win95-unscrollable slider',
                   'background:none;border-color:transparent;box-shadow:none;opacity:0;')
    result += rule(' button:active',
                   ('border-color:{ButtonShadow} {ButtonHilight} {ButtonHilight} {ButtonShadow};'
                    'box-shadow:inset 1px 1px {ButtonDkShadow};').format(**c))
    for node in ('',' contents',' trough'):
        result += rule(node,'background-color:#fff;background-image:none;',WHITE_TRACKS)
    return result.encode('ascii')

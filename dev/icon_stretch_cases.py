"""Pinned original icon-plane/reference loading for offline and owned-GTK gates."""
from pathlib import Path,PurePosixPath
import hashlib,json,struct

def verified(root,row,inputs):
    name=PurePosixPath(row['path'])
    if name.is_absolute()or '..'in name.parts:raise ValueError('Invalid reference path.')
    path=Path(root)/name
    if path.is_symlink()or not path.resolve().is_relative_to(Path(root).resolve()):raise ValueError('Redirected native input.')
    raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if digest!=row['sha256']:raise ValueError('Changed native input: '+str(path))
    inputs[str(path)]=digest;return raw


def bitmap24(raw,size=16):
    if len(raw)<54:raise ValueError('Truncated native bitmap.')
    off=struct.unpack_from('<I',raw,10)[0];header,w,h,planes,bits,compression=struct.unpack_from('<IiiHHI',raw,14)
    if raw[:2]!=b'BM'or(header,w,h,planes,bits,compression)!=(40,size,size,1,24,0)or size not in(16,20)or off<54 or off+((size*3+3)&~3)*size!=len(raw):
        raise ValueError('Expected the original bounded24-bit plane bitmap.')
    stride=(size*3+3)&~3
    return [tuple(raw[off+(size-1-y)*stride+x*3:off+(size-1-y)*stride+x*3+3][::-1])for y in range(size)for x in range(size)]


def source(case,root,inputs):
    from win95lx.assets.icon_stretch import prepare
    c=bitmap24(verified(root,case['source_color'],inputs));m=bitmap24(verified(root,case['source_mask'],inputs))
    if set(m)-{(0,0,0),(255,255,255)}:raise ValueError('Nonbinary original AND plane.')
    return prepare([pixel+(0 if mask==(255,255,255)else 255,)for pixel,mask in zip(c,m)])


def palette(case,root,inputs):
    from win95lx.control_panel.theme_preferences import native_256_component
    raw=verified(root,case['palette'],inputs)
    if len(raw)!=1024:raise ValueError('Expected256 original palette entries.')
    return [tuple(native_256_component(v)for v in raw[n:n+3])for n in range(0,1024,4)]


def metadata(case,root,inputs):
    value=json.loads(verified(root,case['metadata'],inputs))
    if(value['dpi'],value['bpp'],value['lcid'],value['os'])!=(96,8,1033,[4,0,1111]):
        raise ValueError('Native display/release conditions changed.')
    if value.get('window_icon')!={'width':16,'height':16,'bits':8}:raise ValueError('Unqualified original icon bitmap format.')
    versions={r['name']:r for r in value['versions']}
    for name in('GDI32.DLL','USER32.DLL'):
        if not versions[name]['available']or versions[name]['file_version']!=[4,0,0,950]:raise ValueError('Unqualified GDI/User component version.')
    return value


def setup_appearance(meta,assets):
    from copy import deepcopy
    from win95lx.control_panel.theme_appearance import appearance,DEFAULTS,DEFAULT_COLORS,FontLibrary,_logfont
    from win95lx.control_panel.system_colors import load_tiles
    from win95lx.apps.theme_frame import SYSTEM_COLORS
    from win95lx.assets.bitmap import BitmapFont
    from win95lx.shell.caption_glyphs import load_caption_glyphs
    appearance.font_resolver=FontLibrary(assets/'font-library')
    appearance.values=deepcopy(DEFAULTS);appearance.color_state=None;appearance.color_intent=deepcopy(DEFAULT_COLORS);appearance.tiles=load_tiles(assets/'stock-brush-tiles.json');appearance.set_stock_display(True,notify=False)
    appearance.update('colors',{name:[(value>>b)&255 for b in(0,8,16)]for name,value in zip(SYSTEM_COLORS,meta['colors'])})
    appearance.values['fonts']['caption']=_logfont(bytes.fromhex(meta['ncm_hex']),24)
    font=BitmapFont((assets/'ms-sans-serif-8.fnt').read_bytes())
    selected=appearance.font('caption',font)
    for char in 'My Computer':selected.glyph(char)
    return font,load_caption_glyphs(assets)


def prepare_caption(case,root,inputs):
    from win95lx.shell.window_caption import CaptionMetrics
    meta=metadata(case,root,inputs);image=source(case,root,inputs);colors=palette(case,root,inputs);bg=case['background_index'];role=2 if case['active']else 3
    logical=tuple((meta['colors'][role]>>shift)&255 for shift in(0,8,16))
    from win95lx.control_panel.theme_preferences import native_256_component
    if colors[bg]!=tuple(native_256_component(v)for v in logical):raise ValueError('Caption background index changed.')
    sprite=image.resolve(bg,colors);sm=meta['system_metrics'];layout=CaptionMetrics(sm[0],sm[1],sm[4],sm[5],sm[11],sm[12]).layout(*meta['window'][:3])
    if list(layout.band)!=case['rect']or list(layout.icon)!=case['icon_rect']:raise ValueError('Native caption geometry changed.')
    return {'layout':layout,'sprite':sprite,'active':case['active']}


def render_caption(prepared,font,glyphs,*,viewport=(800,600)):
    import cairo
    from win95lx.control_panel.theme_appearance import appearance
    from win95lx.assets.live_regions import tagged_context,present
    from win95lx.control_panel.display_preferences import color_surface
    from win95lx.shell.widgets import Painter
    from win95lx.shell.window_caption import draw
    width,height=viewport;frame=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height);ctx=tagged_context(cairo.Context(frame),width,height,appearance.color_state);p=Painter(ctx,font)
    # Force the legacy >256-color branch independently of the icon/background.
    for n in range(300):ctx.set_source_rgb((n%256)/255,(n//256)/255,((n*19)%256)/255);ctx.rectangle(n,height-2,1,1);ctx.fill()
    if not draw(p,'My Computer',prepared['layout'],active=prepared['active'],icon=prepared['sprite'],glyphs=glyphs):raise ValueError('Unqualified caption command glyph.')
    return present(frame,color_surface(frame,1),1,ctx)


def caption(case,root,inputs,font,glyphs,*,viewport=(800,600)):
    return render_caption(prepare_caption(case,root,inputs),font,glyphs,viewport=viewport)

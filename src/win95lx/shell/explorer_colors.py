"""Source-bound Explorer artwork roles, prepared once outside applet handlers.

The coordinate planes come from original control paints under distinct palettes.
They do not infer a role from an artwork RGB value. Repeat one-pixel strips into
an owned surface/mask together, so the existing LiveContext paint path preserves
qualified colors without changing shared fill behavior.
"""
from collections import OrderedDict
import hashlib,json,sys,zlib
from pathlib import Path
import cairo
from win95lx.assets.live_regions import LiveContext
from win95lx.control_panel.display_body import BodyFrame
from win95lx.apps.theme_frame import SYSTEM_COLORS

INDEX='explorer-color-roles.json'


def _read(path,limit=1048576):
    if path.is_symlink()or not path.is_file():raise ValueError('Missing or redirected Explorer color data.')
    with path.open('rb')as stream:data=stream.read(limit+1)
    if len(data)>limit:raise ValueError('Explorer color data is too large.')
    return data


def _rgb_digest(image):
    image.flush();raw=image.get_data();stride=image.get_stride();w=image.get_width();h=image.get_height()
    channels=(2,1,0)if sys.byteorder=='little'else(1,2,3)
    return hashlib.sha256(bytes(raw[y*stride+x*4+c]for y in range(h)for x in range(w)for c in channels)).hexdigest()


def _prepare(shell,name,original):
    root=Path(shell.assets)
    cache=getattr(shell,'_explorer_color_cache',None)
    if cache is None:
        path=root/INDEX
        index=json.loads(_read(path))if path.exists()or path.is_symlink()else None
        if index is not None and(not isinstance(index,dict)or type(index.get('schema'))is not int or index['schema']!=1 or index.get('roles')!=list(SYSTEM_COLORS)or not isinstance(index.get('parts'),dict)or len(index['parts'])>64):raise ValueError('Invalid Explorer color inventory.')
        cache=shell._explorer_color_cache={'root':root,'index':index,'frames':{}}
    if cache['root']!=root:raise ValueError('Explorer assets changed inside a running session.')
    index=cache['index']
    if index is None or name not in index['parts']:return None
    key=(name,original)
    if key in cache['frames']:return cache['frames'][key]
    if len(cache['frames'])>=64:raise ValueError('Too many Explorer source surfaces.')
    item=index['parts'][name]
    required={'source_png','source_png_sha256','cells','cells_sha256','source_rgb_sha256','dimensions','baseline'}
    if not isinstance(item,dict)or not required<=item.keys():raise ValueError('Incomplete Explorer color binding.')
    source=item['source_png'];plane=item['cells']
    if not isinstance(source,str)or not isinstance(plane,str):raise ValueError('Invalid Explorer color asset name.')
    if source!='explorer-'+name+'.png'or Path(source).name!=source or Path(plane).name!=plane:raise ValueError('Invalid Explorer color asset name.')
    size=item['dimensions']
    if original.get_format()not in(cairo.FORMAT_RGB24,cairo.FORMAT_ARGB32):raise ValueError('Unsupported Explorer source format.')
    if(not isinstance(size,list)or len(size)!=2 or any(type(n)is not int or not 1<=n<=1024 for n in size)
            or tuple(size)!=(original.get_width(),original.get_height())):raise ValueError('Explorer source dimensions changed.')
    if hashlib.sha256(_read(root/source)).hexdigest()!=item['source_png_sha256']or _rgb_digest(original)!=item['source_rgb_sha256']:raise ValueError('Explorer source artwork does not match its color roles.')
    raw=_read(root/plane)
    if hashlib.sha256(raw).hexdigest()!=item['cells_sha256']:raise ValueError('Explorer color plane changed.')
    decoder=zlib.decompressobj();cells=decoder.decompress(raw,size[0]*size[1]+1)
    if len(cells)!=size[0]*size[1]or not decoder.eof or decoder.unused_data or not set(cells)<=set(range(25))|{254}:raise ValueError('Invalid Explorer color coordinates.')
    frame=BodyFrame(original,cells,item['baseline'],validated=True)
    # Native child foreground can cross the parent's two-pixel right bevel.
    # Keep its operation coverage separate from the button-face background.
    stride=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,size[0])
    alpha=bytearray(b''.join(bytes(0 if code==15 else 255 for code in cells[y*size[0]:(y+1)*size[0]])+bytes(stride-size[0])for y in range(size[1])))
    frame._foreground=cairo.ImageSurface.create_for_data(alpha,cairo.FORMAT_A8,*size,stride)
    frame._foreground_base=None;frame._foreground_image=None
    frame._repeat_base=None;frame._repeats=OrderedDict();cache['frames'][key]=frame
    return frame


def _repeat(surface,mask,width):
    result=cairo.ImageSurface(cairo.FORMAT_RGB24,width,surface.get_height());ctx=cairo.Context(result)
    ctx.set_source_surface(surface);ctx.get_source().set_extend(cairo.EXTEND_REPEAT);ctx.paint()
    coverage=None
    if mask is not None:
        coverage=cairo.ImageSurface(cairo.FORMAT_A8,width,surface.get_height());ctx=cairo.Context(coverage)
        ctx.set_source_surface(mask);ctx.get_source().set_extend(cairo.EXTEND_REPEAT);ctx.paint()
    return result,coverage


def surface(shell,name,original,*,context=None,width=None):
    if original is None:return None
    if width is not None and(type(width)is not int or not 1<=width<=32768):raise ValueError('Invalid Explorer strip width.')
    frame=_prepare(shell,name,original)
    image=frame.surface()if frame is not None else original
    coverage=frame.coverage if frame is not None else None
    if width is not None and width!=image.get_width():
        if frame is None:image,coverage=_repeat(image,coverage,width)
        else:
            if frame._repeat_base is not image:frame._repeats.clear();frame._repeat_base=image
            if width not in frame._repeats:
                frame._repeats[width]=_repeat(image,coverage,width)
                while len(frame._repeats)>8:frame._repeats.popitem(last=False)
            frame._repeats.move_to_end(width);image,coverage=frame._repeats[width]
    if coverage is not None and isinstance(context,LiveContext):context.register(image,coverage)
    return image


def foreground(shell,name,original,context):
    """Return measured child ink for a clipped toolbar edge, without its face."""
    frame=_prepare(shell,name,original)
    if frame is None:return None
    base=frame.surface()
    if frame._foreground_base is not base:
        image=cairo.ImageSurface(cairo.FORMAT_ARGB32,*frame.size);cr=cairo.Context(image)
        cr.set_source_surface(base);cr.mask_surface(frame._foreground)
        coverage=None
        if frame.coverage is not None:
            coverage=cairo.ImageSurface(cairo.FORMAT_A8,*frame.size);cr=cairo.Context(coverage)
            cr.set_source_surface(frame.coverage);cr.mask_surface(frame._foreground)
        frame._foreground_base=base;frame._foreground_image=image;frame._foreground_coverage=coverage
    if frame._foreground_coverage is not None and isinstance(context,LiveContext):context.register(frame._foreground_image,frame._foreground_coverage)
    return frame._foreground_image

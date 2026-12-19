"""Causally measured IE4 Display body roles; preserve original fixed artwork.

Data contains semantic identifiers, never reference screenshot RGB. Three native
calibration stages identify a role; an independent fourth predicts it. Unknown,
unexplained pixels are explicitly excluded. A separate independently held-out
lagged Background-bitmap plane preserves its native page-entry color snapshot. Dynamic
controls keep their own later paints. This is not full Display acceptance.
"""
import hashlib
import json
import sys
import zlib
from collections import OrderedDict
from pathlib import Path
import cairo
from win95lx.apps.theme_frame import SYSTEM_COLORS
from win95lx.control_panel.theme_appearance import appearance, DEFAULT_COLORS
from win95lx.assets.live_regions import LiveContext

_CACHE=OrderedDict()
_CAPACITY=16

class BodyFrame:
    def __init__(self,original,cells,baseline,*,validated=False):
        w,h=original.get_width(),original.get_height()
        if len(cells)!=w*h or len(baseline)!=25 or any(not isinstance(c,(list,tuple))or len(c)!=3 or any(type(v)is not int or not 0<=v<=255 for v in c)for c in baseline):
            raise ValueError('Invalid Display semantic frame.')
        if not set(cells)<=set(range(25))|{254,255}:
            raise ValueError('Unknown Display role code.')
        original.flush();data=original.get_data();rowstride=original.get_stride()
        codes=bytearray(cells);self.source_mismatch=0
        # This is a coordinate-role sanity gate, not color-based role inference.
        # If current source artwork differs, preserve it rather than recolor it
        # with a role measured for some other text/control state.
        for k,code in enumerate(codes)if not validated else():
            if code>=25:codes[k]=254;continue
            y,x=divmod(k,w);off=y*rowstride+x*4
            values=tuple(data[off+i]for i in ((2,1,0)if sys.byteorder=='little'else(1,2,3)))
            if values!=tuple(baseline[code]):codes[k]=254;self.source_mismatch+=1
        if validated:codes=bytearray(bytes(codes).translate(bytes(list(range(25))+[254]*231)))
        stride=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,w)
        padded=b''.join(codes[y*w:(y+1)*w]+bytes([254])*(stride-w)for y in range(h))
        self.masks={}
        for code in sorted(set(codes)-{254}):
            table=bytearray(256);table[code]=255
            alpha=bytearray(padded.translate(table))
            self.masks[SYSTEM_COLORS[code]]=cairo.ImageSurface.create_for_data(alpha,cairo.FORMAT_A8,w,h,stride)
        self.original=original;self.size=w,h;self._key=None;self._surface=None;self.preview=None;self.preview_snapshot=None;self.indexed_outline=None

    def surface(self):
        state=appearance.color_state;palette=appearance.values['colors']
        preview_palette,preview_state=self.preview_snapshot or(palette,state)
        key=(tuple(tuple(palette[role])for role in SYSTEM_COLORS),state,
             tuple(tuple(preview_palette[role])for role in SYSTEM_COLORS),preview_state)
        if key==self._key:return self._surface
        surface=cairo.ImageSurface(cairo.FORMAT_RGB24,*self.size);ctx=cairo.Context(surface)
        ctx.set_source_surface(self.original,0,0);ctx.paint()
        self.coverage=None
        if(state is not None and state.dynamic)or(preview_state is not None and preview_state.dynamic):
            self.coverage=cairo.ImageSurface(cairo.FORMAT_A8,*self.size)
            tags=cairo.Context(self.coverage);tags.set_source_rgb(1,1,1)
        layers=[(self.masks,palette,state)]
        if self.preview is not None:layers.append((self.preview.masks,preview_palette,preview_state))
        for masks,colors,color_state in layers:
            for role,mask in masks.items():
                value=color_state.brushes[role]if color_state is not None else colors[role]
                if isinstance(value,cairo.Pattern):ctx.set_source(value)
                else:ctx.set_source_rgb(*(v/255 for v in value))
                ctx.mask_surface(mask,0,0)
                if self.coverage is not None and color_state is not None and role not in color_state.unqualified:
                    tags.mask_surface(mask,0,0)
        color=indexed_outline_color(state)if self.indexed_outline else None
        if color is not None:
            x,y,w,h=self.indexed_outline
            ctx.set_source_rgb(*(v/255 for v in color))
            for a,b,c,d in((x,y,w,1),(x,y+h-1,w,1),(x,y+1,1,h-2),(x+w-1,y+1,1,h-2)):
                ctx.rectangle(a,b,c,d)
                if self.coverage is not None:tags.rectangle(a,b,c,d)
            ctx.fill()
            if self.coverage is not None:tags.fill()
        self._key=key;self._surface=surface
        return surface


def indexed_outline_color(state):
    """Observed 8-bit wallpaper selection border: invert its device index.

    This is not a generic RGB inversion or a generic DrawFocusRect substitute.
    Only the prepared stock20 device mapping has original operation evidence.
    """
    if state is None or 'Hilight'in state.unqualified:return None
    tile=state.indices.get('Hilight')
    if not isinstance(tile,bytes)or len(tile)!=64 or len(set(tile))!=1:return None
    index=tile[0]^255
    if not(index<10 or index>=246):return None
    logical=index if index<10 else index-236
    from win95lx.control_panel.theme_preferences import native_256_component
    return tuple(native_256_component(c)for c in state.palette[logical])


def surface_digest(image):
    image.flush();data=image.get_data()
    if image.get_stride()!=image.get_width()*4:raise ValueError('Unsupported Display source stride.')
    lanes=(2,1,0)if sys.byteorder=='little'else(1,2,3)
    return hashlib.sha256(b''.join(data[n::4].tobytes()for n in lanes)).hexdigest()


def prepare(shell,kind,image):
    key=(image,kind)
    if key in _CACHE:
        _CACHE.move_to_end(key);return _CACHE[key]
    path=shell.assets/'display-role-planes.json'
    if not path.is_file():return None
    index=json.loads(path.read_bytes())
    if type(index.get('schema'))is not int or index['schema']!=1 or index.get('roles')!=list(SYSTEM_COLORS) or index.get('validated_sources')is not True or kind not in index['items']:
        raise ValueError('Invalid Display role inventory.')
    item=index['items'][kind];w,h=item['dimensions']
    if(image.get_width(),image.get_height())!=(w,h):return None
    signature=surface_digest(image)
    sources=item['sources']
    if not isinstance(sources,list)or not 1<=len(sources)<=8:raise ValueError('Invalid Display source bindings.')
    matches=[row for row in sources if row.get('surface_sha256')==signature]
    if len(matches)!=1:raise ValueError('The Display source artwork does not match its color roles.')
    binding=matches[0]
    def load(name_key,hash_key):
        name=binding[name_key]
        if not isinstance(name,str)or Path(name).name!=name:raise ValueError('Invalid Display role asset name.')
        data=(shell.assets/name).read_bytes()
        if hashlib.sha256(data).hexdigest()!=binding[hash_key]:raise ValueError('Display role asset changed.')
        decoder=zlib.decompressobj();cells=decoder.decompress(data,w*h+1)
        if len(cells)!=w*h or not decoder.eof or decoder.unused_data:raise ValueError('Invalid Display role payload.')
        return cells
    frame=BodyFrame(image,load('path','sha256'),index['baseline'],validated=True)
    frame.source_mismatch=binding['source_mismatch']
    if 'indexed_outline'in binding:
        rect=binding['indexed_outline']
        if not isinstance(rect,list)or len(rect)!=4 or any(type(v)is not int for v in rect):raise ValueError('Invalid indexed outline.')
        x,y,rw,rh=rect
        if min(x,y)<0 or rw<2 or rh<2 or x+rw>w or y+rh>h:raise ValueError('Indexed outline exceeds its frame.')
        frame.indexed_outline=tuple(rect)
    if 'preview_path'in binding:
        frame.preview=BodyFrame(image,load('preview_path','preview_sha256'),index['baseline'],validated=True)
        frame.preview.source_mismatch=binding['preview_mismatch']
    _CACHE[key]=frame
    while len(_CACHE)>_CAPACITY:_CACHE.popitem(last=False)
    return frame


def image(p,image,x,y):
    frame=next((v for (surface,_),v in _CACHE.items()if surface is image),None)
    if frame is None or(appearance.values['colors']==DEFAULT_COLORS and(frame.preview_snapshot is None or frame.preview_snapshot[0]==DEFAULT_COLORS)and not(frame.indexed_outline and indexed_outline_color(appearance.color_state)is not None)):
        p.image(image,x,y);return
    surface=frame.surface()
    if isinstance(p.cr,LiveContext)and frame.coverage is not None:p.cr.register(surface,frame.coverage)
    p.image(surface,x,y)


def draw(p,original,x,y,shell,kind):
    # Native Background owns a cached monitor bitmap, refreshed on page entry.
    # The captured color/state objects are replaced, not mutated by providers.
    if getattr(shell,'_display_body_page',None)!=kind:
        shell._display_body_page=kind
        if kind=='background':shell._display_monitor_colors=(appearance.values['colors'],appearance.color_state)
    snapshot=shell._display_monitor_colors if kind=='background'else shell._display_monitor_initial
    for(surface,frame_kind),frame in _CACHE.items():
        if frame_kind==kind:frame.preview_snapshot=snapshot
    # Preparation belongs to the Display-open event, never its paint callback.
    image(p,original,x,y)


def warm(shell):
    """Validate all assets atomically before changing the caller's view/pending state."""
    from win95lx.control_panel.screen_saver import frame_for
    before=_CACHE.copy()
    try:
        frames=[('background',shell.background_frame),('background',shell.background_enabled),
                ('settings',shell.settings_frame),('saver',frame_for(shell))]
        if any(image is None for kind,image in frames):raise ValueError('A Display frame is missing.')
        required=[(image,kind)for kind,image in frames]
        if not all(key in _CACHE for key in required):
            for original,kind in required:
                if prepare(shell,kind,original)is None:raise ValueError('Display color role assets are not installed.')
    except Exception as error:
        _CACHE.clear();_CACHE.update(before)
        raise ValueError('The Display Properties color components could not be loaded.')from error
    return True


def begin(shell):
    """Capture the monitor palette once per new sheet, after preflight succeeds."""
    shell._display_body_page=None
    shell._display_monitor_initial=(appearance.values['colors'],appearance.color_state)


def return_error_focus(parent,dialog):
    """After actual destruction return desktop focus without raising or stealing."""
    import ctypes
    from types import SimpleNamespace
    from win95lx.shell.close_activation import focus_after_close
    if parent is None or not parent.get_realized()or not dialog.get_realized()or dialog.get_window()is None:return
    layer=getattr(parent,'taskbar_layer',None);peer=getattr(layer,'stacking',None)
    if peer is None or peer.display is None:return
    xid=dialog.get_window().get_xid();focus=ctypes.c_ulong();revert=ctypes.c_int()
    peer.x.XGetInputFocus(peer.display,ctypes.byref(focus),ctypes.byref(revert))
    was_focused=focus.value==xid
    closing=SimpleNamespace(_win95_close_xid=xid,is_active=lambda:was_focused)
    dialog.connect_after('destroy',lambda *_:focus_after_close(parent,closing,allow_root_reversion=True))


def show_error(shell,error):
    from win95lx.apps.dialogs import message_box
    from gi.repository import Gtk
    print('Could not prepare Display Properties colors:',repr(error),flush=True)
    shell.state.start_open=False;shell.menu_path.clear();shell.popup=None;shell.start_context=None
    shell.area.queue_draw()
    return message_box(shell,'Display Properties',
        'A required Display Properties component could not be loaded. Your current settings have not been changed.',
        Gtk.MessageType.ERROR,return_focus=return_error_focus)

"""Bounded pending-theme preparation attached to the delivered Desktop Themes UI.

No sample framebuffer is used as renderer input. Fonts, source-decoded wallpaper,
original resource icons and explicit GDI operations are independent inputs.
"""
from copy import deepcopy
from pathlib import Path
from gi.repository import GLib
import cairo
from win95lx.apps.theme_preview import ThemePreview
from win95lx.apps.theme_wallpaper_preview import NativePreviewCatalog,PreparedWallpaper,sample_indexed,crop_occlusion,prepare_background
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
from win95lx.assets.qualified_surface import PreparedRegion
from win95lx.apps.theme_preview_composition import compose_pending,fingerprint,ComponentPalettes,ComponentBrushes
from win95lx.control_panel.theme_appearance import appearance
from win95lx.assets.experimental_palette_model import IndexedLayer,PaletteContext
from win95lx.assets.palette_realization import load_realization

CURRENT_KEY='\x00win95lx.current.windows.settings'

class ThemePreviewSession:
    origin=(15,69)
    def __init__(self,window):
        self.window=window;self.closed=False;self.pending=False;self.cache={};self.prepared=None;self.failed=None;self.error=None;self.prepare_ms=None;self.seen_key=None
        self.renderer=ThemePreview(window.assets);self.catalog=NativePreviewCatalog(window.assets)
        self.empty=cairo.ImageSurface(cairo.FORMAT_ARGB32,393,333)
        self.component_palettes=ComponentPalettes(window.assets);self.component_brushes=ComponentBrushes(window.assets)
        self.current_state=None;self.current_fingerprint=None;self.current_error=None;self.current_queued=False
        self.refresh_current()
        self.current_listener=self.queue_current_refresh
        appearance.listeners.append(self.current_listener)
        self.focus_handler=window.connect('focus-in-event',self.queue_current_refresh)
    def close(self):
        self.closed=True;self.cache.clear();self.prepared=None
        if self.current_listener in appearance.listeners:appearance.listeners.remove(self.current_listener)
        if self.window.handler_is_connected(self.focus_handler):self.window.disconnect(self.focus_handler)
    def queue_current_refresh(self,*_):
        if not self.closed and not self.current_queued:
            self.current_queued=True;GLib.idle_add(self.refresh_current)
        return False
    def refresh_current(self):
        self.current_queued=False
        if self.closed:return False
        try:
            value=self.window.controller.capture_current();current=fingerprint(dict(values=value,generation=getattr(self.window.controller,'effect_generation',0)))
            self.current_state=value;self.current_error=None
        except (OSError,ValueError,TypeError,KeyError)as error:
            self.current_state=None;self.current_error=str(error);current='unavailable:'+str(error)
        changed=current!=self.current_fingerprint;self.current_fingerprint=current
        if changed:self.window.area.queue_draw()
        return False
    def user_selection(self):
        self.refresh_current();self.failed=self.error=None;self.seen_key=None
    def key(self):
        current=self.window.controller.pending
        screen=self.window.get_screen()
        if current is None:
            return (CURRENT_KEY,None,self.window.shell.display_preferences.palette,screen.get_width(),screen.get_height(),self.window.shell.display_preferences.dpi,(),self.current_fingerprint)
        value=self.window.controller.themes[current.name]
        return (current.name,id(value),self.window.shell.display_preferences.palette,screen.get_width(),screen.get_height(),self.window.shell.display_preferences.dpi,tuple(current.components),self.current_fingerprint)
    def prepare(self):
        import time
        self.pending=False
        if self.closed:return False
        start=time.perf_counter();key=self.key()
        if key is None:return False
        if key in self.cache:self.prepared=self.cache[key];self.error=None;self.failed=None;self.window.area.queue_draw();return False
        window=self.window
        try:
            if self.current_state is None:raise ValueError('Current settings cannot be read: '+str(self.current_error))
            original=self.current_state if key[0]==CURRENT_KEY else window.controller.themes[key[0]]
            value=deepcopy(self.current_state)if key[0]==CURRENT_KEY else compose_pending(original,key[6],self.current_state)
            # Independently extracted original default resources. Never copy
            # icons/labels/chrome out of a reference sample bitmap.
            defaults={'computer':('my-computer-32.png','my-computer-16.png'),'network':('shell32-group-18.png','shell32-small-18.png'),'recycle-full':('shell32-group-33.png','shell32-small-33.png')}
            icons=value.setdefault('icons',{})
            for role,file in defaults.items():
                if role not in icons:icons[role]={'large':str(window.assets/file[0]),'small':str(window.assets/file[1])}
            native=context=None
            builtins=getattr(window.controller.store,'builtins',{})
            if key[2]==1 and key[5]==96 and original==builtins.get(key[0]):
                same_wallpaper=value['wallpaper']==original['wallpaper']
                source_sha=self.catalog.entries.get(key[0],{}).get('sha256') if same_wallpaper else None
                variant=self.component_palettes.resolve(key[0],value['colors'],source_sha)
                if variant is not None and (same_wallpaper or (not value['wallpaper'].get('file') and not any(value['wallpaper'].get('pattern_rows',())))):
                    raw,record,context=variant
                    if source_sha is not None:
                        source=self.catalog.load(key[0]);logical=source.palette.logical
                        realization=load_realization(raw,expected_sha256=record['realization_sha256'],expected_profile=record['realization_profile'],kind='bitmap',logical=logical)
                        native=IndexedLayer(source.width,source.height,source.indices,PaletteContext(logical,realization))
                elif same_wallpaper and value['colors']==original['colors']:
                    native=self.catalog.load(key[0]);context=self.catalog.overlay_palette(key[0])
            if context is None and key[2]==1 and key[5]==96 and value['colors']==DEFAULT_COLORS and not value['wallpaper'].get('file') and not any(value['wallpaper'].get('pattern_rows',())):
                # Original Current/WindowsDefault twenty-entry context; also
                # valid for measured font-only session-history specimens.
                from win95lx.assets.qualified_palette import stock_system_palette
                context=stock_system_palette()
            overlay=self.renderer.render_overlay(value,self.empty,window.shell,palette_context=context)
            brush=(self.component_brushes.get(value['colors']['Background'],context)if context is not None and not value['wallpaper'].get('file') and not any(value['wallpaper'].get('pattern_rows',()))else None)
            if brush is not None:
                from win95lx.assets.qualified_palette import QualifiedCanvas
                canvas=QualifiedCanvas(392,332,bytes(392*332*3))
                # Original pending backing uses the independently measured
                # visible clip2,2,392,332. Keep its GDI brush phase when cropped.
                canvas.brush((0,0,392,332),brush.source,context,brush,origin=(-2,-2))
                coverage=crop_occlusion(overlay.occlusion,393,333,(1,1,392,332));canvas.occlude(392,332,coverage)
                background=PreparedWallpaper(canvas.freeze())
            elif native is not None:
                coverage=crop_occlusion(overlay.occlusion,393,333,(1,1,392,332));background=PreparedWallpaper(sample_indexed(native,range(392),range(332),occlusion=coverage))
            else:
                # Explicit fallback remains under the legacy whole-widget
                # palette conversion; this is not stock8bpp acceptance.
                from gi.repository import Gdk,GdkPixbuf
                wall=value['wallpaper'];path=wall['file']
                if path:
                    pixbuf=GdkPixbuf.Pixbuf.new_from_file(path);image=cairo.ImageSurface(cairo.FORMAT_RGB24,pixbuf.get_width(),pixbuf.get_height());ctx=cairo.Context(image);Gdk.cairo_set_source_pixbuf(ctx,pixbuf,0,0);ctx.paint()
                else:image=None
                background=prepare_background(image,(key[3],key[4]),'stretch'if wall.get('conversion',{}).get('master_stretch')else wall['mode'],value.get('colors',DEFAULT_COLORS)['Background'])
            self.prepared=(key,value,overlay,background);self.cache[key]=self.prepared
            while len(self.cache)>16:self.cache.pop(next(iter(self.cache)))
            self.error=self.failed=None
        except (OSError,ValueError,RuntimeError,GLib.Error,cairo.Error) as error:
            self.prepared=None;self.error=str(error);self.failed=key
        self.prepare_ms=(time.perf_counter()-start)*1000;window.area.queue_draw();return False
    def paint(self,p):
        key=self.key()
        if key!=self.seen_key:
            self.seen_key=key;self.failed=self.error=None
        if key is None:return False
        if self.prepared is None or self.prepared[0]!=key:
            if key in self.cache:
                self.prepared=self.cache[key];self.failed=self.error=None
            elif self.failed==key:
                x,y=self.origin;p.fill(x,y,393,333,'ButtonFace');p.text('Preview unavailable.',x+12,y+12,'WindowText');return True
            else:
                if not self.pending:self.pending=True;GLib.idle_add(self.prepare)
                # Retain the previous specimen during preparation, like a
                # pending importer. Never run the old file-loading draw path.
                if self.prepared is None:return True
        _,value,overlay,background=self.prepared;x,y=self.origin
        p.fill(x,y,393,333,value.get('colors',DEFAULT_COLORS)['Background'])
        if hasattr(background,'qualified'):
            background.paint(p,x+1,y+1);self.window.qualify_palette_region(PreparedRegion(background.qualified,x+1,y+1+self.window.body_offset))
        else:p.image(background,x+1,y+1)
        overlay.paint(p,x,y)
        if overlay.qualified is not None:self.window.qualify_palette_region(PreparedRegion(overlay.qualified,x,y+self.window.body_offset))
        return True

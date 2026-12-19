"""Non-focusing X11 taskbar surface; desktop and applications keep their layers."""
import math
import cairo
from gi.repository import Gtk,Gdk,GObject
from win95lx.shell.widgets import Painter
from win95lx.control_panel.display_preferences import color_surface


def rectangles(shell):
    """Logical visible regions. No opaque desktop-sized overlay is installed."""
    height=28 if shell.taskbar_auto.visible or shell.state.start_open else 2
    result=[(0,shell.height-height,shell.width,height)]
    if shell.state.start_open:
        x,y=shell.menu_origin();layout=shell.start_layout()
        result.append((x,y,layout.width,layout.height))
        result.extend(shell.submenu_geometry())
    context=shell.start_context
    if context is not None:
        result.append((context.x,context.y,context.width,context.height))
    return result


class OffsetPointer:
    def __init__(self,event,x,y):self.event=event;self.x=event.x+x;self.y=event.y+y
    def __getattr__(self,name):return getattr(self.event,name)


class TaskbarLayer(Gtk.Window):
    def __init__(self,shell):
        super().__init__(type=Gtk.WindowType.POPUP)
        from win95lx.apps.reserved_shortcuts import bind
        bind(self,None,shell)
        self.shell=shell;self.hits=[];self.menu_hit_start=0;self.hooks=[];self.syncing=False;self.menu_focus=False;self.menu_kind=None;self.start_escape_pending=False;self.retained_start_focus=False;self.return_focus=None;self.surface=None;self.last_shape=None;self.origin=(0,0)
        self.set_title('Win95LX taskbar surface');self.set_decorated(False)
        self.set_accept_focus(False);self.set_focus_on_map(False)
        self.set_skip_taskbar_hint(True);self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.DOCK);self.set_keep_above(True)
        self.area=Gtk.DrawingArea();self.add(self.area)
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK)
        self.area.connect('draw',self.draw)
        self.connect('key-press-event',self.key)
        self.connect('focus-out-event',self.lost_focus)
        for signal,handler in (('button-press-event',shell.press),('button-release-event',shell.release),('motion-notify-event',shell.motion)):
            self.area.connect(signal,self.forward,handler)
        self.connect('realize',lambda *_:self.get_window().set_cursor(shell.cursor_for('arrow')))
        # Map/focus notifications restore the dock above newly presented native
        # windows, without focusing/raising the fullscreen desktop.
        for name in ('map','focus-in-event','button-press-event'):
            ident=GObject.signal_lookup(name,Gtk.Widget)
            hook=GObject.signal_add_emission_hook(ident,0,self.window_event)
            self.hooks.append((ident,hook))
        from win95lx.shell.dock_stacking import DockStacking
        self.stacking=DockStacking(self)
        shell.connect('destroy',self.closed)

    def key(self,_widget,event):
        from win95lx.apps.reserved_shortcuts import dispatch
        if dispatch(self.shell,event):return True
        name=Gdk.keyval_name(event.keyval)
        ctrl=bool(event.state&Gdk.ModifierType.CONTROL_MASK)
        shortcut=name in ('Super_L','Super_R') or ctrl and name=='Escape'
        if self.retained_start_focus and not self.shell.state.start_open and self.shell.start_context is None and not shortcut:
            return True
        self.start_escape_pending=bool(self.shell.state.start_open and not self.shell.menu_path and name=='Escape' and not ctrl)
        return self.shell.key(self.shell,event)

    def window_event(self,_hint,_count,values):
        widget=values[0]
        top=widget.get_toplevel() if isinstance(widget,Gtk.Widget) else None
        if isinstance(top,Gtk.Window) and top is not self:
            is_click=_hint.signal_id==GObject.signal_lookup('button-press-event',Gtk.Widget)
            is_focus=_hint.signal_id==GObject.signal_lookup('focus-in-event',Gtk.Widget)
            # GDK can emit virtual FocusIn when the pointer crosses a window
            # even while X11 keyboard focus remains on our menu surface.
            dismiss=is_click or is_focus and not self.stacking.has_input_focus()
            if self.retained_start_focus and dismiss:
                self.retained_start_focus=False;self.set_accept_focus(False)
            if self.menu_focus and dismiss:
                self.shell.state.start_open=False;self.shell.menu_path.clear();self.shell.start_context=None
                self.return_focus=None;self.shell.area.queue_draw()
            if isinstance(widget,Gtk.Window) or self.menu_focus:self.sync(raise_window=True)
        return True

    def lost_focus(self,*_):
        if self.retained_start_focus and not self.stacking.has_input_focus():
            self.retained_start_focus=False;self.set_accept_focus(False);self.sync()
        if self.menu_focus and not self.stacking.has_input_focus():
            self.shell.state.start_open=False;self.shell.menu_path.clear();self.shell.start_context=None
            self.return_focus=None;self.shell.area.queue_draw();self.sync()
        return False

    def sync(self,raise_window=False):
        if self.syncing or not self.shell.get_realized():return
        self.syncing=True
        try:
            shell=self.shell
            saver=getattr(shell,'screen_saver_host',None)
            if getattr(saver,'fullscreen_active',False):
                self.hide();return
            visible=(shell.taskbar_preferences.always_on_top or shell.state.start_open or shell.start_context is not None or self.retained_start_focus) and (not shell.state.dialog or shell.state.dialog=='run')
            menu_open=shell.state.start_open or shell.start_context is not None
            if not menu_open and self.menu_focus:
                # The non-topmost/auto-hide stack gate is held; preserve its legacy closure.
                retain=(self.menu_kind=='start' and self.start_escape_pending
                        and shell.taskbar_preferences.always_on_top and not shell.taskbar_preferences.auto_hide
                        and (not shell.state.dialog or shell.state.dialog=='run') and self.stacking.has_input_focus())
                self.menu_focus=False;self.retained_start_focus=retain;self.set_accept_focus(retain)
                if not retain and self.return_focus and self.return_focus.get_realized():self.return_focus.get_window().focus(Gdk.CURRENT_TIME)
                self.return_focus=None;self.menu_kind=None;self.start_escape_pending=False
            if self.retained_start_focus:visible=not shell.state.dialog or shell.state.dialog=='run'
            if not visible:self.hide();return
            scale=shell.display_preferences.dpi/96
            rects=rectangles(shell)
            ox=min(rect[0] for rect in rects);oy=min(rect[1] for rect in rects)
            right=max(x+w for x,y,w,h in rects);bottom=max(y+h for x,y,w,h in rects)
            self.origin=(math.floor(ox*scale),math.floor(oy*scale))
            self.move(*self.origin)
            size=(math.ceil(right*scale)-self.origin[0],math.ceil(bottom*scale)-self.origin[1])
            if self.get_size()!=size:self.resize(*size)
            self.area.show()
            if not self.get_realized():self.realize()
            region=cairo.Region()
            for x,y,w,h in rects:
                left,top=math.floor(x*scale),math.floor(y*scale)
                region.union(cairo.RectangleInt(left-self.origin[0],top-self.origin[1],math.ceil((x+w)*scale)-left,math.ceil((y+h)*scale)-top))
            signature=tuple((region.get_rectangle(index).x,region.get_rectangle(index).y,region.get_rectangle(index).width,region.get_rectangle(index).height) for index in range(region.num_rectangles()))
            if signature!=self.last_shape:
                self.shape_combine_region(region);self.input_shape_combine_region(region);self.last_shape=signature
            self.show()
            if menu_open and not self.menu_focus:
                self.return_focus=next((window for window in Gtk.Window.list_toplevels() if window is not self and window.is_active()),None)
                self.menu_kind='start' if shell.state.start_open else 'context';self.retained_start_focus=False
                self.menu_focus=True;self.set_accept_focus(True);self.get_window().focus(Gdk.CURRENT_TIME)
                # Focus is requested on GDK's connection, while the authoritative
                # query uses a separate Xlib connection. Complete that request
                # before queued virtual focus notifications can inspect it.
                self.get_display().sync()
            if raise_window:self.stacking.ensure_top()
            self.area.queue_draw()
        finally:self.syncing=False

    def draw(self,_area,cr):
        shell=self.shell;scale=shell.display_preferences.dpi/96
        width,height=self.get_size()
        if self.surface is None or (self.surface.get_width(),self.surface.get_height())!=(width,height):
            self.surface=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height)
        from win95lx.assets.live_regions import tagged_context,present
        from win95lx.control_panel.theme_appearance import appearance
        surface=self.surface;ctx=tagged_context(cairo.Context(surface),width,height,appearance.color_state);ctx.translate(-self.origin[0],-self.origin[1]);ctx.scale(scale,scale)
        for x,y,w,h in rectangles(shell):ctx.rectangle(x,y,w,h)
        ctx.clip();p=Painter(ctx,shell.font)
        previous=shell.hits;previous_menu=getattr(shell,'menu_hit_start',0);shell.hits=[]
        try:
            shell.draw_taskbar(p,shell.width,shell.height)
            # This boundary indexes the layer hit list, not desktop icons.
            self.menu_hit_start=shell.menu_hit_start=len(shell.hits)
            if shell.state.start_open:shell.startmenu(p);shell.submenu_draw(p)
            if shell.start_context:shell.start_context.draw(p)
            self.hits=list(shell.hits)
        finally:shell.hits=previous;shell.menu_hit_start=previous_menu
        palette=shell.display_preferences.palette
        cr.set_source_surface(present(surface,color_surface(surface,palette),palette,ctx),0,0);cr.paint()
        return False

    def forward(self,area,event,handler):
        shell=self.shell;previous=shell.hits;previous_menu=getattr(shell,'menu_hit_start',0)
        shell.hits=list(self.hits);shell.menu_hit_start=self.menu_hit_start
        shell.taskbar_input=True
        try:return handler(area,OffsetPointer(event,*self.origin))
        finally:
            shell.taskbar_input=False;shell.hits=previous;shell.menu_hit_start=previous_menu
            shell.area.queue_draw();self.sync(raise_window=True)

    def closed(self,*_):
        for ident,hook in self.hooks:GObject.signal_remove_emission_hook(ident,hook)
        self.hooks.clear();self.stacking.close();self.destroy()

"""Scoped, non-topmost native-window host for the existing Run model."""
import cairo
from gi.repository import Gtk,Gdk
from win95lx.shell.widgets import Painter
from win95lx.control_panel.display_preferences import install_palette_filter
from win95lx.apps.reserved_shortcuts import bind,dispatch

class RunSurface(Gtk.Window):
    def __init__(self,shell):
        super().__init__(title='Run')
        # Only this window supplies fallback X11 event times. GDK requires
        # property notifications on the window used to request server time.
        self.add_events(Gdk.EventMask.PROPERTY_CHANGE_MASK)
        self.shell=shell;self.assets=self.dialog_assets=shell.assets
        self.hidden_owner=Gtk.Window();self.set_transient_for(self.hidden_owner)
        self.set_decorated(False);self.set_resizable(False);self.set_skip_taskbar_hint(True);self.set_skip_pager_hint(True)
        self.set_type_hint(Gdk.WindowTypeHint.DIALOG)
        self.group=Gtk.WindowGroup();self.group.add_window(self.hidden_owner);self.group.add_window(self)
        self.popup_window=None;self.generation=None;self.hits=[];self.pressed=None;self.drag=None;self.active=True;self.closing=False
        self.area=Gtk.DrawingArea();self.add(self.area)
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK|Gdk.EventMask.POINTER_MOTION_MASK)
        self.area.connect('draw',self.draw);self.area.connect('button-press-event',self.press);self.area.connect('button-release-event',self.release);self.area.connect('motion-notify-event',self.motion)
        self.connect('focus-in-event',lambda *_:self.focused(True));self.connect('focus-out-event',lambda *_:self.focused(False))
        self.connect('configure-event',self.configured);self.connect('delete-event',lambda *_:self.action(('cancel',))or True)
        bind(self,self.key)
        install_palette_filter(self,lambda:shell.display_preferences.palette)
        self.connect('realize',lambda *_:self.get_window().set_cursor(shell.cursor_for('arrow')))
        shell.connect('destroy',lambda *_:self.destroy())
        self.connect('destroy',self.closed)
    def closed(self,*_):
        self.closing=True
        if self.shell.state.dialog=='run':self.shell.state.dialog=None
        if getattr(self.shell,'run_surface',None)is self:del self.shell.run_surface
        self.hidden_owner.destroy()
    def focus_desktop(self,time):
        # XSetInputFocus has no stacking side effect. GdkWindow.focus raises
        # this fullscreen backing desktop and would cover ordinary windows.
        import ctypes
        peer=self.shell.taskbar_layer.stacking
        peer.x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong]
        peer.x.XSetInputFocus(peer.display,self.shell.get_window().get_xid(),2,time)
        peer.x.XFlush(peer.display)
    def focused(self,value):self.active=value;self.shell.run_dialog.caption_active=value;self.area.queue_draw();return False
    def configured(self,*_):
        if self.get_visible():self.shell.run_dialog.position=self.get_position()
        return False
    def sync(self):
        shell=self.shell;model=shell.run_dialog
        if self.closing:return
        if shell.state.dialog!='run':
            if self.get_visible():self.hide()
            return
        if self.generation!=model.generation:
            self.generation=model.generation;model.position=None
            self.move(*model.geometry(shell));self.area.set_size_request(model.WIDTH,model.HEIGHT)
            self.show_all();self.present();self.get_window().focus(Gdk.CURRENT_TIME)
        self.area.queue_draw()
    def draw(self,_area,cr):
        shell=self.shell;model=shell.run_dialog;x,y=model.geometry(shell)
        cr.save();cr.translate(-x,-y);previous=shell.hits;shell.hits=[]
        try:model.draw(shell,Painter(cr,shell.font));self.hits=list(shell.hits)
        finally:shell.hits=previous;cr.restore()
        return False
    def key(self,_widget,event):
        if dispatch(self,event):return True
        name=Gdk.keyval_name(event.keyval);model=self.shell.run_dialog
        if event.state&Gdk.ModifierType.MOD1_MASK and name in ('b','B'):self.browse();return True
        if name in ('Up','Down','F4') and model.focus==model.FIELD:self.history();return True
        self.shell.run_dialog.handle_key(self.shell,event)
        if model.panel=='browse':model.panel=None;self.browse()
        elif model.panel=='history':model.panel=None;self.history()
        self.finished();return True
    def action(self,action):
        if action==('run-panel','browse'):self.browse();return True
        if action==('run-panel','history'):self.history();return True
        self.shell.run_dialog.handle_action(self.shell,action);self.finished();return True
    def browse(self):
        from win95lx.apps.dialogs import choose_file
        from pathlib import Path
        model=self.shell.run_dialog;generation=model.generation;original=model.text
        path=choose_file(self,None,(('Programs',('*.exe','*.com','*.bat','*.sh','*.desktop'),''),('All Files',('*',),'')))
        if path is not None and self.get_realized() and self.shell.state.dialog=='run' and model.generation==generation:
            model.text=str(path);model.caret=len(model.text);model.selected=True;model.focus=model.FIELD
        elif self.get_realized() and model.generation==generation:model.text=original
        self.area.queue_draw()
    def history(self):
        model=self.shell.run_dialog
        if not model.history:return
        from win95lx.apps.choice_dialog import ChoicePopup
        def selected(index):
            self.popup_window=None;model.text=model.history[index];model.caret=len(model.text);model.selected=True;model.focus=model.FIELD;self.area.queue_draw()
        self.popup_window=ChoicePopup(self,(57,82,275,21),model.history,0,selected,max_rows=10)
    def _input_xid(self):
        import ctypes
        peer=self.shell.taskbar_layer.stacking
        if not peer.display:return None
        focus=ctypes.c_ulong();revert=ctypes.c_int()
        if peer.x.XGetInputFocus(peer.display,ctypes.byref(focus),ctypes.byref(revert)):
            return focus.value
        return None
    def _handoff_time(self):
        timestamp=Gtk.get_current_event_time()
        if timestamp:return timestamp
        # On an idle/programmatic close CurrentTime would supersede a newer
        # focus change. Never wait for an event the window cannot receive.
        window=self.get_window()
        if window is None or not window.get_events()&Gdk.EventMask.PROPERTY_CHANGE_MASK:return None
        from gi.repository import GdkX11
        return GdkX11.x11_get_server_time(window)
    def _finish_focus(self):
        from win95lx.shell.run_dialog import resolve_command
        shell=self.shell;model=shell.run_dialog;layer=shell.taskbar_layer
        # Run is reused. Record actual ownership before the hide, not GTK's
        # virtual activation flag, then wait for GDK to unmap the window.
        run=self.get_window().get_xid() if self.get_mapped() else None
        owned=run is not None and self._input_xid()==run
        event_time=self._handoff_time() if owned else None
        self.pressed=self.drag=None
        self.hide()
        if not event_time or self.closing or not shell.get_mapped():return
        self.get_display().sync()
        if self._input_xid() not in (run,0,1,layer.stacking.root):return
        if not model.executed:
            layer.retained_start_focus=True;layer.return_focus=None;layer.menu_focus=False;layer.menu_kind=None
            layer.set_accept_focus(True);layer.sync();layer.get_window().focus(event_time)
            # If the server rejected a stale timestamp no FocusOut is owed.
            # Release the temporary keyboard policy in that case as well.
            self.get_display().sync()
            if not layer.stacking.has_input_focus():
                layer.retained_start_focus=False;layer.set_accept_focus(False);layer.sync()
        elif shell.state.active is not None and resolve_command(model.text)==('open',shell.state.active.kind):
            # Only the resolved canvas target gets focus. X11 rejects an
            # event timestamp older than a more recent explicit focus change.
            self.focus_desktop(event_time)
    def finished(self):
        if self.shell.state.dialog!='run':self._finish_focus()
        else:self.area.queue_draw()
        self.shell.area.queue_draw()
    def system_menu(self):
        from win95lx.apps.applet_system_menu import show
        show(self,Gtk.get_current_event())
    def target(self,px,py):
        return next((action for x,y,w,h,action in reversed(self.hits)
                     if x<=px<x+w and y<=py<y+h),None)
    def press(self,_area,event):
        self.present();self.get_window().focus(event.time)
        if event.button!=1:return True
        model=self.shell.run_dialog;x,y=model.geometry(self.shell);px,py=x+event.x,y+event.y
        self.pressed=self.target(px,py)
        if self.pressed is None and 3<=event.y<21:self.drag=(event.x_root,event.y_root,*self.get_position())
        return True
    def release(self,_area,event):
        self.drag=None;pressed=self.pressed;self.pressed=None
        if event.button!=1:return True
        x,y=self.shell.run_dialog.geometry(self.shell);px,py=x+event.x,y+event.y
        target=self.target(px,py)
        if pressed is not None and pressed==target:self.action(target)
        return True
    def motion(self,_area,event):
        if self.get_window():self.get_window().set_cursor(self.shell.cursor_for('beam' if 59<=event.x<314 and 84<=event.y<101 else 'arrow'))
        if self.drag:
            px,py,x,y=self.drag;self.move(round(x+event.x_root-px),round(y+event.y_root-py));self.shell.run_dialog.position=self.get_position();self.area.queue_draw()
        return True

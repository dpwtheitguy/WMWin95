"""Bind a drawn editable field's caret to GTK focus and session preferences."""
from gi.repository import Gtk,GLib
from win95lx.control_panel.caret import CaretClock


class EntryCaret:
    def __init__(self,owner,combo,entry,area):
        self.owner=owner;self.combo=combo;self.entry=entry;self.area=area
        self.settings=Gtk.Settings.get_default();self.signals=[];self.closed=False
        self.clock=CaretClock(self.active,self.interval,area.queue_draw,GLib.timeout_add,GLib.source_remove,self.paused)
        for signal in('changed','notify::cursor-position','notify::selection-bound'):
            self.bind(entry,signal,lambda *_:self.refresh(reset=True))
        for widget,signals in((entry,('notify::has-focus','map','unmap','grab-notify')),
                               (owner,('notify::is-active','focus-in-event','focus-out-event'))):
            for signal in signals:self.bind(widget,signal,lambda *_:self.refresh())
        for signal in('notify::gtk-cursor-blink','notify::gtk-cursor-blink-time'):
            self.bind(self.settings,signal,lambda *_:self.refresh(reset=True))
        self.bind(owner,'destroy',self.close);self.bind(area,'destroy',self.close)
        combo.win95_entry_caret=self
        self.refresh()

    def bind(self,widget,signal,callback):
        self.signals.append((widget,widget.connect(signal,callback)))

    def active(self):
        if self.closed or not self.area.get_mapped():return False
        popup=getattr(self.owner,'win95_combo_popup',None)
        owned=popup is not None and not popup.finished and popup.combo is self.combo and popup.get_visible()
        return owned or(self.owner.is_active()and self.owner.get_focus()is self.entry)

    def paused(self):
        grab=Gtk.grab_get_current()
        return grab is not None and grab is not getattr(self.owner,'win95_combo_popup',None)

    def interval(self):
        if not self.settings.get_property('gtk-cursor-blink'):return 0
        return max(1,self.settings.get_property('gtk-cursor-blink-time')//2)

    def refresh(self,*,reset=False):
        self.clock.refresh(reset=reset)
        return False

    @property
    def visible(self):return self.clock.visible

    def close(self,*_):
        if self.closed:return
        self.closed=True;self.clock.close()
        for widget,ident in self.signals:
            if widget.handler_is_connected(ident):widget.disconnect(ident)
        self.signals.clear()
        if getattr(self.combo,'win95_entry_caret',None)is self:self.combo.win95_entry_caret=None


def refresh(combo):
    caret=getattr(combo,'win95_entry_caret',None)
    if caret is not None:caret.refresh()

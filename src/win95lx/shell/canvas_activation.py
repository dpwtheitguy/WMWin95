"""Read actual focus for the legacy shared canvas; never change model selection."""
import ctypes
from contextlib import contextmanager

_UNSET = object()
from gi.repository import GLib, GObject, Gtk


class CanvasActivation:
    def __init__(self, shell):
        self.shell = shell
        self.hooks = []
        self.pending = None
        self.closed = False
        self.sample = _UNSET
        for name in ('focus-in-event', 'focus-out-event', 'map', 'unmap'):
            signal = GObject.signal_lookup(name, Gtk.Widget)
            hook = GObject.signal_add_emission_hook(signal, 0, self.changed)
            self.hooks.append((signal, hook))
        shell.connect('destroy', self.close)

    def changed(self, hint, count, values):
        if not self.closed and isinstance(values[0], Gtk.Window) and self.pending is None:
            # FocusOut can precede the server's corresponding FocusIn. Read after
            # dispatch, without presenting/raising either the canvas or accessory.
            self.pending = GLib.idle_add(self.redraw)
        return True

    def redraw(self):
        self.pending = None
        if not self.closed:
            self.shell.area.queue_draw()
            self.shell.taskbar_layer.area.queue_draw()
        return False

    @contextmanager
    def frame(self):
        previous = self.sample
        self.sample = self.query_focused()
        try:
            yield
        finally:
            self.sample = previous

    def focused(self):
        return self.query_focused() if self.sample is _UNSET else self.sample

    def query_focused(self):
        peer = self.shell.taskbar_layer.stacking
        if not peer.display:
            return None
        focus, revert = ctypes.c_ulong(), ctypes.c_int()
        peer.x.XGetInputFocus(peer.display, ctypes.byref(focus), ctypes.byref(revert))
        # GTK's virtual FocusIn/is_active state can differ from X input focus.
        # Lookup known GDK windows only: foreign/neutral focus fails inactive.
        for window in Gtk.Window.list_toplevels():
            native = window.get_window()
            if native is not None and native.get_xid() == focus.value:
                return window
        return None

    def canvas_active(self, focused=_UNSET):
        owner = self.focused() if focused is _UNSET else focused
        shell = self.shell
        if owner is shell:
            return True
        layer = shell.taskbar_layer
        if owner is layer:
            context = shell.start_context
            return getattr(context, 'window', None) is shell.state.active and context is not None
        # Native GTK menus attached to the canvas temporarily own input while
        # the canvas remains their logical activation owner. Ordinary dialogs
        # transient for Shell deliberately do NOT satisfy this condition.
        if owner is not None:
            for child in owner.get_children():
                if isinstance(child, Gtk.Menu):
                    attached = child.get_attach_widget()
                    if attached is not None and attached.get_toplevel() is shell:
                        return True
        return False

    def task(self, native):
        owner = self.focused()
        candidate = owner
        for _ in range(8):
            if candidate in native:
                return candidate
            if candidate is None or candidate is self.shell:
                break
            candidate = candidate.get_transient_for()
        return self.shell.state.active if self.canvas_active(owner) else None

    def close(self, *unused):
        self.closed = True
        if self.pending is not None:
            GLib.source_remove(self.pending)
            self.pending = None
        for signal, hook in self.hooks:
            GObject.signal_remove_emission_hook(signal, hook)
        self.hooks.clear()

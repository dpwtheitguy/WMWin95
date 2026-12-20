"""Activate standalone GTK accessories without consuming their control events."""
from gi.repository import Gtk


def ensure_click_activation(window):
    existing = getattr(window, 'win95_activation_controller', None)
    if existing is not None:
        return existing

    def activate(_gesture, *_args):
        grab = Gtk.grab_get_current()
        if grab is not None and grab.get_toplevel() != window:
            return
        native = window.get_window()
        if native is not None:
            native.raise_()
            native.focus(Gtk.get_current_event_time())

    gesture = Gtk.GestureMultiPress.new(window)
    gesture.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
    gesture.set_button(0)
    gesture.connect('pressed', activate)
    window.win95_activation_controller = gesture
    return gesture


def visual_active(window):
    """An owned dropdown can hold input while its owner stays visually active."""
    if window.is_active():return True
    popup=getattr(window,'win95_combo_popup',None)
    return bool(popup is not None and not popup.finished and popup.owner is window and popup.get_visible())


def has_input_focus(window):
    """Use the managed shell's existing X11 peer, not a virtual GDK event."""
    if not window.get_realized():return False
    owner=window
    for _ in range(16):
        peer=getattr(getattr(owner,'taskbar_layer',None),'stacking',None)
        if peer is not None and peer.display is not None:
            import ctypes
            window.get_display().sync()
            focus=ctypes.c_ulong();revert=ctypes.c_int()
            peer.x.XGetInputFocus(peer.display,ctypes.byref(focus),ctypes.byref(revert))
            return focus.value==window.get_window().get_xid()
        owner=owner.get_transient_for()
        if owner is None:break
    return window.has_toplevel_focus()

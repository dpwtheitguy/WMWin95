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

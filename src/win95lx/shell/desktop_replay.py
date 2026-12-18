"""Scoped XInput2 replay for the Shell desktop and its GTK context menu."""
import ctypes as C
from functools import lru_cache
from types import SimpleNamespace

from gi.repository import Gdk, Gtk, GLib

_SYNC_GRAB, _ASYNC_GRAB = 0, 1
_ASYNC, _SYNC, _REPLAY = 0, 1, 2
_PRESS_TO_LEAVE = (4, 5, 6, 7, 8)  # XI_ButtonPress through XI_Leave
_DRAG_MASK = (Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK |
              Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.ENTER_NOTIFY_MASK |
              Gdk.EventMask.LEAVE_NOTIFY_MASK)


class _EventMask(C.Structure):
    _fields_ = [('deviceid', C.c_int), ('mask_len', C.c_int), ('mask', C.POINTER(C.c_ubyte))]


class _Modifier(C.Structure):
    _fields_ = [('modifiers', C.c_int), ('status', C.c_int)]


@lru_cache(maxsize=1)
def _libraries():
    from gi.repository import GdkX11
    capsule = C.pythonapi.PyCapsule_GetPointer
    capsule.argtypes = [C.py_object, C.c_char_p]
    capsule.restype = C.c_void_p
    xdisplay = C.CDLL('libgdk-3.so.0').gdk_x11_display_get_xdisplay
    xdisplay.argtypes = [C.c_void_p]
    xdisplay.restype = C.c_void_p
    xi = C.CDLL('libXi.so.6')
    xi.XIGrabDevice.argtypes = [C.c_void_p, C.c_int, C.c_ulong, C.c_ulong, C.c_ulong,
                                C.c_int, C.c_int, C.c_int, C.POINTER(_EventMask)]
    xi.XIAllowEvents.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_ulong]
    xi.XIUngrabDevice.argtypes = [C.c_void_p, C.c_int, C.c_ulong]
    button = [C.c_void_p, C.c_int, C.c_int, C.c_ulong]
    modifiers = [C.c_int, C.POINTER(_Modifier)]
    xi.XIGrabButton.argtypes = button + [C.c_ulong, C.c_int, C.c_int, C.c_int, C.POINTER(_EventMask)] + modifiers
    xi.XIUngrabButton.argtypes = button + modifiers
    return GdkX11.X11Display, capsule, xdisplay, xi


def _device(menu):
    display = menu.get_display()
    try:
        x11, capsule, xdisplay, xi = _libraries()
        if not isinstance(display, x11):
            return False
        pointer = display.get_default_seat().get_pointer()
        device = pointer.get_property('device-id')
        connection = xdisplay(capsule(display.__gpointer__, None))
        if not connection:
            return False
        xid = menu.get_window().get_xid()
    except (OSError, ImportError, TypeError, AttributeError, ValueError):
        return False
    return xi, connection, device, xid


def _arm(menu, root, owner_events=False):
    if not root.get_mapped() or not menu.get_mapped():
        return False
    endpoint = _device(menu)
    if not endpoint:
        return False
    xi, connection, device, xid = endpoint
    # GTK menus need owner_events=False to avoid a synthetic double-click.
    # Before mapping, preserve delivery directly to other local GTK targets.
    bits = (C.c_ubyte * 2)()
    for event in _PRESS_TO_LEAVE:
        bits[event // 8] |= 1 << (event % 8)
    mask = _EventMask(device, len(bits), bits)
    if xi.XIGrabDevice(connection, device, xid, 0, 0, _SYNC_GRAB, _ASYNC_GRAB, owner_events, C.byref(mask)) == 0:
        root._desktop_grab = xi, connection, device
        try:
            _allow(root, _SYNC)
        except BaseException:
            _abort(root)
            raise
    return False


def _allow(root, mode):
    grab = getattr(root, '_desktop_grab', None)
    if grab is None:
        return False
    xi, connection, device = grab
    xi.XIAllowEvents(connection, device, mode, 0)
    root.get_display().flush()
    if mode != _SYNC:
        root._desktop_grab = None
    return True


def _abort(root):
    # PyGObject reports a callback exception without terminating its X client.
    # Explicitly free the synchronous grab before reporting that exception.
    grab = getattr(root, '_desktop_grab', None)
    if grab:
        root._desktop_grab = None
        xi, display, device = grab
        xi.XIUngrabDevice(display, device, 0)
        root.get_display().flush()
    if isinstance(root, Gtk.Menu) and root.get_mapped():
        root.cancel()


def _follow_drag(pointer, target, event, x, y):
    # GTK ungrabs its own client when cancelling the menu. For a same-client
    # press, restore capture until release so a drag can cross clients.
    # Querying button state here loses releases already queued by the server.
    button = event.button
    if not target or target.is_destroyed() or button not in (1, 2, 3):
        return
    mask = (Gdk.ModifierType.BUTTON1_MASK, Gdk.ModifierType.BUTTON2_MASK,
            Gdk.ModifierType.BUTTON3_MASK)[button - 1]
    lookup = event.copy()
    lookup.window, lookup.x, lookup.y = target, x, y
    widget = Gtk.get_event_widget(lookup)  # Identity only, no dispatch.
    if not widget or not widget.get_mapped():
        return
    if pointer.grab(target, Gdk.GrabOwnership.APPLICATION, False, _DRAG_MASK,
                    None, event.time) != Gdk.GrabStatus.SUCCESS:
        return

    hooks = []
    def ours():
        grabbed, window, owner_events = Gdk.Device.grab_info_libgtk_only(pointer.get_display(), pointer)
        return grabbed and window == target and not owner_events

    def clear(*_):
        if not hooks:
            return
        for hook in hooks:
            if widget.handler_is_connected(hook):
                widget.disconnect(hook)
        hooks.clear()
        if ours():
            pointer.ungrab(Gdk.CURRENT_TIME)

    def after(_, actual):
        if actual.type == Gdk.EventType.BUTTON_RELEASE and actual.get_button()[1] == button:
            clear()

    def check_release():
        if not hooks:
            return False
        if not ours() or target.is_destroyed() or not target.get_device_position(pointer)[-1] & mask:
            clear()
            return False
        return True

    try:
        hooks.append(widget.connect('event-after', after))
        hooks.append(widget.connect('unmap', clear))
        hooks.append(widget.connect('destroy', clear))
        GLib.timeout_add(100, check_release)
    except BaseException:
        if hooks:
            clear()
        elif ours():
            pointer.ungrab(Gdk.CURRENT_TIME)
        raise


def replay(root, event):
    if not getattr(root, '_desktop_grab', None):
        return False
    # Query before replay, while motion is frozen at the actual press.
    pointer = root.get_display().get_default_seat().get_pointer()
    target, x, y = pointer.get_window_at_position()
    _allow(root, _REPLAY)
    root.cancel()
    _follow_drag(pointer, target, event, x, y)
    return True


def resume(root):
    _allow(root, _SYNC)
    return False


def attach(menu, root, contains, outside):
    def protect(handler):
        def run(*args):
            try:
                return handler(*args)
            except BaseException:
                _abort(root)
                raise
        return run

    def arm(widget):
        GLib.idle_add(_arm, widget, root, priority=GLib.PRIORITY_HIGH)

    def unmap(_):
        _allow(root, _ASYNC)
        if menu is not root:
            arm(root)

    def scroll(_, event):
        # GDK translates XI wheel presses to scroll, consuming their releases.
        # Cancel on inside scroll to avoid refreezing on the invisible release.
        if getattr(root, '_desktop_grab', None):
            if not contains(root, event):
                _allow(root, _REPLAY)
            root.cancel()
            return True
        return False

    menu.connect('map', arm)
    menu.connect('unmap', unmap)
    menu.connect('scroll-event', protect(scroll))
    menu.connect('button-press-event', protect(outside))
    menu.connect('button-release-event', protect(lambda *_: resume(root)))


def _during_gesture(handler):
    def run(self, *args):
        try:
            return handler(self, *args)
        except BaseException:
            self._end()
            raise
    return run


class DesktopGesture:
    """Hold incoming right-button input only until the Shell can route it."""

    def __init__(self, shell):
        self.shell, self.area = shell, shell.area
        self.pending = self.passive = self.gesture = None
        self.watch = 0
        self.area.connect('map', self._configure)
        self.area.connect('unmap', self._unmap)
        self.area.connect('grab-notify', self._configure)
        self.area.connect('state-flags-changed', self._configure)
        self.area.connect('event-after', self._after)
        self.area.connect('event', self._input)
        shell.connect('event', self._key)

    def _disable(self):
        if self.passive:
            xi, display, device, xid = self.passive
            self.passive = None
            xi.XIUngrabButton(display, device, 3, xid, 1, C.byref(_Modifier(1 << 31, 0)))
            self.area.get_display().flush()

    def _unmap(self, *_):
        self._disable()
        self._end()

    def _configure(self, area, *_):
        # Never reserve the button behind a GTK modal or on an insensitive area.
        if not area.get_mapped() or not area.is_sensitive() or Gtk.grab_get_current():
            if self.pending is not None:
                self._end()
            self._disable()
            return
        if self.passive:
            return
        # Use the existing native window. Requesting the DrawingArea's XID
        # can promote a GTK child to a native surface and obscure the desktop.
        endpoint = _device(self.shell)
        if not endpoint:
            return
        xi, display, device, xid = endpoint
        mask = _EventMask(device, 2, (C.c_ubyte * 2)(240, 1))
        mod = _Modifier(1 << 31, 0)  # XIAnyModifier
        if not xi.XIGrabButton(display, device, 3, xid, 0, _SYNC_GRAB, _ASYNC_GRAB,
                               True, C.byref(mask), 1, C.byref(mod)) and not mod.status:
            self.passive = endpoint

    def _after(self, area, event):
        # Icons and virtual windows share the XID. Thaw their ordinary
        # context clicks as soon as the handler returns, even when ignored.
        if (self.passive and self.gesture is None and event.type == Gdk.EventType.BUTTON_PRESS
                and event.get_button()[1] == 3):
            xi, display, device, _ = self.passive
            xi.XIAllowEvents(display, device, _ASYNC, 0)
            area.get_display().flush()

    def _end(self):
        self.pending = self.gesture = None
        if self.watch:
            GLib.source_remove(self.watch)
            self.watch = 0
        _abort(self.shell)

    @_during_gesture
    def _check(self):
        pointer = self.area.get_display().get_default_seat().get_pointer()
        buttons = self.area.get_window().get_device_position(pointer)[-1] & 0x1f00
        if buttons == Gdk.ModifierType.BUTTON3_MASK:
            return True
        self.watch = 0
        self._end()
        return False

    @_during_gesture
    def begin(self, event):
        if event.type != Gdk.EventType.BUTTON_PRESS:
            return
        self.pending = event.x_root, event.y_root
        if not self.passive:
            return
        # Convert the passive grab to an active one before the last button
        # comes up. A passive grab alone would expire on the release.
        _arm(self.shell, self.shell, owner_events=True)
        if getattr(self.shell, '_desktop_grab', None):
            self.gesture = object()
            self.watch = GLib.timeout_add(300, self._check)

    def _key(self, _, event):
        if (self.pending or self.gesture) and event.type == Gdk.EventType.KEY_PRESS and event.keyval == Gdk.KEY_Escape:
            self._end()
            return True
        return False

    @_during_gesture
    def _input(self, _, event):
        if self.gesture is None:
            return False
        if event.type == Gdk.EventType.SCROLL:
            self._end()
            return True
        if event.type != Gdk.EventType.BUTTON_PRESS:
            return False
        pointer = self.area.get_display().get_default_seat().get_pointer()
        target = pointer.get_window_at_position()[0]
        # Same-client owner events are already addressed to their GTK widget.
        if target is None:
            _allow(self.shell, _REPLAY)
        self._end()
        return target is None

    @_during_gesture
    def complete(self, event):
        from win95lx.shell.desktop_commands import open_menu
        pending, self.pending = self.pending, None
        token = self.gesture
        pointer = event.get_device()
        # Queued motion can change the coordinates reported by the GTK event.
        # The frozen server pointer still reports the true release position.
        x, y = pointer.get_position()[1:] if token else (event.x_root, event.y_root)
        if abs(x - pending[0]) > 4 or abs(y - pending[1]) > 4:
            self._end()
            return
        release = SimpleNamespace(x_root=x, y_root=y, time=event.time, button=event.button)

        def present():
            if token is not self.gesture:
                return False
            try:
                if self.shell.get_mapped() and not Gtk.grab_get_current():
                    self.shell.popup = None
                    self.shell.state.start_open = False
                    menu = open_menu(self.shell, release)
                    if menu and menu.get_mapped():
                        self.shell._desktop_grab = None  # GTK owns it now.
            finally:
                self._end()
            return False

        if not token:
            return present()
        # GTK's own seat grab is asynchronous. First drain any queued press
        # under our synchronous grab or the handoff can silently swallow it.
        _allow(self.shell, _SYNC)
        self.shell.get_display().sync()
        target = pointer.get_window_at_position()[0]
        if target and target != self.area.get_window() and target.get_device_position(pointer)[-1] & 0x1f00:
            self._end()
            return
        GLib.idle_add(present, priority=GLib.PRIORITY_DEFAULT + 1)

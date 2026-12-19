"""Return desktop ownership without raising it or stealing unrelated focus."""
import ctypes

def focus_after_close(shell,closing,*,allow_root_reversion=False):
    if not shell.get_realized() or shell.get_window() is None:return None
    peer=shell.taskbar_layer.stacking
    if peer.display is None:return None
    closing_xid=getattr(closing,'_win95_close_xid',None)
    if not closing_xid:return None
    # The GtkWindow is already unrealized during destroy. Its cached XID is
    # required: is_active can retain a virtual/stale FocusIn after focus moved.
    focus=ctypes.c_ulong();revert=ctypes.c_int()
    peer.x.XGetInputFocus(peer.display,ctypes.byref(focus),ctypes.byref(revert))
    desktop=shell.get_window().get_xid()
    if focus.value!=closing_xid:
        # GTK/server teardown can already have reverted focus. Only these
        # neutral targets admit the retained active flag; another client never does.
        neutral=(0,1,desktop)+( (peer.root,)if allow_root_reversion else() )
        if focus.value not in neutral or not closing.is_active():return None
    peer.x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong]
    peer.x.XSetInputFocus(peer.display,desktop,2,0)
    peer.x.XFlush(peer.display)
    return shell

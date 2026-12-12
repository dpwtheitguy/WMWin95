"""Observe X11 root stacking notifications without redirecting/managing windows."""
import ctypes
from gi.repository import GLib

class WindowAttributes(ctypes.Structure):
    _fields_=[('x',ctypes.c_int),('y',ctypes.c_int),('width',ctypes.c_int),('height',ctypes.c_int),('border_width',ctypes.c_int),('depth',ctypes.c_int),('visual',ctypes.c_void_p),('root',ctypes.c_ulong),('window_class',ctypes.c_int),('bit_gravity',ctypes.c_int),('win_gravity',ctypes.c_int),('backing_store',ctypes.c_int),('backing_planes',ctypes.c_ulong),('backing_pixel',ctypes.c_ulong),('save_under',ctypes.c_int),('colormap',ctypes.c_ulong),('map_installed',ctypes.c_int),('map_state',ctypes.c_int),('all_event_masks',ctypes.c_long),('your_event_mask',ctypes.c_long),('do_not_propagate_mask',ctypes.c_long),('override_redirect',ctypes.c_int),('screen',ctypes.c_void_p)]

class WindowChanges(ctypes.Structure):
    _fields_=[('x',ctypes.c_int),('y',ctypes.c_int),('width',ctypes.c_int),('height',ctypes.c_int),('border_width',ctypes.c_int),('sibling',ctypes.c_ulong),('stack_mode',ctypes.c_int)]

class DockStacking:
    def __init__(self,layer):
        self.restack_count=0
        self.layer=layer;self.x=ctypes.CDLL('libX11.so.6');x=self.x
        x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p
        self.display=x.XOpenDisplay(None)
        if not self.display:raise RuntimeError('Taskbar stacking requires an X11 display')
        x.XDefaultRootWindow.argtypes=[ctypes.c_void_p];x.XDefaultRootWindow.restype=ctypes.c_ulong
        x.XConnectionNumber.argtypes=[ctypes.c_void_p];x.XConnectionNumber.restype=ctypes.c_int
        x.XSelectInput.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_long]
        x.XPending.argtypes=[ctypes.c_void_p];x.XNextEvent.argtypes=[ctypes.c_void_p,ctypes.c_void_p]
        x.XQueryTree.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),ctypes.POINTER(ctypes.c_uint)]
        x.XInternAtom.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int];x.XInternAtom.restype=ctypes.c_ulong
        x.XGetWindowProperty.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_ulong,ctypes.c_long,ctypes.c_long,ctypes.c_int,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte))]
        x.XGetInputFocus.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_int)]
        x.XGetWindowAttributes.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(WindowAttributes)]
        x.XConfigureWindow.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_uint,ctypes.POINTER(WindowChanges)]
        x.XGrabServer.argtypes=[ctypes.c_void_p];x.XUngrabServer.argtypes=[ctypes.c_void_p]
        x.XRaiseWindow.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p]
        x.XFree.argtypes=[ctypes.c_void_p];x.XCloseDisplay.argtypes=[ctypes.c_void_p]
        self.type_atom=x.XInternAtom(self.display,b'_NET_WM_WINDOW_TYPE',False)
        self.dock_atom=x.XInternAtom(self.display,b'_NET_WM_WINDOW_TYPE_DOCK',False)
        self.root=x.XDefaultRootWindow(self.display)
        x.XSelectInput(self.display,self.root,1<<19) # SubstructureNotify, never Redirect.
        x.XFlush(self.display)
        self.watch=GLib.io_add_watch(x.XConnectionNumber(self.display),GLib.IO_IN,self.events)

    def events(self,*_):
        event=(ctypes.c_long*24)();changed=False
        while self.x.XPending(self.display):
            self.x.XNextEvent(self.display,ctypes.byref(event))
            if ctypes.cast(event,ctypes.POINTER(ctypes.c_int))[0] in (19,22,26):changed=True
        if changed:self.ensure_top()
        return True

    def is_dock(self,window):
        actual=ctypes.c_ulong();fmt=ctypes.c_int();count=ctypes.c_ulong();remaining=ctypes.c_ulong();data=ctypes.POINTER(ctypes.c_ubyte)()
        self.x.XGetWindowProperty(self.display,window,self.type_atom,0,16,False,0,ctypes.byref(actual),ctypes.byref(fmt),ctypes.byref(count),ctypes.byref(remaining),ctypes.byref(data))
        try:
            return fmt.value==32 and bool(data) and self.dock_atom in ctypes.cast(data,ctypes.POINTER(ctypes.c_ulong))[:count.value]
        finally:
            if data:self.x.XFree(data)

    def has_input_focus(self):
        if self.display is None:return False
        focus=ctypes.c_ulong();revert=ctypes.c_int()
        self.x.XGetInputFocus(self.display,ctypes.byref(focus),ctypes.byref(revert))
        return self.layer.get_realized() and focus.value==self.layer.get_window().get_xid()

    def ensure_top(self):
        if self.display is None:return
        if not self.layer.get_visible() or not self.layer.get_realized():return
        root=ctypes.c_ulong();parent=ctypes.c_ulong();children=ctypes.POINTER(ctypes.c_ulong)();count=ctypes.c_uint()
        # Hold only the small query/restack transaction, so a foreign client
        # cannot destroy a child between QueryTree and GetWindowAttributes.
        self.x.XGrabServer(self.display)
        try:
            if not self.x.XQueryTree(self.display,self.root,ctypes.byref(root),ctypes.byref(parent),ctypes.byref(children),ctypes.byref(count)):return
            ident=self.layer.get_window().get_xid();normal=[];popups=[];order=list(children[:count.value])
            for child in order:
                if child==ident:continue
                attributes=WindowAttributes()
                if not self.x.XGetWindowAttributes(self.display,child,ctypes.byref(attributes)) or attributes.map_state!=2:continue
                if self.is_dock(child):continue # Dock peers must never compete for adjacency.
                (popups if attributes.override_redirect else normal).append(child)
            if normal and ident in order:
                dock_index=order.index(ident);normal_index=order.index(normal[-1]);sibling=None;mode=0
                if dock_index<normal_index:sibling=normal[-1] # Above highest ordinary window.
                else:
                    lower_popups=[child for child in popups if normal_index<order.index(child)<dock_index]
                    if lower_popups:sibling=lower_popups[0];mode=1 # Below native popups, not dock peers.
                if sibling is not None:
                    changes=WindowChanges();changes.sibling=sibling;changes.stack_mode=mode
                    self.x.XConfigureWindow(self.display,ident,(1<<5)|(1<<6),ctypes.byref(changes));self.restack_count+=1
        finally:
            if children:self.x.XFree(children)
            self.x.XUngrabServer(self.display);self.x.XFlush(self.display)

    def close(self):
        if self.display is not None:
            GLib.source_remove(self.watch);self.x.XCloseDisplay(self.display);self.display=None

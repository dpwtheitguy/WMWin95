"""Read-only context for guest GUI evidence; metadata is not visual acceptance.

Collect alongside an unobscured root-window capture,after input has settled.
No arbitrary controller values or entry text are collected (they can be secrets).
"""
from copy import deepcopy
from dataclasses import asdict,is_dataclass
import ctypes as C
import locale,os,time


def validate_context(value):
    from win95lx.control_panel.theme_appearance import validate_colors,validate_fonts,validate_metrics
    if not isinstance(value,dict)or value.get('schema')!=1:raise ValueError('Invalid visual context schema.')
    for key in ('window','screen','appearance','input_focus','locale','environment','display_preferences'):
        if key not in value:raise ValueError('Missing visual context: '+key)
    for key in ('rect','xid','visible','active','scale_factor'):
        if key not in value['window']:raise ValueError('Missing window context: '+key)
    rect=value['window']['rect'];screen=value['screen']
    if len(rect)!=4 or any(type(n)is not int for n in rect)or min(rect[2:])<=0:raise ValueError('Invalid captured window bounds.')
    for key in ('size','depth','gdk_dpi','gtk_xft_dpi'):
        if key not in screen:raise ValueError('Missing screen context: '+key)
    if len(screen['size'])!=2 or any(type(n)is not int or n<=0 for n in screen['size']):raise ValueError('Invalid screen size.')
    if type(screen['depth'])is not int or screen['depth']<=0:raise ValueError('Invalid screen depth.')
    if type(value['window']['xid'])is not int or value['window']['xid']<=0:raise ValueError('Invalid owner XID.')
    if type(value['input_focus'].get('xid'))is not int:raise ValueError('Missing actual input focus.')
    if not isinstance(value['locale'],str)or not value['locale']:raise ValueError('Missing locale.')
    roles=value['appearance'];validate_colors(roles['colors']);validate_fonts(roles['fonts']);validate_metrics(roles['metrics'])
    return value


def capture_context(window,shell,appearance,*,input_driver):
    """Query actual X11 focus separately from logical GTK focus;never change it."""
    import gi
    gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0');gi.require_version('GdkX11','3.0')
    from gi.repository import Gtk,Gdk,GdkX11
    root=Gdk.get_default_root_window();native=window.get_window()
    if root is None or native is None:raise ValueError('A realized X11 window is required.')
    x=C.CDLL('libX11.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p
    x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)];x.XCloseDisplay.argtypes=[C.c_void_p]
    display=x.XOpenDisplay(root.get_display().get_name().encode())
    if not display:raise RuntimeError('Cannot query X11 focus.')
    try:
        focused=C.c_ulong();revert=C.c_int();x.XGetInputFocus(display,C.byref(focused),C.byref(revert))
    finally:x.XCloseDisplay(display)
    gtk_position=list(window.get_position());left,top=native.get_origin()[-2:]
    width,height=window.get_size();focused_widget=window.get_focus()
    preferences=getattr(shell,'display_preferences',None)
    if preferences is not None and not is_dataclass(preferences):raise TypeError('Expected typed display preferences.')
    context=dict(schema=1,pid=os.getpid(),uid=os.getuid(),input_driver=input_driver,captured_monotonic_ns=time.monotonic_ns(),captured_unix_time_ns=time.time_ns(),
        window=dict(title=window.get_title(),rect=[left,top,width,height],gtk_position=gtk_position,xid=native.get_xid(),visible=window.get_visible(),mapped=window.get_mapped(),active=window.is_active(),scale_factor=window.get_scale_factor(),fully_on_screen=0<=left and 0<=top and left+width<=root.get_width()and top+height<=root.get_height()),
        screen=dict(size=[root.get_width(),root.get_height()],depth=root.get_visual().get_depth(),gdk_dpi=Gdk.Screen.get_default().get_resolution(),gtk_xft_dpi=Gtk.Settings.get_default().get_property('gtk-xft-dpi')),
        appearance=deepcopy(appearance.values),
        input_focus=dict(xid=focused.value,revert_to=revert.value,gtk_widget_type=type(focused_widget).__name__ if focused_widget is not None else None,logical_action=getattr(window,'focus_action',None),tab=getattr(window,'tab',None),pressed_action=getattr(window,'pressed',None)),
        locale=locale.setlocale(locale.LC_ALL),environment={k:os.environ.get(k)for k in ('LANG','LC_ALL','GDK_SCALE','GDK_DPI_SCALE','XDG_SESSION_TYPE')},
        display_preferences=asdict(preferences)if preferences is not None else None)
    return validate_context(context)

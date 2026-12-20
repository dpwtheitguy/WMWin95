"""Read actual X11 keyboard-focus owner,bounds and pointer;never sends input."""
import ctypes as C,json
x=C.CDLL('libX11.so.6');D=C.c_void_p;U=C.c_ulong;I=C.c_int;UI=C.c_uint
x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=D;d=x.XOpenDisplay(None);assert d
x.XDefaultRootWindow.argtypes=[D];x.XDefaultRootWindow.restype=U;root=x.XDefaultRootWindow(d)
x.XGetInputFocus.argtypes=[D,C.POINTER(U),C.POINTER(I)];w=U();revert=I();x.XGetInputFocus(d,C.byref(w),C.byref(revert));focus_xid=w.value;focus_kind={0:'none',1:'pointer-root'}.get(focus_xid,'window');w.value=root if focus_xid in(0,1)else focus_xid
x.XFetchName.argtypes=[D,U,C.POINTER(D)];name=D();x.XFetchName(d,w.value,C.byref(name));title=C.string_at(name).decode(errors='replace')if name.value else''
x.XGetGeometry.argtypes=[D,U,C.POINTER(U),C.POINTER(I),C.POINTER(I),C.POINTER(UI),C.POINTER(UI),C.POINTER(UI),C.POINTER(UI)]
r=U();gx,gy=I(),I();width,height,border,depth=UI(),UI(),UI(),UI();assert x.XGetGeometry(d,w.value,C.byref(r),C.byref(gx),C.byref(gy),C.byref(width),C.byref(height),C.byref(border),C.byref(depth))
x.XTranslateCoordinates.argtypes=[D,U,U,I,I,C.POINTER(I),C.POINTER(I),C.POINTER(U)];left,top=I(),I();child=U();assert x.XTranslateCoordinates(d,w.value,root,0,0,C.byref(left),C.byref(top),C.byref(child))
x.XQueryPointer.argtypes=[D,U,C.POINTER(U),C.POINTER(U),C.POINTER(I),C.POINTER(I),C.POINTER(I),C.POINTER(I),C.POINTER(UI)];rr,cc=U(),U();rx,ry,wx,wy=I(),I(),I(),I();mask=UI();assert x.XQueryPointer(d,root,C.byref(rr),C.byref(cc),C.byref(rx),C.byref(ry),C.byref(wx),C.byref(wy),C.byref(mask))
print(json.dumps(dict(title=title,xid=focus_xid,focus_kind=focus_kind,rect=[left.value,top.value,width.value,height.value],pointer=[rx.value,ry.value])))
x.XCloseDisplay.argtypes=[D];x.XCloseDisplay(d)

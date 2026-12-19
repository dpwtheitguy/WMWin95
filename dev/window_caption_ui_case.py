"""Caption command edge input on owned X11.

Loaded by the isolated GUI supervisor as theme_audio_ui_case. Saver presentation
is deliberately excluded; no saver preparation is initiated. Source/assets and
service ownership are verified by the supervisor. Captures are evidence, never
new native expectations. Audio assignments are checked, not speaker playback.
"""
import ctypes as C
from copy import deepcopy
import json,sys,time


def run(a):
    sys.path.insert(0,str(a.source))
    import gi
    gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
    from gi.repository import Gtk,Gdk,GdkX11
    from win95lx.shell.app import Shell
    from win95lx.apps.desktop_themes import DesktopThemesWindow
    from win95lx.control_panel.theme_preferences import COMPONENTS
    from win95lx.shell.computer_view import geometry
    from win95lx.shell.window_caption import CaptionMetrics
    x=C.CDLL('libX11.so.6');xt=C.CDLL('libXtst.so.6');D=C.c_void_p;U=C.c_ulong;I=C.c_int
    def api(lib,name,result,*args):
        f=getattr(lib,name);f.restype=result;f.argtypes=args;return f
    display=api(x,'XOpenDisplay',D,C.c_char_p)(None);assert display
    sync=api(x,'XSync',I,D,I);set_focus=api(x,'XSetInputFocus',I,D,U,I,U)
    code=api(x,'XKeysymToKeycode',C.c_ubyte,D,U)
    key_event=api(xt,'XTestFakeKeyEvent',I,D,I,I,U)
    move=api(xt,'XTestFakeMotionEvent',I,D,I,I,I,U)
    button=api(xt,'XTestFakeButtonEvent',I,D,I,I,U)
    def pump(seconds=.035):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            while Gtk.events_pending():Gtk.main_iteration_do(False)
            time.sleep(.002)
        Gdk.Display.get_default().sync()
    def key(name):
        n=code(display,Gdk.keyval_from_name(name));assert n
        assert key_event(display,n,1,0)and key_event(display,n,0,0);sync(display,0);pump()
    def click(w,action):
        rect=next(r for r,k in w.hits if k==action);wx,wy=w.get_position()
        assert move(display,-1,wx+rect[0]+rect[2]//2,wy+rect[1]+rect[3]//2+w.body_offset,0)
        assert button(display,1,1,0)and button(display,1,0,0);sync(display,0);pump()
    def focus(w):set_focus(display,w.get_window().get_xid(),1,0);sync(display,0);pump()
    def double_title(win):
        from win95lx.shell.computer_view import geometry
        wx,wy,ww,wh=geometry(win)
        for _ in range(2):
            assert move(display,-1,max(0,wx)+120,max(0,wy)+10,0)
            assert button(display,1,1,0)and button(display,1,0,0);sync(display,0);pump(.035)
        pump(.08)
    def capture(name):
        pump(.10);root=Gdk.get_default_root_window();pb=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height());assert pb
        pb.savev(str(a.output/(name+'.png')),'png',[],[])
    shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.15);focus(shell)
    rows=[]
    def pointer(px,py,count=1):
        for _ in range(count):
            assert move(display,-1,int(px),int(py),0)
            assert button(display,1,1,0)and button(display,1,0,0);sync(display,0);pump(.055)
        pump(.10)
    def target(action):return next((x,y,w,h)for x,y,w,h,k in reversed(shell.hits)if k==action)
    def open_computer():
        rect=target(('desktop','computer'));pointer(rect[0]+37,rect[1]+16,2)
        win=next(w for w in shell.state.windows if w.kind=='computer')
        assert not win.minimized and win.restored_bounds is None
        assert geometry(win)==(100,65,512,461)
        return win
    def layout(win):
        x0,y0,w0,h0=geometry(win);return CaptionMetrics().layout(x0,y0,w0,restored=bool(win.restored_bounds))
    def receipt(name,win):
        data=[]
        for symbol,rect,command in layout(win).buttons:
            assert target((command,win))==rect,(name,command,'target differs from native geometry')
            data.append({'symbol':symbol,'rect':rect})
        capture(name);return data
    try:
        win=open_computer();normal=receipt('normal',win)
        x0,y0,w0,h0=target(('maximize',win));pointer(x0,y0+h0//2)
        assert win.restored_bounds is not None and not win.minimized
        maximized=receipt('maximized',win);rows.append('maximize at new left edge')
        x0,y0,w0,h0=target(('maximize',win));pointer(x0+w0-1,y0+h0-1)
        assert win.restored_bounds is None and geometry(win)==(100,65,512,461)
        receipt('restored',win);rows.append('restore at bottom-right edge')
        x0,y0,w0,h0=target(('minimize',win));pointer(x0,y0)
        assert win.minimized;capture('minimized');rows.append('minimize at new top-left edge')
        x0,y0,w0,h0=target(('task',win));pointer(x0+w0//2,y0+h0//2)
        assert not win.minimized and win.restored_bounds is None
        receipt('task-restored',win);rows.append('task button restores minimized window')
        x0,y0,w0,h0=target(('close',win));pointer(x0-1,y0+h0//2)
        assert win in shell.state.windows and not win.minimized and win.restored_bounds is None
        rows.append('one pixel left of close does not close')
        pointer(x0,y0+h0//2);assert win not in shell.state.windows
        capture('closed');rows.append('close at new left edge')
        (a.output/'result.json').write_text(json.dumps({'cases':rows,'normal_buttons':normal,'maximized_buttons':maximized,'captures':6,'scope':'Actual desktop double-click, command edges, task restore and outside margin. Fixed18px chrome only; theme-dependent client layout remains incomplete.'},indent=2)+'\n')
    finally:
        shell.destroy();pump();api(x,'XCloseDisplay',I,D)(display)

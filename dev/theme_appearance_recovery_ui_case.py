"""Themes appearance rollback and retry through actual owned-X11 input.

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
    from win95lx.control_panel.theme_appearance import appearance
    from gi.repository import GLib
    from pathlib import Path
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
    shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.15)
    rows=[];window=None
    def bytes_or_none(path):return path.read_bytes()if path.exists()else None
    def choose(w,component,existing):
        c=w.controller;name='The Golden Era (high color)'if component=='metrics'else 'Nature (high color)'
        if existing:name='Windows Default'
        click(w,('theme',));key('Home')
        for _ in range(w.names.index(name)):key('Down')
        key('Return')
        for part in COMPONENTS:
            if (part in c.pending.components)!=(part==component):click(w,('component',part))
        assert c.pending.components==(component,)
        return name
    try:
        for index,(component,existing)in enumerate((('fonts',False),('fonts',True),('metrics',False),('metrics',True))):
            window=DesktopThemesWindow(shell);window.saver_host=None
            shell.accessory_windows['themes']=window;window.show_all();focus(window)
            c=window.controller;p=c.providers[component]
            # Only the owned disposable HOME is changed by this fixture.
            assert p.path.is_relative_to(Path.home())
            if existing:p.path.write_bytes((json.dumps(p.export_current(),indent=2)+'\n\n').encode())
            else:p.path.unlink(missing_ok=True)
            state=deepcopy(appearance.values);stored=bytes_or_none(p.path);history=bytes_or_none(c.path)
            name=choose(window,component,existing);pending=c.pending;generation=getattr(c,'effect_generation',0)
            observed=[];errors=[];original=c._save_selection;original_error=window.error
            def broken():
                observed.append(('broken',deepcopy(appearance.values[component])))
                raise RuntimeError('fixture redraw unavailable')
            def healthy():observed.append(('healthy',deepcopy(appearance.values[component])))
            def late_failure(selection):
                appearance.listeners.extend((broken,healthy))
                raise OSError('fixture metadata publication failure')
            def shown_error(error):
                errors.append(str(error))
                def dismiss():
                    capture('%02d-native-error'%index)
                    n=code(display,Gdk.keyval_from_name('Return'))
                    key_event(display,n,1,0);key_event(display,n,0,0);sync(display,0)
                    return False
                GLib.timeout_add(200,dismiss);original_error(error)
            c._save_selection=late_failure;window.error=shown_error
            click(window,('apply',));pump()
            assert len(errors)==1 and 'could not be restored'in errors[0],errors
            assert appearance.values==state,(component,'failed rollback retained changed live values')
            assert bytes_or_none(p.path)==stored,(component,'failed rollback retained changed bytes')
            assert bytes_or_none(c.path)==history and c.pending==pending
            assert getattr(c,'effect_generation',0)==generation and window.theme_session.recovery_required
            assert observed and len(observed)%2==0,observed
            for offset in range(0,len(observed),2):
                assert observed[offset][0]=='broken'and observed[offset+1][0]=='healthy'
                assert observed[offset][1]==observed[offset+1][1]
            assert observed[-1][1]==state[component]
            assert Gtk.grab_get_current()is None
            capture('%02d-restored'%index)
            appearance.listeners.remove(broken);appearance.listeners.remove(healthy);c._save_selection=original
            click(window,('cancel',));pump();assert not window.get_visible()
            window=DesktopThemesWindow(shell);window.saver_host=None;shell.accessory_windows['themes']=window
            window.show_all();focus(window);c=window.controller;choose(window,component,existing)
            retry_errors=[];window.error=lambda e:retry_errors.append(str(e))
            click(window,('apply',));assert not retry_errors,retry_errors
            assert c.applied.name==name and appearance.values[component]!=state[component]
            reopened=json.loads(c.providers[component].path.read_text())
            assert reopened==appearance.values[component]
            capture('%02d-retry-applied'%index)
            click(window,('cancel',));pump();assert not window.get_visible()
            check=DesktopThemesWindow(shell);check.saver_host=None
            assert check.controller.providers[component].export_current()==reopened
            check.destroy();window=None;pump()
            rows.append({'component':component,'prior_file':existing,'runtime_restored':True,'exact_bytes_restored':True,'all_consumers_notified':True,'pending_preserved':True,'error_dismissed_by_keyboard':True,'retry_after_reopen':True,'persisted_reopen':True})
            (a.output/'result.json').write_text(json.dumps({'completed':rows,'scope':'Actual XTest chooser, checkboxes, Apply, native error Return, Cancel and reopen/retry; injected metadata and redraw failures in disposable HOME. No new pixel-fidelity claim.'},indent=2)+'\n')
        assert len(rows)==4
    finally:
        if window is not None:window.destroy()
        shell.destroy();pump();api(x,'XCloseDisplay',I,D)(display)

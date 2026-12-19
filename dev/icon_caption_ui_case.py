"""Owned GTK focus/paint qualification of the larger caption control.

This is a control harness, not a claim of Explorer client-layout integration.
Native data is read/verified before drawing; callbacks use prepared planes/fonts.
"""
import ctypes as C
from pathlib import Path
import sys,json,time,hashlib
from unittest.mock import patch


def run(a):
    sys.path.insert(0,str(a.source))
    import gi
    gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
    from gi.repository import Gtk,Gdk,GdkX11
    from icon_stretch_cases import verified,metadata,setup_appearance,prepare_caption,render_caption
    root=Path(__file__).resolve().parent/'icon-reference';config=json.loads((Path(__file__).resolve().parent/'icon-stretch-reference.json').read_text());inputs={}
    for row in config['assets']:verified(a.assets,row,inputs)
    for row in config['evidence']:verified(root,row,inputs)
    for case in config['captions']:verified(root,case['reference'],inputs)
    first=metadata(config['captions'][0],root,inputs);font,glyphs=setup_appearance(first,a.assets)
    prepared={c['active']:prepare_caption(c,root,inputs)for c in config['captions']}
    viewport=tuple(map(int,a.size.split('x')));state={'active':True,'painted':None,'draws':0};errors=[]
    main=Gtk.Window();main.set_title('Win95LX Caption Control Qualification');main.set_decorated(False);main.set_default_size(*viewport);main.move(0,0)
    area=Gtk.DrawingArea();area.set_size_request(*viewport);main.add(area)
    other=Gtk.Window();other.set_title('Owned caption focus target');other.set_decorated(False);other.set_default_size(30,20);other.move(700,500)
    def changed(active):state['active']=active;area.queue_draw();return False
    main.connect('focus-in-event',lambda *_:changed(True));main.connect('focus-out-event',lambda *_:changed(False))
    def draw(area,cr):
        try:
            with patch.object(Path,'open',side_effect=AssertionError('paint callback read a file')):
                image=render_caption(prepared[state['active']],font,glyphs,viewport=viewport)
            cr.set_source_surface(image,0,0);cr.paint();state['painted']=state['active'];state['draws']+=1
        except Exception as error:errors.append(repr(error))
        return False
    area.connect('draw',draw)
    x=C.CDLL('libX11.so.6');D=C.c_void_p;U=C.c_ulong;I=C.c_int
    x.XOpenDisplay.restype=D;x.XOpenDisplay.argtypes=[C.c_char_p];display=x.XOpenDisplay(None);assert display
    x.XSetInputFocus.argtypes=[D,U,I,U];x.XSync.argtypes=[D,I];x.XCloseDisplay.argtypes=[D]
    def pump(seconds=.04):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            while Gtk.events_pending():Gtk.main_iteration_do(False)
            time.sleep(.002)
        Gdk.Display.get_default().sync();assert not errors,errors
    def focus(window,active):
        state['painted']=None;x.XSetInputFocus(display,window.get_window().get_xid(),1,0);x.XSync(display,0);area.queue_draw()
        until=time.monotonic()+4
        while time.monotonic()<until and state['painted']is not active:pump()
        assert state['active']is active and state['painted']is active,(state,active)
    try:
        main.show_all();other.show_all();pump(.15);assert main.get_scale_factor()==1
        rows=[]
        for window,active in ((main,True),(other,False),(main,True)):
            focus(window,active);root_window=Gdk.get_default_root_window();image=Gdk.pixbuf_get_from_window(root_window,0,0,*viewport);assert image
            name=('active'if active else'inactive')+'-%d'%len(rows);path=a.output/(name+'.png');image.savev(str(path),'png',[],[])
            case=next(c for c in config['captions']if c['active']is active);rows.append({'name':name,'active':active,'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'native_reference':case['reference'],'rect':case['rect']})
        assert Gtk.grab_get_current()is None
        assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in inputs.items())
        (a.output/'result.json').write_text(json.dumps({'frames':rows,'draws':state['draws'],'errors':errors,'inputs':inputs,'scope':'Actual GTK FocusIn/FocusOut/reentry; full caption renderer and256-color filter on each draw with prepared data. No Explorer client/command-dispatch or applet acceptance.'},indent=2)+'\n')
    finally:
        other.destroy();main.destroy();pump();x.XCloseDisplay(display)

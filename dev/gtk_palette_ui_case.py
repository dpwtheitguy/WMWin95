"""Run only on an owned X11 display with a throwaway home and synthetic event sources."""
import argparse, ctypes as C, hashlib, json, os, sys, time
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'dev'))
from owned_x11 import run, owns_display

def run(args):
    os.environ['WIN95LX_EVENT_PALETTE']='1'
    args.src=args.source;args.baseline=os.environ.get('WIN95LX_EVENT_BASELINE')=='1'
    sys.path.insert(0, str(args.src.resolve()))
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_foreign('cairo')
    from win95lx.shell.app import Shell, Gtk, GLib, Gdk
    from win95lx.shell.accessories import build
    from win95lx.apps import event_viewer as viewer
    from win95lx.logging.events import event, ReadResult
    from win95lx.logging.sources import SOURCES
    assert Path(viewer.__file__).resolve().is_relative_to(args.src.resolve())
    outputs = args.output
    def record(i):
        r=event(('Windows Setup finished installing Diagnostics.' if i%4==0 else
                 'Network connection established.' if i%4==1 else
                 'The printer did not respond.' if i%4==2 else
                 'Logon succeeded for the desktop account.')+' Record '+str(i),
                source=('Windows Setup','Network','Print Spooler','Winlogon')[i%4],
                severity=(1,3,4,1)[i%4], code=str(1042+i),
                channel=('Application','System','System','Security')[i%4])
        r['metadata']['uid']='fixture-'+str(i)
        r['time']=1797526800000-i*3600000
        return r
    records=tuple(record(i) for i in range(48))
    calls=[]
    class Broker:
        def catalogue(self):
            return [dict(id=s.id,label=s.label,available=s.id not in ('audit','messages','secure'),reason='Optional log is unavailable.' if s.id in ('audit','messages','secure') else '') for s in SOURCES]
        def read(self,source,limit=500):
            calls.append(source);time.sleep(.08)
            return ReadResult((event('Fixture log from '+source,source=source),))
    patch.object(viewer,'LogClient', Broker).start()
    patch.object(viewer,'read_events',lambda p:ReadResult(records)).start()
    def flush(seconds=.10):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            while Gtk.events_pending():Gtk.main_iteration_do(False)
            time.sleep(.002)
    def wait(test):
        end=time.monotonic()+6
        while not test():
            flush(.01)
            if time.monotonic()>end: raise TimeoutError('UI did not settle: '+win.status.get_text())
        flush(.06)
    shell=Shell(args.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush()
    win=build('eventvwr',shell);win.show_all();wait(lambda: not win.reading and len(win.store)==48)
    def capture(name, window=win):
        wx,wy=window.get_position()
        Gdk.Display.get_default().get_default_seat().get_pointer().warp(Gdk.Screen.get_default(),wx+window.get_allocated_width()//2,wy+7)
        flush()
        wx,wy=window.get_position()
        pix=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),wx,wy,*window.get_size())
        pix.savev(str(outputs/(name+'.png')),'png',[],[])
    capture('open')
    win.table.set_cursor(Gtk.TreePath.new_from_string('0'));win.table.grab_focus()
    capture('selected')
    print('size',tuple(win.get_size()),flush_text(win))
    if args.baseline:
        (outputs/'result.json').write_text(json.dumps(dict(passed=True,rows=['open','selected'],scope='Stock Linux baseline only; not native parity.'))+'\n')
        win.destroy();shell.destroy();return
    x=C.CDLL('libX11.so.6'); t=C.CDLL('libXtst.so.6')
    x.XOpenDisplay.argtypes=[C.c_char_p]; x.XOpenDisplay.restype=C.c_void_p
    d=x.XOpenDisplay(None);assert d
    x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p]
    x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)]
    x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
    t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
    t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
    t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong]
    checks=[]
    def root_capture(name):
        wx,wy=win.get_position()
        Gdk.Display.get_default().get_default_seat().get_pointer().warp(Gdk.Screen.get_default(),wx+win.get_allocated_width()//2,wy+7)
        flush()
        root=Gdk.get_default_root_window()
        frame=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height())
        frame.savev(str(outputs/(name+'.png')),'png',[],[])
    def focus():
        xid=C.c_ulong();revert=C.c_int()
        x.XGetInputFocus(d,C.byref(xid),C.byref(revert))
        return xid.value
    def key(*keys,seconds=.09):
        codes=[x.XKeysymToKeycode(d,Gdk.keyval_from_name(k)) for k in keys]
        assert all(codes),keys
        for code in codes:t.XTestFakeKeyEvent(d,code,True,0)
        for code in reversed(codes):t.XTestFakeKeyEvent(d,code,False,0)
        x.XFlush(d);flush(seconds)
    def click_xy(px,py,seconds=.09):
        t.XTestFakeMotionEvent(d,-1,px,py,0)
        for state in (1,0):t.XTestFakeButtonEvent(d,1,state,0)
        x.XFlush(d);flush(seconds)
    def click(widget,px=None,py=None,seconds=.09):
        ox,oy=win.get_window().get_origin()[-2:]
        xx,yy=widget.translate_coordinates(win,0,0)
        click_xy(ox+xx+(px if px is not None else widget.get_allocated_width()//2),
                 oy+yy+(py if py is not None else widget.get_allocated_height()//2),seconds)
    def row_click(widget,path,seconds=.09):
        rect=widget.get_background_area(Gtk.TreePath.new_from_string(path),widget.get_column(0))
        ox,oy=widget.get_bin_window().get_origin()[-2:]
        click_xy(ox+55,oy+rect.y+rect.height//2,seconds)
    def modal(window_title,callback):
        results=[]
        def drive():
            for top in Gtk.Window.list_toplevels():
                if top.is_visible() and isinstance(top,Gtk.Dialog) and top.get_title()==window_title:
                    try: callback(top);results.append('ok')
                    except BaseException as exc:
                        results.append(repr(exc));top.response(Gtk.ResponseType.CANCEL)
                    return False
            return True
        GLib.timeout_add(160,drive)
        return results
    def check(what,condition):
        assert condition,(what,win.status.get_text(),win.get_focus(),win.query.get_text(),len(win.store))
        checks.append(what)
        print('PASS',what,flush=True)
    check('X11 focus belongs to viewer',focus()==win.get_window().get_xid())
    check('first event and inline General',win.selected()==records[0] and win.views[0].get_buffer().get_char_count()>20)
    def track(bar):
        ww,hh=bar.get_allocated_width(),bar.get_allocated_height()
        xx,yy=bar.translate_coordinates(win,0,0)
        ox,oy=win.get_position()
        rgb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),ox+xx,oy+yy,ww,hh)
        rgba=rgb.get_pixels();stride=rgb.get_rowstride();ch=rgb.get_n_channels()
        points=( [(xx,yy) for xx in range(ww-30,ww-22) for yy in range(3,9)] if ww>hh else
                 [(xx,yy) for yy in range(hh-30,hh-22) for xx in range(3,9)] )
        return {tuple(rgba[y*stride+x*ch:y*stride+x*ch+3]) for x,y in points}
    scroll=win.table.get_parent()
    bars=(scroll.get_hscrollbar(),scroll.get_vscrollbar())
    colors=[track(bar) for bar in bars]
    print('TROUGH DIAGNOSTIC',colors,flush=True)
    check('stock scroll track matches sealed Linux baseline solid gray',
          all(c=={(192,192,192)} for c in colors))
    (outputs/'known-discrepancies.json').write_text(json.dumps({'scrollbar':'Both sealed Linux baseline and candidate render solid gray; older stipple expectation fails. Not native scrollbar acceptance.'},indent=2)+'\n')
    hbar=bars[0]
    bx,by=hbar.translate_coordinates(win,0,0)
    ox,oy=win.get_window().get_origin()[-2:]
    t.XTestFakeMotionEvent(d,-1,ox+bx+hbar.get_allocated_width()-8,oy+by+8,0)
    t.XTestFakeButtonEvent(d,1,1,0);x.XFlush(d);flush(.22)
    t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);flush(.09)
    check('horizontal stepper pans the event columns',scroll.get_hadjustment().get_value()>0)
    click(hbar,8)
    scroll.get_hadjustment().set_value(0)
    row_click(win.table,'2')
    check('row pointer selects correct event',win.selected()==records[2])
    key('Down')
    check('table keyboard moves inline details',win.selected()==records[3] and '1045' in win.detail_title.get_text())
    click(win.detail_book.get_tab_label(win.detail_book.get_nth_page(1)))
    check('Details tab shows structured event',win.detail_book.get_current_page()==1 and win.views[1].get_buffer().get_char_count()>100)
    capture('details')
    key('Control_L','f')
    check('Ctrl+F owns filter',win.query.has_focus())
    for k in 'printer':key(k,seconds=.015)
    wait(lambda:len(win.store)==12 and not win.rendering)
    check('literal search',all(r[3]=='Print Spooler' for r in win.store))
    capture('search')
    key('F3')
    check('F3 advances',win.selected()==records[6])
    key('Shift_L','F3')
    check('Shift+F3 previous',win.selected()==records[2])
    key('Shift_L','F3')
    check('navigation wraps',win.selected()==records[46])
    key('Control_L','f');key('Escape');wait(lambda:len(win.store)==48)
    check('Escape clears query and resets selection',win.query.get_text()=='' and win.selected()==records[0])
    key('Tab')
    check('Tab enters field selector',win.get_focus() is win.field or win.get_focus().is_ancestor(win.field))
    click(win.field,win.field.get_allocated_width()-8)
    root_capture('field-menu')
    key('Escape')
    check('Escape dismisses field popup without commit',win.field.get_active()==0 and win.popup is None)
    click(win.field,win.field.get_allocated_width()-8)
    click(win.query)
    check('outside click dismisses field popup',win.popup is None)
    check('outside press transfers focus to query',win.query.has_focus() and focus()==win.get_window().get_xid())
    key('Tab');key('F4')
    check('F4 opens shared field list',win.popup is not None and win.popup.has_grab())
    key('Down');key('Tab')
    check('Tab commits and transfers focus',win.field.get_active()==1 and win.popup is None and (win.get_focus() is win.severity or win.get_focus().is_ancestor(win.severity)))
    click(win.clear);wait(lambda:win.field.get_active()==0)
    key('Control_L','f');key('Tab');key('Down');key('Down')
    check('field keyboard selection',win.field.get_active()==2)
    key('Control_L','f')
    for k in 'network':key(k,seconds=.015)
    wait(lambda:len(win.store)==12)
    check('source field filter',all(r[3]=='Network' for r in win.store))
    click(win.severity,win.severity.get_allocated_width()-8)
    key('Down');key('Down');key('Return')
    wait(lambda:not win.timer and not win.rendering)
    check('severity popup combined with field',win.severity.get_active()==2 and len(win.store)==0)
    capture('empty')
    click(win.clear);wait(lambda:len(win.store)==48)
    check('pointer clears combined filters',all(w.get_active()==0 for w in (win.severity,win.field,win.period)))
    # Freeze only the viewer's query time source, never change the system clock.
    from types import SimpleNamespace
    with patch.object(viewer,'time',SimpleNamespace(time_ns=lambda:records[0]['time']*1000000)):
        click(win.period)
        popup=win.popup
        left,top=popup.get_position()
        click_xy(left+12,top+1+13+6)
        wait(lambda:len(win.store)==2 and not win.rendering)
        check('pointer time range includes both boundaries',win.period.get_active()==1 and win.selected()==records[0])
        capture('last-hour')
    click(win.clear);wait(lambda:len(win.store)==48)
    row_click(win.tree,'0:2');wait(lambda:len(win.store)==12)
    check('local Security distinct from auth',win.source=='own' and win.channel=='Security' and not calls)
    row_click(win.tree,'1:6')
    check('unavailable Audit rejected with reason',win.source=='own' and 'unavailable' in win.status.get_text())
    capture('unavailable')
    row_click(win.tree,'1:3');wait(lambda:not win.reading and len(win.store)==1)
    check('Linux auth selected',win.selected()['metadata']['log_provider']=='auth')
    with patch.object(Broker,'catalogue',side_effect=OSError('reader down')),patch.object(Broker,'read',return_value=ReadResult((),error='System log reader unavailable.')):
        key('F5');wait(lambda:not win.reading and 'reader unavailable' in win.status.get_text())
        check('broker failure visible, no stale Linux record',len(win.store)==0 and not win.selected())
        check('no false source selection after catalogue failure',win.tree.get_selection().get_selected()[1] is None)
    key('F5');wait(lambda:not win.reading and len(win.store)==1)
    check('broker retry restores selected source',win.selected()['metadata']['log_provider']=='auth')
    row_click(win.tree,'1:0',seconds=.015)
    row_click(win.tree,'1:7',seconds=.015)
    wait(lambda:not win.reading and len(win.store)==1 and win.source=='dpkg')
    check('latest log wins during pending read',win.selected()['metadata']['log_provider']=='dpkg')
    row_click(win.tree,'0');wait(lambda:len(win.store)==48)
    click(win.table.get_column(4).get_button())
    check('event column sorts ascending',win.store[0][4]=='1042')
    click(win.table.get_column(4).get_button())
    check('event column sorts descending',win.store[0][4]=='1089')
    old=win.selected()['metadata']['uid'];key('F5');wait(lambda:len(win.store)==48 and not win.reading)
    check('F5 retains selected UID after sort',win.selected()['metadata']['uid']==old)
    key('Alt_L','v');root_capture('view-menu');key('d')
    check('Alt+V D hides Details',not win.detail_pane.get_visible())
    key('Alt_L','v');key('a')
    check('Alt+V A hides Actions',not win.actions.get_visible())
    key('Alt_L','v');key('f')
    check('Alt+V F hides filter bar',not win.toolbar.get_visible())
    capture('list-view')
    key('Control_L','f')
    check('Ctrl+F restores hidden toolbar',win.toolbar.get_visible() and win.query.has_focus())
    key('Alt_L','v');key('d');key('Alt_L','v');key('a')
    check('View restores panes',win.actions.get_visible() and win.detail_pane.get_visible())
    click(win.buttons['Copy Details'])
    check('copy selected event',json.loads(Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).wait_for_text())==win.selected())
    def props(top):
        capture('properties',top)
        assert focus()==top.get_window().get_xid()
        key('Escape')
    responses=modal('Event Properties',props)
    row_click(win.table,str(win.table.get_visible_range()[0].get_indices()[0]+1));key('Return');flush()
    check('Enter opens Properties, Escape restores focus',responses==['ok'] and focus()==win.get_window().get_xid())
    with patch.object(viewer,'read_events',side_effect=OSError('fixture failure')):
        key('F5');wait(lambda:not win.reading and 'could not be read' in win.status.get_text())
        check('failure clears stale details',not len(win.store) and not win.selected() and not win.buttons['Properties...'].get_sensitive())
        capture('failure')
    click(win.buttons['Refresh']);wait(lambda:len(win.store)==48)
    check('pointer refresh recovers',not win.reading)
    win.query.set_text('Windows Setup');wait(lambda:len(win.store)==12 and not win.rendering)
    rows=[win.index.events[m[6]] for m in win.store]
    dest=Path.home()/'filtered.jsonl'
    def dismiss(top):
        capture('save-as',top)
        key('Escape')
    saved=modal('Save As',dismiss)
    key('Control_L','s')
    check('real Save As, Escape leaves no files',saved==['ok'] and not (Path.home()/'Events.jsonl').exists() and not win.exporting)
    def accept(top):
        top.filename.set_text(str(dest))
        key('Return')
    saved=modal('Save As',accept)
    key('Control_L','s');wait(lambda:dest.exists() and not win.exporting)
    check('real Save As Enter writes only filtered events',saved==['ok'] and [json.loads(s) for s in dest.read_text().splitlines()]==rows)
    dest.unlink()
    with patch.object(viewer,'choose_file',return_value=dest):
        click(win.buttons['Save Events As...']);wait(lambda:dest.exists() and not win.exporting)
        check('Save filtered snapshot in sorted order',[json.loads(line) for line in dest.read_text().splitlines()]==rows)
    with patch.object(viewer,'choose_file',return_value=Path.home()/'absent'/'events.jsonl'),patch.object(viewer,'message_box') as error:
        key('Control_L','s');wait(lambda:not win.exporting and error.called)
        check('failed export remains retryable',win.buttons['Save Events As...'].get_sensitive())
    capture('failed-export')
    with patch.object(viewer,'choose_file',return_value=dest):
        key('Control_L','s');wait(lambda:not win.exporting and 'Saved 12 events.' in win.status.get_text())
        check('successful save after error preserves content',[json.loads(line) for line in dest.read_text().splitlines()]==rows)
    win.clear_filters();wait(lambda:len(win.store)==48)
    row_click(win.table,'1')
    click(win.detail_book.get_tab_label(win.detail_book.get_nth_page(0)))
    win.table.grab_focus();flush()
    win.resize(600,395);flush(.24)
    capture('narrow')
    check('compact window fits 600px',win.get_size().width<=600)
    win.resize(740,440);flush(.2)
    if args.size=='1280x720':
        win.resize(1100,640);flush(.2);capture('large')
        check('resized client reaches large allocation',win.get_size().width==1100)
    win.clear_filters();wait(lambda:len(win.store)==48)
    huge=event('Long '+('Q'*3600),source='S'*128,code='Z'*128)
    huge['time']=10**50
    with patch.object(viewer,'read_events',lambda _:ReadResult((huge,))):
        win.refresh();wait(lambda:len(win.store)==1 and not win.reading and not win.rendering)
        capture('long-fields')
        check('long provider, ID, oversized timestamp remain bounded',win.store[0][1]=='Unknown' and win.get_size().width<=1100 and win.selected()==huge)
    win.refresh();wait(lambda:len(win.store)==48)
    beats=[]
    tick=GLib.timeout_add(20,lambda:beats.append(time.monotonic()) or True)
    many=tuple(record(i) for i in range(10000))
    with patch.object(viewer,'read_events',lambda p:ReadResult(many,2,True)):
        start=time.monotonic();win.refresh();wait(lambda:not win.reading and not win.rendering and len(win.store)==10000)
        elapsed=time.monotonic()-start
        check('10000 events, skipped/truncated notice, UI heartbeat',len(beats)>2 and 'malformed' in win.status.get_text() and 'omitted' in win.status.get_text())
        win.query.set_text('Record 9999');wait(lambda:len(win.store)==1 and not win.rendering)
        check('filter last of 10000 events','9999' in win.selected()['message'])
    GLib.source_remove(tick)
    row_click(win.tree,'1:0',seconds=.015)
    key('Alt_L','F4');flush(.2)
    check('close during read discards callback',not win.alive)
    win=build('eventvwr',shell);win.show_all();wait(lambda:not win.reading and len(win.store)==48)
    check('reopen uses unfiltered default view',win.source=='own' and win.channel is None and win.query.get_text()=='' and win.actions.get_visible() and win.detail_pane.get_visible())
    from copy import deepcopy
    from win95lx.control_panel.theme_appearance import appearance,DEFAULT_COLORS
    from win95lx.apps.desktop_themes import controller_for
    controller=controller_for(shell)
    from dataclasses import replace
    palette=int(os.environ.get('WIN95LX_EVENT_PALETTE','3'));assert palette in(1,3)
    shell.display_preferences=replace(shell.display_preferences,palette=palette)
    appearance.set_stock_display(palette==1)
    theme_rows=[]
    from win95lx.assets import native_palette
    engine=native_palette.library();root=Gdk.get_default_root_window()
    engine_path=Path(engine._name)if engine is not None else None
    (outputs/'render-runtime.json').write_text(json.dumps(dict(palette=palette,screen=[root.get_width(),root.get_height()],depth=root.get_visual().get_depth(),engine='python'if engine is None else str(engine_path),engine_sha256=hashlib.sha256(engine_path.read_bytes()).hexdigest()if engine_path else None,abi=None if engine is None else engine.win95lx_palette_abi(),locale=os.environ.get('LANG'),dpi=Gtk.Settings.get_default().get_property('gtk-xft-dpi')/1024),indent=2)+'\n')
    samples=[('stock',deepcopy(DEFAULT_COLORS))]
    samples.extend((name,theme['colors'])for name,theme in controller.themes.items()if 'colors'in theme)
    custom=deepcopy(DEFAULT_COLORS)
    custom.update(Window=[223,237,211],WindowText=[38,43,61],ButtonFace=[173,185,202],ButtonText=[32,43,54],Hilight=[107,37,83],HilightText=[255,243,202])
    samples.append(('custom-independent',custom))
    def rgb(value):return tuple(round(v*255)for v in (value.red,value.green,value.blue))
    for n,(name,colors)in enumerate(samples):
        appearance.update('colors',colors);flush(.12)
        before=win.selected();win.query.set_text('Record');flush(.35)
        check(name+' preserves query and record',win.query.get_text()=='Record'and len(win.store)==48 and win.selected()==before)
        def themed(widget,role):
            got=rgb(widget.get_style_context().get_background_color(Gtk.StateFlags.NORMAL))
            want=tuple(appearance.display_color(role))
            check(name+' '+type(widget).__name__+' '+role,got==want)
        themed(win.query,'Window');themed(win.table,'Window');themed(win,'ButtonFace')
        root_capture('theme-%02d'%n)
        for widget,label in ((win.query,'search'),(win.views[0],'details')):
            xx,yy=widget.translate_coordinates(win,0,0);ox,oy=win.get_position()
            px=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),ox+xx+widget.get_allocated_width()-7,oy+yy+widget.get_allocated_height()-7,1,1)
            actual=tuple(px.get_pixels()[:3]);expected=tuple(appearance.display_color('Window'))
            print('ROOT COLOR',name,label,actual,expected,flush=True)
            check(name+' '+label+' actual root Window pixel',actual==expected)
        if name=='Dangerous Creatures (256 color)':
            def pixel(widget,px,py):
                xx,yy=widget.translate_coordinates(win,0,0);wx,wy=win.get_position()
                pix=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),wx+xx+px,wy+yy+py,1,1)
                return tuple(pix.get_pixels()[:3])
            def background(widget):return pixel(widget,widget.get_allocated_width()-7,widget.get_allocated_height()-7)
            role=tuple(appearance.display_color('Window'));assert role==(184,184,184)
            from win95lx.control_panel.display_preferences import color_256,packed_color
            ordinary=color_256(packed_color(role));assert ordinary!=role
            picture_rgb=bytearray(v for i in range(256)for v in(i,(i*17)%256,(i*37)%256));picture_rgb[(8*16+8)*3:(8*16+8)*3+3]=bytes(role)
            picture=viewer.GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(bytes(picture_rgb)),viewer.GdkPixbuf.Colorspace.RGB,False,8,16,16,48)
            from win95lx.control_panel import display_preferences as dp
            original_convert=dp.color_surface
            def inspect_frame(surface,palette):
                result=original_convert(surface,palette)
                if (surface.get_width(),surface.get_height())==tuple(win.get_size()):
                    import struct
                    print('FRAME UNIQUE',len(set(struct.unpack('='+str(surface.get_width()*surface.get_height())+'I',surface.get_data()))),flush=True)
                    area=win.query.get_icon_area(Gtk.EntryIconPosition.PRIMARY);qx,qy=win.query.translate_coordinates(win,0,0);px=qx+area.x+area.width//2;py=qy+area.y+area.height//2
                    for tag,image in (('raw',surface),('converted',result)):
                        off=py*image.get_stride()+px*4;data=image.get_data();print('ICON STAGE',tag,px,py,tuple(data[off+i]for i in (2,1,0)),flush=True)
                    regions=win.win95_register_qualified_region.__self__
                    for region in regions:
                        if hasattr(region,'mask')and region.x<=px<region.x+region.mask.get_width()and region.y<=py<region.y+region.mask.get_height():
                            region.mask.flush();alpha=region.mask.get_data()[(py-region.y)*region.mask.get_stride()+px-region.x]
                            if alpha:print('ICON QUALIFICATION',region.x,region.y,region.mask.get_width(),region.mask.get_height(),alpha,flush=True)
                return result
            with patch.object(dp,'color_surface',inspect_frame):
                win.query.set_icon_from_pixbuf(Gtk.EntryIconPosition.PRIMARY,picture);flush(.15)

            rect=win.query.get_icon_area(Gtk.EntryIconPosition.PRIMARY)
            print('ICON PIXEL',rect.x,rect.y,rect.width,rect.height,pixel(win.query,rect.x+rect.width//2,rect.y+rect.height//2),'ordinary',ordinary,flush=True)
            root_capture('ordinary-icon-diagnostic')
            check('identical RGB ordinary Entry icon still converts',pixel(win.query,rect.x+rect.width//2,rect.y+rect.height//2)==ordinary)
            check('icon transition clears previous Entry qualification',background(win.query)==ordinary)
            win.query.set_icon_from_pixbuf(Gtk.EntryIconPosition.PRIMARY,None);flush(.15)
            check('removing ordinary icon restores background qualification',background(win.query)==role)
            view=win.views[0];buffer=view.get_buffer();text=buffer.get_text(buffer.get_start_iter(),buffer.get_end_iter(),True)
            buffer.set_text('');buffer.insert_pixbuf(buffer.get_start_iter(),picture);flush(.15)
            rect=view.get_iter_location(buffer.get_start_iter());ix,iy=view.buffer_to_window_coords(Gtk.TextWindowType.WIDGET,rect.x,rect.y)
            check('identical RGB ordinary TextView image still converts',pixel(view,ix+8,iy+8)==ordinary)
            buffer.set_text(text);flush(.15)
            check('image removal restores plain TextView qualification',background(view)==role)
            buffer.select_range(buffer.get_start_iter(),buffer.get_end_iter());flush(.1)
            check('selection is retained during background repaint',buffer.get_has_selection())
            buffer.place_cursor(buffer.get_start_iter());flush(.1)
            check('selection clear restores field background',background(view)==role)
            root_capture('ownership-ordinary-content-cleared')
        listeners=len(appearance.listeners)
        def themed_properties(top):
            themed(top,'ButtonFace')
            capture('theme-%02d-properties'%n,top)
            assert focus()==top.get_window().get_xid()
            key('Escape')
        responses=modal('Event Properties',themed_properties)
        win.table.grab_focus();key('Return');flush()
        print('PROPERTIES STATE',name,responses,len(appearance.listeners),listeners,focus(),win.get_window().get_xid(),flush=True)
        wait(lambda:bool(responses)and focus()==win.get_window().get_xid())
        check(name+' themed Properties keyboard close and listener release',responses==['ok']and len(appearance.listeners)==listeners and focus()==win.get_window().get_xid())
        fresh=build('eventvwr',shell);fresh.show_all();fresh.present();wait(lambda:not fresh.reading and len(fresh.store)==48)
        themed(fresh,'ButtonFace');themed(fresh.query,'Window')
        capture('theme-%02d-fresh'%n,fresh)
        fresh.destroy();win.present();flush()
        check(name+' fresh window listener release and pending query retention',len(appearance.listeners)==listeners and win.query.get_text()=='Record')
        theme_rows.append(dict(name=name,colors=deepcopy(colors),display={k:appearance.display_color(k)for k in colors},screen=args.size,palette=palette))
    appearance.update('colors',DEFAULT_COLORS);win.query.set_text('');flush(.35)
    (outputs/'themes.json').write_text(json.dumps(theme_rows,indent=2)+'\n')
    click(win.field)
    popup=win.popup
    win.destroy();flush()
    check('parent destruction releases popup grab',popup.finished and not popup.has_grab() and Gtk.grab_get_current() is None)
    x.XCloseDisplay(d)
    (outputs/'report.json').write_text(json.dumps(dict(checks=checks,viewport=args.size,depth=24,source=hashlib.sha256(Path(viewer.__file__).read_bytes()).hexdigest(),calls=calls,
        seconds_load_10000=elapsed,ticks=len(beats),worst_heartbeat_gap=max(b-a for a,b in zip(beats,beats[1:])),
        scope='Owned Xvfb, XTest, temporary home, synthetic broker. Shared Save As Enter/Escape plus stubbed chooser for forced error and sorted export. Owned Xvfb in isolated KVM; no active-desktop authorization or native-pixel acceptance.'),indent=2)+'\n')
    (outputs/'result.json').write_text(json.dumps(dict(passed=True,rows=checks,themes=len(theme_rows),size=args.size,scope='Isolated synthetic Event Viewer input/theme regression; not native pixel parity.'),indent=2)+'\n')
    win.destroy();shell.destroy()

def flush_text(win):
    return win.status.get_text()

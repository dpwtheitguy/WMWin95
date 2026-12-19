"""All shipped Themes presets through real chooser/Apply input on owned X11.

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
    from theme_selected_effects import before_effects,assert_selected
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
    def address_icon_receipt(name,index):
        # Independent expected cell: selected original PNG plus system Window
        # brush, through the public palette pipeline, not computer_view.draw.
        import cairo
        from win95lx.shell.widgets import Painter
        from win95lx.shell.computer_view import geometry
        from win95lx.assets.live_regions import tagged_context,present
        from win95lx.control_panel.display_preferences import color_surface
        from win95lx.control_panel.theme_appearance import appearance
        win=next(w for w in reversed(shell.state.windows)if w.kind=='computer')
        wx,wy,ww,wh=geometry(win);px=wx+4+56;py=wy+46+(46 if win.toolbar else 0)+1
        source=controller.themes[name]['icons'].get('computer',{}).get('small',str(a.assets/'my-computer-16.png'))
        original=cairo.ImageSurface.create_from_png(source)
        root=Gdk.get_default_root_window();width,height=root.get_width(),root.get_height()
        frame=cairo.ImageSurface(cairo.FORMAT_RGB24,width,height);cr=tagged_context(cairo.Context(frame),width,height,appearance.color_state);p=Painter(cr,shell.font)
        # Ensure the >256-color branch is exercised independently of fixture wallpaper.
        for n in range(300):
            cr.set_source_rgb((n%256)/255,(n//256)/255,((n*19)%256)/255);cr.rectangle(n,height-2,1,1);cr.fill()
        source=str(a.assets/'explorer-address-left.png')
        original=cairo.ImageSurface.create_from_png(source);p.image(original,px-56,py-1)
        role_index=a.assets/'explorer-color-roles.json'
        if role_index.exists():
            # Independent per-pixel projection of sealed native role data. Do
            # not call the production artwork/BodyFrame renderer as an oracle.
            import zlib
            from win95lx.apps.theme_frame import SYSTEM_COLORS
            entry=json.loads(role_index.read_text())['parts']['address-left']
            codes=zlib.decompress((a.assets/entry['cells']).read_bytes())
            for yy in range(17):
                for xx in range(20):
                    role=codes[(yy+1)*76+xx+56]
                    if role<25:p.fill(px+xx,py+yy,1,1,SYSTEM_COLORS[role])

        stock=cairo.ImageSurface.create_from_png(str(a.assets/'my-computer-16.png'))
        cells=[('address',px,py,20,17)]
        p.fill(wx+5,wy+5,15,16,'ActiveTitle')
        cr.save();cr.rectangle(wx+5,wy+5,15,16);cr.clip();p.image(stock,wx+5,wy+5);cr.restore()
        cells.append(('caption',wx+5,wy+5,15,16))
        width=ww-8;last=max(max(120,round(width*.30))+60,width-215);sy=wy+wh-23
        p.bevel(wx+4+last+2,sy,width-last-2,18,True);p.image(stock,wx+4+last+5,sy+1)
        cells.append(('status',wx+4+last+5,sy+1,16,16))
        from win95lx.shell import taskbar
        tx=taskbar.START_X+shell.task_order.index(win)*(160+taskbar.BUTTON_GAP)
        taskbar.draw_task_button(p,win.title,stock,tx,height-28+4,160,True)
        cells.append(('task',tx+3,height-28+7,16,16))
        result=present(frame,color_surface(frame,shell.display_preferences.palette),shell.display_preferences.palette,cr)
        result.flush();data=result.get_data();stride=result.get_stride()
        receipts=[]
        for cell,cx,cy,cw,ch in cells:
            actual=Gdk.pixbuf_get_from_window(root,cx,cy,cw,ch);raw=actual.get_pixels();rs=actual.get_rowstride();channels=actual.get_n_channels()
            expected=cairo.ImageSurface(cairo.FORMAT_RGB24,cw,ch);ctx=cairo.Context(expected);ctx.set_source_surface(result,-cx,-cy);ctx.paint();expected.write_to_png(str(a.output/('%02d-%s-expected.png'%(index,cell))))
            actual.savev(str(a.output/('%02d-%s-actual.png'%(index,cell))),'png',[],[])
            differences=0
            for yy in range(ch):
                for xx in range(cw):
                    off=(cy+yy)*stride+(cx+xx)*4;rgb=tuple(data[off+i]for i in ((2,1,0)if sys.byteorder=='little'else(1,2,3)))
                    q=yy*rs+xx*channels;differences+=rgb!=tuple(raw[q:q+3])
            assert differences==0,(name,cell,'window icon cell differs',differences)
            receipts.append({'cell':cell,'rect':[cx,cy,cw,ch],'differing_pixels':differences})
        return {'rect':[px,py,20,17],'differing_pixels':0,'window_cells':receipts,'scope':'native desktop/window icon ownership; expected stock window art through palette pipeline, not full native geometry acceptance'}
    shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.15)
    window=DesktopThemesWindow(shell);window.saver_host=None # skip deferred preparation, keep real non-saver providers
    shell.accessory_windows['themes']=window
    window.show_all();focus(window);controller=window.controller
    errors=[];window.error=lambda error:errors.append(str(error))
    names=sorted(controller.store.builtins,key=str.casefold);rows=[]
    selected=tuple(getattr(a,'theme_components',tuple(n for n in COMPONENTS if n!='screensaver')))
    assert selected and 'screensaver'not in selected and all(n in COMPONENTS for n in selected)
    try:
        for index,name in enumerate(names):
            click(window,('theme',));assert window.popup_window
            key('Home')
            for _ in range(window.names.index(name)):key('Down')
            key('Return');assert controller.pending.name==name
            for component in COMPONENTS:
                if (component in controller.pending.components)!=(component in selected):click(window,('component',component))
            assert controller.pending.components==selected
            baseline=before_effects(shell,controller);target=deepcopy(controller.themes[name]);generation=getattr(controller,'effect_generation',0)
            capture('%02d-pending'%index)
            began=time.monotonic();click(window,('apply',));elapsed=time.monotonic()-began
            assert not errors,(name,errors)
            assert controller.applied.name==name and controller.effect_generation==generation+1
            checks=selected
            empty=not target['wallpaper']['file']
            if empty:checks=tuple(n for n in selected if n!='wallpaper')
            receipt=assert_selected(shell,controller,target,checks,baseline,pump=pump)
            if empty:
                assert shell.wallpaper.name=='(None)' and not controller.providers['wallpaper'].export_current()['file']
                receipt['wallpaper']={'empty_desktop':True}
            actual_current=controller.capture_current()
            unselected=[n for n in COMPONENTS if n not in selected and n in baseline['current']]
            for component in unselected:assert actual_current[component]==baseline['current'][component],(name,'unselected component changed',component)
            capture('%02d-applied'%index)
            window.hide();shell.open('computer');pump(.10);focus(shell);capture('%02d-desktop-explorer'%index)
            address=address_icon_receipt(name,index)
            if getattr(a,'band_resize',False):
                win=next(w for w in reversed(shell.state.windows)if w.kind=='computer')
                original=(win.x,win.y,win.width,win.height)
                assert win.restored_bounds is None
                double_title(win);assert win.restored_bounds is not None,(name,'title double-click did not maximize')
                capture('%02d-maximized-bands'%index)
                double_title(win);assert win.restored_bounds is None and original==(win.x,win.y,win.width,win.height),(name,'restore changed bounds')
                capture('%02d-restored-bands'%index)

            if getattr(a,'band_navigation',False):
                key('Home');key('Down');key('Return');pump(.10)
                control=shell.state.active;assert control.kind=='control',(name,'keyboard Control Panel open')
                capture('%02d-control-bands'%index)
                def tool(command):
                    rect=next(r for r in shell.hits if r[-1]==('explorer-tool',control,command))
                    assert move(display,-1,int(rect[0]+rect[2]//2),int(rect[1]+rect[3]//2),0)
                    assert button(display,1,1,0)and button(display,1,0,0);sync(display,0);pump(.10)
                tool('up');assert control.kind=='computer' and control.back_history,(name,'Up')
                capture('%02d-back-enabled-bands'%index)
                tool('back');assert control.kind=='control',(name,'Back')
            window.show();focus(window)
            row={'theme':name,'components':list(selected),'effects':receipt,'apply_workflow_seconds':elapsed,'generation':controller.effect_generation,'address_icon':address,'unselected_preserved':unselected}
            rows.append(row);(a.output/'result.json').write_text(json.dumps({'completed':rows,'total_presets':len(names),'scope':'Real chooser and Apply; selected real providers and desktop/Explorer captures. No native whole-window parity, saver or audible playback claim.'},indent=2)+'\n')
        assert len(rows)==len(names)
    finally:
        window.destroy();shell.destroy();pump()
        api(x,'XCloseDisplay',I,D)(display)

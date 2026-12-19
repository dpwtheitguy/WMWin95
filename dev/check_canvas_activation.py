#!/usr/bin/env python3
"""Physically verify legacy canvas/native GTK activation on an owned X11 display.

No guest input, host preferences, package operations or reference VM actions.
Every run redirects bytecode lookup to a fresh absent prefix and disables writes.
"""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import uuid

ROOT = next(p for p in Path(__file__).resolve().parents if (p/'WIN95LX_PLAN.md').is_file())

def exercise(a):
    sys.path[:0] = [str(ROOT/'dev'), str(ROOT/'tools')]
    from owned_x11 import owns_display
    from candidate_scope import inventory
    assert sys.dont_write_bytecode and sys.pycache_prefix and not Path(sys.pycache_prefix).exists()
    assert owns_display(os.environ['DISPLAY'],a.display_pid);before=inventory(a.source);assets_root=a.assets;assets_before=inventory(assets_root);
    if a.asset_manifest is not None:assert assets_before==json.loads(a.asset_manifest.read_text())
    if a.source_manifest is not None:assert before==json.loads(a.source_manifest.read_text())
    sys.path.insert(0,str(a.source))
    import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
    from gi.repository import Gtk,Gdk,GLib
    from win95lx.shell.app import Shell
    errors=[]
    cleaning=False
    def error_hook(typ,val,tb):
        errors.append(repr(val));sys.__excepthook__(typ,val,tb)
    sys.excepthook=error_hook
    shell=Shell(assets_root);shell.disconnect_by_func(Gtk.main_quit);shell.show_all()
    x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None);x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p];x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)];t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
    def settle():
     end=time.monotonic()+.18
     while time.monotonic()<end:
      while Gtk.events_pending():Gtk.main_iteration_do(False)
      time.sleep(.002)
     if not cleaning:assert not errors,errors
     Gdk.Display.get_default().sync()
    def click(px,py):
     t.XTestFakeMotionEvent(d,-1,int(px),int(py),0);t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);settle()
    def key(*names):
     codes=[x.XKeysymToKeycode(d,Gdk.keyval_from_name(k))for k in names]
     for code in codes:t.XTestFakeKeyEvent(d,code,1,0)
     for code in reversed(codes):t.XTestFakeKeyEvent(d,code,0,0)
     x.XFlush(d);settle()
    def focus():
     v=C.c_ulong();r=C.c_int();x.XGetInputFocus(d,C.byref(v),C.byref(r));return v.value
    cases=[]
    queries=[];draw_counts=[]
    helper=getattr(shell,'canvas_activation',None)
    if helper is not None:
     original_query=helper.query_focused
     def measured_query():
      started=time.perf_counter_ns()
      try:return original_query()
      finally:queries.append((time.perf_counter_ns()-started)/1e6)
     helper.query_focused=measured_query
     original_draw=shell.draw_desktop
     def measured_draw(*args):
      n=len(queries)
      try:return original_draw(*args)
      finally:
       count=len(queries)-n;draw_counts.append(count);assert count==1,('Root focus query count',count)
     shell.draw_desktop=measured_draw

    def frame(name):
     Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),0,0,shell.width,shell.height).savev(str(a.output/(name+'.png')),'png',[],[])
    def pixel(px,py):return list(Gdk.pixbuf_get_from_window(shell.get_window(),int(px),int(py),1,1).get_pixels()[:3])
    def record(name,active,expected_owner):
     actual=pixel(win.x+150,win.y+8);want=[0,0,128]if active else[128,128,128]
     row=dict(name=name,focus=focus(),expected_focus=expected_owner,selected=id(shell.state.active),model=id(win),minimized=win.minimized,pixel=actual,expected_pixel=want)
     cases.append(row);frame(name)
     assert row['focus']==expected_owner,row
     assert shell.state.active is win and not win.minimized,row
     assert actual==want,row
     assert (shell.active_task is win)==active,(row,shell.active_task)
    events=[]
    original_action=shell.action
    def observed_action(action,event=None):
     token=action[0]
     previous=(win.minimized if token=='task'else action[1].get_visible())if token in ('task','accessory-task')else None
     result=original_action(action,event)
     if token in ('task','accessory-task'):
      current=win.minimized if token=='task'else action[1].get_visible()
      events.append(dict(kind=token,type=str(event.type)if event else None,time=event.time if event else None,before=previous,after=current))
     return result
    try:
     if a.task_clicks:
      settle();shell.open('computer');settle();win=shell.state.active
      shell.action=observed_action
      settings=Gtk.Settings.get_default();double_ms=settings.get_property('gtk-double-click-time')
      def pump(dt):
       end=time.monotonic()+dt
       while time.monotonic()<end:
        while Gtk.events_pending():Gtk.main_iteration_do(False)
        time.sleep(.001)
      def task_hit(token):
       h=next(h for h in shell.taskbar_layer.hits if h[4]==token)
       return h[0]+h[2]/2,h[1]+h[3]/2
      def burst(token,count,slow=False):
       px,py=task_hit(token);t.XTestFakeMotionEvent(d,-1,int(px),int(py),0);x.XFlush(d)
       begin=len(events)
       for index in range(count):
        t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d)
        if slow:pump(double_ms/1000+.12)
       settle()
       result=events[begin:]
       normal=[event for event in result if event['type']=='<enum GDK_BUTTON_PRESS of type Gdk.EventType>']
       assert len(normal)==count,(count,result)
       if count>1:
        elapsed=(normal[-1]['time']-normal[0]['time'])&0xffffffff
        if slow:assert elapsed>=double_ms,(elapsed,result)
        else:
         assert elapsed<250,(elapsed,result)
         assert any('2BUTTON'in event['type']for event in result),result
         if count==3:assert any('3BUTTON'in event['type']for event in result),result
       return result
      for count,slow in [(2,False),(3,False),(1,False),(2,True)]:
       if win.minimized:
        burst(('task',win),1);settle()
       click(win.x+150,win.y+12);pump(double_ms/1000+.12)
       observed=burst(('task',win),count,slow)
       expected=bool(count%2)
       row=dict(name='internal-'+str(count)+('-slow'if slow else '-fast'),events=observed,minimized=win.minimized,expected=expected,focus=focus(),model=id(win),selected=id(shell.state.active),double_click_ms=double_ms)
       cases.append(row);frame(row['name'])
       assert win.minimized==expected,row
       assert len([e for e in observed if e['type']=='<enum GDK_BUTTON_PRESS of type Gdk.EventType>'])==count,row
       assert all(e['before']==e['after']for e in observed if '2BUTTON'in e['type']or'3BUTTON'in e['type']),row
      shell.launch_accessory('notepad');native=shell.accessory_windows['notepad'];native.move(400,170);settle()
      for count,slow in [(2,False),(3,False),(1,False),(2,True)]:
       native.show_all();native.present();settle();nx,ny=native.get_position();click(nx+150,ny+12);pump(double_ms/1000+.12)
       observed=burst(('accessory-task',native),count,slow)
       expected=not bool(count%2)
       row=dict(name='native-'+str(count)+('-slow'if slow else '-fast'),events=observed,visible=native.get_visible(),expected=expected,focus=focus(),double_click_ms=double_ms)
       cases.append(row);frame(row['name'])
       assert native.get_visible()==expected,row
       assert all(e['before']==e['after']for e in observed if '2BUTTON'in e['type']or'3BUTTON'in e['type']),row
      for count in (2,3):
       if win.minimized:burst(('task',win),1);settle()
       if focus()!=native.get_window().get_xid():burst(('accessory-task',native),1);settle()
       assert focus()==native.get_window().get_xid()
       pump(double_ms/1000+.12)
       observed=burst(('task',win),count)
       expected=count%2==0
       row=dict(name='internal-from-native-'+str(count)+'-fast',events=observed,minimized=win.minimized,expected=expected,focus=focus(),model=id(win))
       cases.append(row);frame(row['name']);assert win.minimized==expected,row
       assert all(e['before']==e['after']for e in observed if '2BUTTON'in e['type']or'3BUTTON'in e['type']),row
     else:
      settle();shell.open('computer');settle();win=shell.state.active
      click(win.x+150,win.y+12);record('canvas-active',True,shell.get_window().get_xid())
      shell.launch_accessory('themes');theme=shell.accessory_windows['themes'];theme.move(400,170);settle();tx,ty=theme.get_position();click(tx+100,ty+12);record('themes-inactive-canvas',False,theme.get_window().get_xid())
      # Exposed canvas title returns visual activity, preserving identity.
      click(win.x+150,win.y+12);record('canvas-return',True,shell.get_window().get_xid())
      shell.action(('taskbar-properties',));settle();props=shell.accessory_windows['taskbar-properties'];props.move(350,170);settle();px,py=props.get_position();click(px+100,py+12);assert props.get_skip_taskbar_hint();record('skip-taskbar-inactive-canvas',False,props.get_window().get_xid())
      # Actual layer-owned row uses its painted hit, not a direct action call.
      hit=next(h for h in shell.taskbar_layer.hits if h[4]==('task',win));click(hit[0]+hit[2]/2,hit[1]+hit[3]/2);record('task-return-not-minimize',True,shell.get_window().get_xid())
      key('Alt_L','space');record('system-popup-retains-canvas',True,shell.taskbar_layer.get_window().get_xid());key('Escape');settle()
      # A pointer grab itself must not deactivate a canvas that still owns X focus.
      shell.grab_add();settle();record('canvas-grab-retains-focus',True,shell.get_window().get_xid());shell.grab_remove()
      # Root-painted File popup retains the canvas; no ownership approximation.
      hit=next(h for h in shell.hits if h[4][0]=='file-menu' or h[4][0]=='window-menu'and h[4][2]=='File')
      click(hit[0]+hit[2]/2,hit[1]+hit[3]/2);record('file-popup-retains-canvas',True,shell.get_window().get_xid());key('Escape')
      # Dialog focus is real GTK focus, not inherited from its transient Root.
      from win95lx.apps.dialogs import message_box
      def inspect_modal():
       dialog=next(w for w in Gtk.Window.list_toplevels()if isinstance(w,Gtk.Dialog)and w.get_visible())
       settle();record('modal-inactive-canvas',False,dialog.get_window().get_xid());key('Escape');return False
      GLib.timeout_add(120,inspect_modal)
      message_box(shell,'Canvas focus test','This dialog owns input.',Gtk.MessageType.INFO)
      settle();record('after-modal-return',True,shell.get_window().get_xid())
      from win95lx.control_panel.theme_appearance import appearance
      original_colors=dict(appearance.values['colors'])
      try:
       appearance.update('colors',dict(original_colors,ActiveBorder=[12,34,56],InactiveBorder=[78,90,12]));settle()
       record('distinct-active-border',True,shell.get_window().get_xid());assert pixel(win.x+150,win.y+2)==[12,34,56]
       hit=next(h for h in shell.taskbar_layer.hits if h[4]==('accessory-task',theme));click(hit[0]+hit[2]/2,hit[1]+hit[3]/2)
       record('distinct-inactive-border',False,theme.get_window().get_xid());assert pixel(win.x+150,win.y+2)==[78,90,12]
      finally:appearance.update('colors',original_colors)
    finally:
     cleaning=True
     for window in list(shell.accessory_windows.values()):window.destroy()
     helper=getattr(shell,'canvas_activation',None)
     shell.destroy();settle();x.XCloseDisplay(d)
     cleanup=helper is None or(helper.closed and not helper.hooks and helper.pending is None)
     assert cleanup
     modules={}
     for name,module in tuple(sys.modules.items()):
      if (name=='win95lx'or name.startswith('win95lx.'))and getattr(module,'__file__',None):
       path=Path(module.__file__).resolve();rel=path.relative_to(a.source.resolve()).as_posix();assert hashlib.sha256(path.read_bytes()).hexdigest()==before[rel]['sha256'];modules[name]=str(path)
     source_same=inventory(a.source)==before
     assets_same=inventory(assets_root)==assets_before
     passed=len(cases)==(10 if a.task_clicks else 12) and not errors and source_same and assets_same and cleanup
     (a.output/'assets.json').write_text(json.dumps(assets_before,indent=2)+'\n')
     (a.output/'report.json').write_text(json.dumps(dict(task_clicks=a.task_clicks,driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_manifest_sha256=hashlib.sha256(a.source_manifest.read_bytes()).hexdigest()if a.source_manifest else None,passed=passed,source=str(a.source),before=before,unchanged=source_same,cases=cases,errors=errors,cleanup=cleanup,modules=modules,bytecode=dict(disabled=sys.dont_write_bytecode,prefix=sys.pycache_prefix,prefix_absent=not Path(sys.pycache_prefix).exists()),assets=str(assets_root),assets_unchanged=assets_same,assets_manifest_sha256=hashlib.sha256(a.asset_manifest.read_bytes()).hexdigest()if a.asset_manifest else None,root_draw_query_counts=draw_counts,query_latency_ms=dict(count=len(queries),median=__import__('statistics').median(queries)if queries else None,p95=sorted(queries)[min(len(queries)-1,int(len(queries)*.95))]if queries else None)),indent=2)+'\n')
    assert passed,'Source/assets changed, callback error or incomplete physical cases'
    print('PASS',a.size,len(cases))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'src')
    parser.add_argument('--assets',type=Path,required=True)
    parser.add_argument('--source-manifest',type=Path)
    parser.add_argument('--asset-manifest',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--size',choices=('800x600','1280x720'),default='800x600')
    parser.add_argument('--task-clicks',action='store_true',help='Run fast double/triple and slow task-click cases instead of the focus suite')
    parser.add_argument('--child',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--display-pid',type=int,help=argparse.SUPPRESS)
    a=parser.parse_args()
    for name in ('source','assets','output','source_manifest','asset_manifest'):
        value=getattr(a,name)
        if value is not None:setattr(a,name,value.resolve())
    if not __debug__ or not a.output.is_relative_to((ROOT/'private').resolve()) or a.output.is_relative_to(a.source) or a.output.is_relative_to(a.assets):
        parser.error('Use assertions and an evidence directory under private, outside the source.')
    if a.child:
        return exercise(a)
    if a.output.exists():parser.error('Use a fresh evidence directory.')
    a.output.mkdir(parents=True)
    # Set both Python's current lookup policy and the inherited child policy.
    prefix=a.output.with_name(a.output.name+'.pycache-'+uuid.uuid4().hex)
    assert not prefix.exists()
    os.environ.update(PYTHONPYCACHEPREFIX=str(prefix),PYTHONDONTWRITEBYTECODE='1')
    sys.pycache_prefix=str(prefix)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(ROOT/'dev'))
    from owned_x11 import run
    run(__file__,sys.argv[1:],size=a.size,timeout=55)
    assert not prefix.exists()

if __name__=='__main__':
    main()

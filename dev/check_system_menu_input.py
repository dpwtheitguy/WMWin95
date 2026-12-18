"""Bounded owned-X11 system-menu input audit. No runtime edits or VM control."""
import argparse,ctypes as C,hashlib,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'dev'))
from owned_x11 import run,owns_display

def child(a):
 assert owns_display(os.environ['DISPLAY'],a.display_pid)
 sys.path[:0]=[str(a.src.resolve()),str(ROOT/'tools')]
 from candidate_scope import inventory
 before=inventory(a.src)
 (a.output/'source-before.json').write_text(json.dumps(before,indent=2)+'\n')
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk
 from win95lx.shell.app import Shell
 assert Path(sys.modules[Shell.__module__].__file__).resolve().is_relative_to(a.src.resolve())
 def settle(seconds=.13):
  end=time.monotonic()+seconds
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.002)
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None)
 x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p];x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
 x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)]
 t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong]
 def focus():
  wid=C.c_ulong();rev=C.c_int();x.XGetInputFocus(d,C.byref(wid),C.byref(rev));return wid.value
 def key(*names):
  codes=[x.XKeysymToKeycode(d,Gdk.keyval_from_name(n)) for n in names];assert all(codes)
  for c in codes:t.XTestFakeKeyEvent(d,c,1,0)
  for c in reversed(codes):t.XTestFakeKeyEvent(d,c,0,0)
  x.XFlush(d);settle()
 def click(px,py):
  t.XTestFakeMotionEvent(d,-1,int(px),int(py),0)
  t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);settle(.06)
 def capture(name):
  settle();w=Gdk.get_default_root_window();Gdk.pixbuf_get_from_window(w,0,0,w.get_width(),w.get_height()).savev(str(a.output/(name+'.png')),'png',[],[])
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();settle();results=[]
 try:
  for target in ('internal-computer','gtk-notepad'):
   for command in (('m','s','x','c','r','max-r','max-m','max-s','max-x','menu-alt-f4','plain-alt-f4') + (('max-down-disabled','mouse-menu') if target=='internal-computer' else ())):
    shell.start_context=None;shell.area.queue_draw();settle()
    if target=='internal-computer':
     settle(Gtk.Settings.get_default().get_property('gtk-double-click-time')/1000+.06)
     r=next(h[:4] for h in shell.hits if h[-1]==('desktop','computer'))
     ox,oy=shell.area.get_window().get_origin()[-2:];scale=shell.pointer_scale
     px,py=ox+(r[0]+30)*scale,oy+(r[1]+16)*scale;click(px,py);click(px,py);settle()
     win=next(w for w in shell.state.windows if w.kind=='computer');assert shell.state.active is win
     original=(win.x,win.y,win.width,win.height);rootxid=shell.get_window().get_xid();assert focus()==rootxid
     def alive():return any(w is win for w in shell.state.windows)
     def bounds():return (win.x,win.y,win.width,win.height)
     def menu_open():return shell.start_context is not None
    else:
     shell.launch_accessory('notepad');settle();win=shell.accessory_windows['notepad'];closed=[];win.connect('destroy',lambda *_:closed.append(True))
     ox,oy=win.get_window().get_origin()[-2:];click(ox+100,oy+10);settle();assert focus()==win.get_window().get_xid()
     original=(*win.get_position(),*win.get_size())
     def alive():return not closed
     def bounds():return (*win.get_position(),*win.get_size()) if alive() else None
     def menu_open():return any(m.get_mapped() for m in Gtk.Menu.get_for_attach_widget(win))
    base_original=original
    if command.startswith('max-'):
     if target=='internal-computer':px,py=(win.x+100)*shell.pointer_scale,(win.y+10)*shell.pointer_scale
     else:ox,oy=win.get_window().get_origin()[-2:];px,py=ox+100,oy+10
     click(px,py);click(px,py);settle();original=bounds();assert original[2]>base_original[2]
    rec={'target':target,'command':command,'original':original,'base_original':base_original,'focus_before':focus()}

    if command!='plain-alt-f4':
     if command=='mouse-menu':click((win.x+11)*shell.pointer_scale,(win.y+11)*shell.pointer_scale)
     else:key('Alt_L','space')
     rec['menu_opened']=menu_open();rec['focus_with_menu']=focus()
     if target=='internal-computer':rec['menu_mnemonics']=shell.start_context.mnemonics;rec['menu_rows']=[None if row is None else {'label':row[0],'enabled':row[1] is not None,'command':row[1][-1] if row[1] else None} for row in shell.start_context.rows]
     if target=='gtk-notepad':
      menu=next(m for m in Gtk.Menu.get_for_attach_widget(win) if m.get_mapped());mw=menu.get_window();rec['menu_geometry']={'origin':list(mw.get_origin()[-2:]),'allocation':[menu.get_allocated_width(),menu.get_allocated_height()],'gdk_size':[mw.get_width(),mw.get_height()]}
      Gdk.pixbuf_get_from_window(mw,0,0,mw.get_width(),mw.get_height()).savev(str(a.output/(target+'-'+command+'-popup.png')),'png',[],[])
     capture(target+'-'+command+'-open');assert rec['menu_opened']
    if command=='mouse-menu':
     rec['selected_after_mouse']=shell.start_context.selected;capture(target+'-mouse-menu-result')
    elif command=='max-down-disabled':
     key('Down');selected=next(row for y,row in shell.start_context.entries() if y==shell.start_context.selected)
     rec['selected_label']=selected[0];rec['selected_enabled']=selected[1] is not None;capture(target+'-max-down-disabled-result')
    elif command in ('m','s'):
     key(command);rec['menu_after_command']=menu_open();rec['bounds_after_command']=bounds();key('Right');rec['bounds_after_right']=bounds();rec['operated_8']=rec['bounds_after_right'][0 if command=='m' else 2]==original[0 if command=='m' else 2]+8
     capture(target+'-'+command+'-result');key('Escape');rec['restored_after_escape']=bounds()==original
    elif command=='r' or command.startswith('max-'):
     key(command[-1]);rec['menu_after_command']=menu_open();rec['bounds_after']=bounds();rec['unchanged']=bounds()==original;rec['restored']=bounds()==base_original;capture(target+'-'+command+'-result')
    elif command=='x':
     key('x');rec['menu_after_command']=menu_open();rec['bounds_after']=bounds();rec['maximized']=bounds()[2]>original[2] and bounds()[3]>original[3];capture(target+'-x-result')
    else:
     key('c') if command=='c' else key('Alt_L','F4');rec['closed']=not alive();rec['menu_after_command']=menu_open();capture(target+'-'+command+'-result')
    rec['focus_after']=focus();results.append(rec)
    if alive():
     key('Escape');key('Alt_L','F4');settle()
     assert not alive(),'Cleanup physical Alt+F4 did not close target'
    shell.start_context=None;shell.area.queue_draw();settle()
  after=inventory(a.src);(a.output/'source-after.json').write_text(json.dumps(after,indent=2)+'\n')
  assert after==before,'Installed source changed during test'
  (a.output/'source.json').write_text(json.dumps(before,indent=2)+'\n')
  (a.output/'report.json').write_text(json.dumps({'results':results,'double_click_ms':Gtk.Settings.get_default().get_property('gtk-double-click-time'),'scope':'Owned Xvfb, physical XTest keys/clicks. Internal entry by desktop double click; GTK setup through ordinary launch_accessory then physical caption focus. No native/reference or actual guest acceptance.'},indent=2)+'\n')
  failures=[];checks=0
  for record in results:
   command=record['command']
   if command=='menu-alt-f4':continue  # Xvfb lacks the guest window-manager route.
   checks+=1
   if command in ('m','s'):passed=record['operated_8'] and record['restored_after_escape'] and not record['menu_after_command']
   elif command=='x':passed=record['maximized'] and not record['menu_after_command']
   elif command in ('c','plain-alt-f4'):passed=record['closed']
   elif command=='max-r':passed=record['restored'] and not record['menu_after_command']
   elif command=='max-down-disabled':passed=record['selected_label']=='Move' and record['selected_enabled'] is False
   elif command=='mouse-menu':passed=record['selected_after_mouse'] is None
   else:passed=record['unchanged']
   if not passed:failures.append({'target':record['target'],'command':command})
  (a.output/'validation.json').write_text(json.dumps({'checks':checks,'failed':failures,'excluded_controls':['menu-alt-f4: Xvfb/guest window-manager difference'],'source_unchanged':True},indent=2)+'\n')
  print(json.dumps({'checks':checks,'failed':failures}),flush=True)
  assert not failures,failures
 finally:x.XCloseDisplay(d);shell.destroy();settle()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--output',type=Path,required=True);p.add_argument('--size',default='800x600',choices=('800x600','1280x720'));p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
 assert a.output.resolve().is_relative_to(ROOT/'private')
 if a.child:child(a)
 else:a.output.mkdir(parents=True,exist_ok=False);run(__file__,sys.argv[1:],a.size)

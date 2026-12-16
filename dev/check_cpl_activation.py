#!/usr/bin/env python3
"""Owned-X11 accessory activation regression; no VM, services or user display."""
import argparse,ctypes as C,hashlib,json,os,select,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]

def child(a):
 sys.path[:0]=[str(ROOT/'dev')]
 from check_accessibility import owned_display_guard
 assert owned_display_guard(os.environ.get('DISPLAY'),a.display_pid)
 sys.path.insert(0,str(a.source_root.resolve()))
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from win95lx.shell.app import Shell,Gtk,Gdk
 from win95lx.shell import accessories
 from check_menu_seams import flush_draws
 source=Path(accessories.__file__).resolve();assert source.is_relative_to(a.source_root.resolve()),source
 files=('win95lx/shell/accessories.py','win95lx/apps/calculator.py','win95lx/apps/minesweeper.py','win95lx/shell/app.py','win95lx/shell/run_dialog.py','win95lx/shell/window_activation.py','win95lx/apps/property_sheet.py','win95lx/apps/network.py','win95lx/apps/keyboard.py')
 hashes={f:hashlib.sha256((a.source_root/f).read_bytes()).hexdigest()for f in files}
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6')
 x.XOpenDisplay.restype=C.c_void_p;x.XOpenDisplay.argtypes=[C.c_char_p];d=x.XOpenDisplay(os.environ['DISPLAY'].encode());assert d
 x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong];x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)];x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p]
 x.XDefaultRootWindow.argtypes=[C.c_void_p];x.XDefaultRootWindow.restype=C.c_ulong;x.XQueryTree.argtypes=[C.c_void_p,C.c_ulong,C.POINTER(C.c_ulong),C.POINTER(C.c_ulong),C.POINTER(C.POINTER(C.c_ulong)),C.POINTER(C.c_uint)];x.XFree.argtypes=[C.c_void_p]
 t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 def settle():x.XFlush(d);flush_draws(Gtk);time.sleep(.08);flush_draws(Gtk)
 def key(name,down=None):
  code=x.XKeysymToKeycode(d,Gdk.keyval_from_name(name));assert code
  for pressed in([True,False]if down is None else[down]):t.XTestFakeKeyEvent(d,code,pressed,0)
  settle()
 def focus_id():
  value=C.c_ulong();revert=C.c_int();x.XGetInputFocus(d,C.byref(value),C.byref(revert));return value.value
 def click(w,xx,yy):
  wx,wy=w.get_position();t.XTestFakeMotionEvent(d,-1,wx+xx,wy+yy,0);t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);settle();assert focus_id()==w.get_window().get_xid()
 def stack():
  root=C.c_ulong();parent=C.c_ulong();ptr=C.POINTER(C.c_ulong)();n=C.c_uint();assert x.XQueryTree(d,x.XDefaultRootWindow(d),C.byref(root),C.byref(parent),C.byref(ptr),C.byref(n));values=[ptr[i]for i in range(n.value)];x.XFree(ptr);return values
 def children(w):
  yield w
  if isinstance(w,Gtk.Container):
   for child in w.get_children():yield from children(child)
 def capture(name):Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),0,0,*map(int,a.size.split('x'))).savev(str(a.output/(name+'.png')),'png',[],[])
 checks=[];windows=[];shell=None
 try:
  with patch('pathlib.Path.home',return_value=Path(os.environ['HOME'])):
   shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();settle()
   shell.launch_accessory('network');network=shell.accessory_windows['network']
   shell.launch_accessory('keyboard');keyboard=shell.accessory_windows['keyboard'];windows=[network,keyboard]
   from win95lx.shell.window_activation import ensure_click_activation
   assert network.win95_activation_controller and keyboard.win95_activation_controller
   network.move(20,20);keyboard.move(350,100);settle()
   results=[]
   for name,w,other in [('network',network,keyboard),('keyboard',keyboard,network)]:
    for region,point in [('caption',(80,10)),('body',(15 if name=='network'else 300,60))]:
     other.get_window().raise_();x.XSetInputFocus(d,other.get_window().get_xid(),1,0);settle()
     before=focus_id();wx,wy=w.get_position();xx,yy=point;t.XTestFakeMotionEvent(d,-1,wx+xx,wy+yy,0);t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);settle()
     order=stack();wid=w.get_window().get_xid();oid=other.get_window().get_xid();results.append({'applet':name,'region':region,'before_focus':before,'after_focus':focus_id(),'expected_focus':wid,'focus_pass':focus_id()==wid,'front_pass':order.index(wid)>order.index(oid)})
     capture(name+'-'+region)
   assert ensure_click_activation(network)is network.win95_activation_controller
   network.get_window().raise_();x.XSetInputFocus(d,network.get_window().get_xid(),1,0);settle()
   rect=network.tab_rects[1]
   with patch.object(network,'action',wraps=network.action)as action:
    click(network,rect[0]+rect[2]//2,rect[1]+rect[3]//2);assert action.call_count==1,action.call_count
   modal=Gtk.Dialog(title='Owned modal focus probe',transient_for=network,modal=True);modal.set_default_size(160,80);modal.show_all();modal.move(600,400);modal.grab_add();modal.get_window().focus(Gdk.CURRENT_TIME);settle();mid=modal.get_window().get_xid()
   wx,wy=network.get_position();t.XTestFakeMotionEvent(d,-1,wx+80,wy+10,0);t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);settle();assert focus_id()==mid,('Modal focus stolen',focus_id(),mid);modal.grab_remove();modal.destroy();settle()
   (a.output/'additional-checks.json').write_text(json.dumps({'existing_controller_noop':True,'tab_action_exactly_once':True,'modal_parent_click_preserves_modal_focus':True},indent=2)+'\n')
   assert all(row['focus_pass']and row['front_pass']for row in results),results
   assert hashes=={f:hashlib.sha256((a.source_root/f).read_bytes()).hexdigest()for f in files}
   (a.output/'source-evidence.json').write_text(json.dumps({'source_root':str(a.source_root.resolve()),'source_sha256':hashes,'viewport':a.size,'input':'owned XTest MOUSE','failed':0},indent=2)+'\n')
   (a.output/'cpl-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2));return
 finally:
  for w in windows:w.destroy()
  if shell:shell.destroy()
  flush_draws(Gtk);x.XCloseDisplay(d)

def main():
 p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,default=ROOT/'src');p.add_argument('--output',type=Path,required=True);p.add_argument('--size',choices=('800x600','1280x720'),default='800x600');p.add_argument('--assets',type=Path,default=ROOT/'private/shell-assets');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
 if a.child:return child(a)
 if not a.output.resolve().is_relative_to((ROOT/'private').resolve()):p.error('Evidence must remain private')
 a.output.mkdir(parents=True,exist_ok=False)
 with tempfile.TemporaryDirectory(prefix='win95lx-accessory-')as temporary:
  read,write=os.pipe();server=subprocess.Popen([shutil.which('Xvfb')or'Xvfb','-displayfd',str(write),'-screen','0',a.size+'x24','-nolisten','tcp','-noreset'],pass_fds=(write,),stdout=subprocess.DEVNULL,stderr=subprocess.PIPE);os.close(write)
  try:
   if not select.select([read],[],[],10)[0]:raise RuntimeError('Owned Xvfb did not start')
   env=os.environ.copy();env.pop('WAYLAND_DISPLAY',None);env.update(DISPLAY=':'+os.read(read,32).decode().strip(),GDK_BACKEND='x11')
   for name in('HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME'):
    folder=Path(temporary)/name;folder.mkdir();env[name]=str(folder)
   subprocess.run([sys.executable,str(Path(__file__).resolve()),'--child','--display-pid',str(server.pid),'--source-root',str(a.source_root.resolve()),'--output',str(a.output.resolve()),'--size',a.size,'--assets',str(a.assets.resolve())],env=env,check=True,timeout=60)
  finally:os.close(read);server.terminate();server.wait(timeout=5)
if __name__=='__main__':main()

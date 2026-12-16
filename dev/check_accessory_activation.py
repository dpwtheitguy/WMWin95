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
 files=('win95lx/shell/accessories.py','win95lx/apps/calculator.py','win95lx/apps/minesweeper.py','win95lx/shell/app.py','win95lx/shell/run_dialog.py')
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
   calc=accessories.build('calc',shell);mine=accessories.build('winmine',shell);windows=[calc,mine]
   assert 'move'not in type(mine).__dict__,'Gameplay method must not shadow Gtk.Window.move'
   calc.show_all();mine.show_all();settle();calc.move(20,20);mine.move(350,20);settle()
   click(calc,80,10);key('4');assert calc.calculator.display.rstrip('.')=='4'
   click(mine,80,10);key('f');assert len(mine.field.flags)==1
   button=next(w for w in children(calc)if isinstance(w,Gtk.Button)and w.get_label()=='7');xx,yy=button.translate_coordinates(calc,0,0);alloc=button.get_allocation();click(calc,xx+alloc.width//2,yy+alloc.height//2);assert calc.calculator.display.rstrip('.')=='47';key('2');assert calc.calculator.display.rstrip('.')=='472'
   xx,yy=mine.board.translate_coordinates(mine,0,0);click(mine,xx+12,yy+42);key('Right');key('f');assert len(mine.field.flags)==2;assert calc.calculator.display.rstrip('.')=='472'
   checks.append('Physical caption/body clicks transfer actual X11 focus; Calculator body/key actions and Mines flags execute once')
   if a.require_start_shortcut:
    for kind,w in(('calc',calc),('winmine',mine)):
     x.XSetInputFocus(d,w.get_window().get_xid(),1,0);settle();before=calc.calculator.display if kind=='calc'else(mine.field.state,len(mine.field.revealed),len(mine.field.flags))
     key('Control_L',True);key('Escape');key('Control_L',False);assert shell.state.start_open
     sid=shell.get_window().get_xid();assert focus_id()in(sid,shell.area.get_window().get_xid()),(focus_id(),sid,shell.area.get_window().get_xid())
     assert all(stack().index(app.get_window().get_xid())>stack().index(sid)for app in windows),'Start raised desktop over accessories'
     capture(kind+'-start')
     key('r');assert shell.state.dialog=='run'
     assert all(stack().index(app.get_window().get_xid())>stack().index(sid)for app in windows),'Run raised desktop over accessories'
     capture(kind+'-run');key('Escape');assert shell.state.dialog is None
     assert all(stack().index(app.get_window().get_xid())>stack().index(sid)for app in windows),'Run cancel left accessories behind desktop'
     after=calc.calculator.display if kind=='calc'else(mine.field.state,len(mine.field.revealed),len(mine.field.flags));assert before==after
     checks.append(kind+' focused CtrlEsc opens Start; physical r opens Run; Escape preserves app state')
   calc.present();mine.present();calc.move(20,20);mine.move(120,100);settle();mine.get_window().raise_();x.XSetInputFocus(d,mine.get_window().get_xid(),1,0);settle();before_stack=stack();cid=calc.get_window().get_xid();mid=mine.get_window().get_xid();assert before_stack.index(cid)<before_stack.index(mid);capture('overlap-before')
   click(calc,80,10);after_stack=stack();assert after_stack.index(cid)>after_stack.index(mid);capture('overlap-after');assert calc.calculator.display.rstrip('.')=='472'
   checks.append('Known back Calculator visible caption click raises it over Mines and transfers X11 input focus without altering entry')
   assert hashes=={f:hashlib.sha256((a.source_root/f).read_bytes()).hexdigest()for f in files}
   report={'failed':0,'checks':checks,'viewport':a.size,'input_mode':'XTEST','gdk_backend':'x11','source_mode':'pinned package; actual loaded module paths asserted','source_root':str(a.source_root.resolve()),'loaded_sources':{name:str(Path(sys.modules[name].__file__).resolve())for name in('win95lx.shell.accessories','win95lx.apps.calculator','win95lx.apps.minesweeper','win95lx.shell.app')},'source_sha256':hashes,'harness_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'actual_x11_focus_readback':True,'start_shortcut_acceptance':'requested; must pass explicit assertions'if a.require_start_shortcut else'not accepted; opt-in required gate omitted from passing count','known_overlap_stack_order':{'before':before_stack,'after':after_stack},'scope':'Normal accessory focus/work area only; Gtk menu grabs, modal children, keyboard Move and maximized taskbar overlap remain separate gates'}
   (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
 finally:
  for w in windows:w.destroy()
  if shell:shell.destroy()
  flush_draws(Gtk);x.XCloseDisplay(d)

def main():
 p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,default=ROOT/'src');p.add_argument('--output',type=Path,required=True);p.add_argument('--size',choices=('800x600','1280x720'),default='800x600');p.add_argument('--assets',type=Path,default=ROOT/'private/shell-assets');p.add_argument('--require-start-shortcut',action='store_true',help='Require known-unaccepted CtrlEsc/Start/Run foreground gate');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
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
   subprocess.run([sys.executable,str(Path(__file__).resolve()),'--child','--display-pid',str(server.pid),'--source-root',str(a.source_root.resolve()),'--output',str(a.output.resolve()),'--size',a.size,'--assets',str(a.assets.resolve()),*(['--require-start-shortcut']if a.require_start_shortcut else[])],env=env,check=True,timeout=60)
  finally:os.close(read);server.terminate();server.wait(timeout=5)
if __name__=='__main__':main()

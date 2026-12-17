#!/usr/bin/env python3
"""Owned-X11 Start cancellation, focus and native inactive-caption regression."""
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
 files=('win95lx/shell/accessories.py','win95lx/apps/calculator.py','win95lx/apps/minesweeper.py','win95lx/shell/app.py','win95lx/shell/run_dialog.py','win95lx/shell/window_activation.py','win95lx/apps/property_sheet.py','win95lx/apps/network.py','win95lx/apps/keyboard.py','win95lx/shell/taskbar_layer.py')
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
   shell.launch_accessory('calc');calc=shell.accessory_windows['calc'];windows=[calc];calc.move(100,80);settle()
   from dataclasses import replace
   shell.taskbar_preferences=replace(shell.taskbar_preferences,always_on_top=not a.not_top,auto_hide=a.autohide);shell.taskbar_layer.sync();settle()
   cid=calc.get_window().get_xid();sid=shell.get_window().get_xid();layer=shell.taskbar_layer;checks=[]
   def pointer(px,py,button=1):
    t.XTestFakeMotionEvent(d,-1,px,py,0);t.XTestFakeButtonEvent(d,button,1,0);t.XTestFakeButtonEvent(d,button,0,0);settle()
   def prepare():
    calc.get_window().raise_();x.XSetInputFocus(d,cid,1,0);settle()
   def order_ok():return stack().index(cid)>stack().index(sid)
   prepare();t.XTestFakeMotionEvent(d,-1,20,shell.height-1,0);settle();time.sleep(.25);settle();pointer(20,shell.height-14);assert shell.state.start_open
   key('Escape');settle();fid=focus_id();key('7');settle()
   passed=fid==layer.get_window().get_xid() and calc.calculator.display.rstrip('.')=='0'and order_ok()
   checks.append({'scenario':'Start Escape retains taskbar keyboard focus,no Calculator key,desktop stays below','pass':passed,'focus':fid,'expected_focus':layer.get_window().get_xid(),'calculator':calc.calculator.display})
   capture('start-escape-key7')
   if a.expect_baseline_failure:
    assert not passed,'Baseline unexpectedly passed'
   else:
    assert passed,checks
    sys.path.insert(0,str(ROOT/'tools'))
    from pixels import read
    actual=read(a.output/'start-escape-key7.png');wx,wy=calc.get_position();comparisons=[]
    for profile,path,origin in (
        ('classic','private/start-run-ownership-20261216/classic-ownership/direct-start-escape.png',(66,66)),
        ('ie4','private/start-run-ownership-20261216/ie4-ownership/direct-start-escape.png',(44,44)),
        ('plus95','private/calculator-inactive-plus-20261216/plus-ownership/direct-start-escape.png',(110,110))):
     reference=read(ROOT/path);rx,ry=origin
     different=sum(actual[2][(wy+yy)*actual[0]+wx+xx][:3]!=reference[2][(ry+yy)*reference[0]+rx+xx][:3]for yy in range(272)for xx in range(276))
     comparisons.append({'profile':profile,'reference':path,'origin':origin,'size':[276,272],'differing_pixels':different})
    (a.output/'inactive-calculator-comparisons.json').write_text(json.dumps(comparisons,indent=2)+'\n')
    assert all(item['differing_pixels']==0 for item in comparisons),comparisons
    for shortcut in ('ctrl-escape','super'):
     if shortcut=='ctrl-escape':key('Control_L',True);key('Escape');key('Control_L',False)
     else:key('Super_L')
     assert shell.state.start_open,('Retained taskbar shortcut did not reopen',shortcut)
     key('Escape');assert focus_id()==layer.get_window().get_xid()
    checks.append({'scenario':'Retained focus CtrlEsc and Super reopen Start; repeated Escape retains layer','pass':True})
    # Context Escape restores the actual prior app; a real outside click wins.
    prepare();pointer(shell.width-140,shell.height-14,3);assert shell.start_context is not None
    key('Escape');assert focus_id()==cid,('Context did not restore Calculator',focus_id(),cid)
    prepare();t.XTestFakeMotionEvent(d,-1,20,shell.height-1,0);settle();time.sleep(.25);settle();pointer(20,shell.height-14);assert shell.state.start_open
    pointer(180,90);assert focus_id()==cid and not shell.state.start_open
    key('8');assert calc.calculator.display.rstrip('.')=='8'
    checks.append({'scenario':'Context Escape returns Calculator; outside caption click wins; key8 reaches Calculator','pass':True})
    # Distinct system roles detect accidental ButtonFace/TitleText aliasing.
    from win95lx.control_panel.theme_appearance import appearance
    original_colors=dict(appearance.values['colors'])
    try:
     appearance.update('colors',dict(original_colors,InactiveTitleText=[17,34,51],TitleText=[77,88,99],ButtonFace=[95,97,99]))
     prepare();pointer(20,shell.height-14);key('Escape');settle();capture('distinct-inactive-role')
     distinct=read(a.output/'distinct-inactive-role.png');wx,wy=calc.get_position()
     count=sum(distinct[2][(wy+yy)*distinct[0]+wx+xx][:3]==(17,34,51)for yy in range(7,16)for xx in range(24,80))
     assert count==212,('InactiveTitleText role lost',count)
     checks.append({'scenario':'Distinct InactiveTitleText role colors all212 native title glyph pixels','pass':True})
    finally:appearance.update('colors',original_colors)

   idle_before=layer.stacking.restack_count;time.sleep(.25);settle();idle_after=layer.stacking.restack_count;assert idle_before==idle_after,('Idle restack storm',idle_before,idle_after)
   assert hashes=={f:hashlib.sha256((a.source_root/f).read_bytes()).hexdigest()for f in files}
   report={'source_sha256':hashes,'idle_restack_delta':idle_after-idle_before,'checks':checks,'viewport':a.size,'source_root':str(a.source_root.resolve()),'taskbar_layer_sha256':hashlib.sha256((a.source_root/'win95lx/shell/taskbar_layer.py').read_bytes()).hexdigest(),'actual_x11_focus':True,'settings':{'always_on_top':not a.not_top,'auto_hide':a.autohide},'input':'owned XTest MOUSE'}
   (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));return
 finally:
  for w in windows:w.destroy()
  if shell:shell.destroy()
  flush_draws(Gtk);x.XCloseDisplay(d)

def main():
 p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,default=ROOT/'src');p.add_argument('--output',type=Path,required=True);p.add_argument('--size',choices=('800x600','1280x720'),default='800x600');p.add_argument('--assets',type=Path,default=ROOT/'private/shell-assets');p.add_argument('--not-top',action='store_true');p.add_argument('--autohide',action='store_true');p.add_argument('--expect-baseline-failure',action='store_true');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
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
   subprocess.run([sys.executable,str(Path(__file__).resolve()),'--child','--display-pid',str(server.pid),'--source-root',str(a.source_root.resolve()),'--output',str(a.output.resolve()),'--size',a.size,'--assets',str(a.assets.resolve()),*(['--expect-baseline-failure']if a.expect_baseline_failure else[]),*(['--not-top']if a.not_top else[]),*(['--autohide']if a.autohide else[])],env=env,check=True,timeout=60)
  finally:os.close(read);server.terminate();server.wait(timeout=5)
if __name__=='__main__':main()

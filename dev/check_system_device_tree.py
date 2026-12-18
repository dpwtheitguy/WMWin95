"""Test Device Manager category input and read-only sysfs on an owned X server."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1];HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--reference-only',action='store_true');p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if not a.child:
 a.output.mkdir(exist_ok=False);run(__file__,sys.argv[1:],a.size,timeout=45);raise SystemExit
assert owns_display(os.environ['DISPLAY'],a.display_pid)
sys.path.insert(0,str(a.src.resolve()))
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps import system
from win95lx.control_panel import system_info
from candidate_scope import inventory
before=inventory(a.src)
assert all(Path(m.__file__).resolve().is_relative_to(a.src.resolve())for m in (system,system_info))
shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);
shell.show_all();shell.resize(*map(int,a.size.split('x')))
x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');v=C.c_void_p;u=C.c_ulong;i=C.c_int
def f(lib,name,result,*args):
 fn=getattr(lib,name);fn.argtypes=args;fn.restype=result;return fn
d=f(x,'XOpenDisplay',v,C.c_char_p)(None);assert d
sync=f(x,'XSync',i,v,i);motion=f(t,'XTestFakeMotionEvent',i,v,i,i,i,u);button=f(t,'XTestFakeButtonEvent',i,v,C.c_uint,i,u)
getkey=f(x,'XKeysymToKeycode',C.c_uint,v,u);fakekey=f(t,'XTestFakeKeyEvent',i,v,C.c_uint,i,u)
def wait(dt=.09):
 sync(d,0);deadline=time.monotonic()+dt
 while time.monotonic()<deadline:
  while Gtk.events_pending():Gtk.main_iteration_do(False)
  time.sleep(.002)
def at(px,py,dt=.09):motion(d,-1,int(px),int(py),0);wait(dt)
def hit(b=1):
 button(d,b,1,0);button(d,b,0,0);wait(.13)
def key(name,dt=.11):
 n=getkey(d,Gdk.keyval_from_name(name));assert n;fakekey(d,n,1,0);fakekey(d,n,0,0);wait(dt)
from system_device_fixture import native_inventory
from win95lx.control_panel.system_info import Device
window=system.SystemWindow(shell);window.show_all()
proof={'source':str(a.src.resolve()),'modules':{k:before[k] for k in ('win95lx/apps/system.py','win95lx/control_panel/system_info.py')},'size':a.size,'states':{}}
def active():
 selected=window.rows()[window.selection]
 return [selected[0],selected[1].path if selected[1]else None]
def record(name):
 wait(.11)
 w=window.get_window();assert w.get_width()==410 and w.get_height()==448
 x0,y0=window.get_position()
 path=a.output/(name+'.png')
 Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x0,y0,410,448).savev(str(path),'png',[],[])
 state=dict(selected=active(),index=window.selection,rows=len(window.rows()),scroll=window.scroll,expanded=sorted(window.expanded),focus=window.focus_action,hash=hashlib.sha256(path.read_bytes()).hexdigest())
 proof['states'][name]=state
 print(name,state['rows'],state['index'],state['scroll'],state['focus'],flush=True)
 (a.output/'events.json').write_text(json.dumps(proof,indent=2)+'\n')
def click(x,y):
 x0,y0=window.get_position();at(x0+x,y0+y,.04);hit()
def inject(devices):
 window.load_devices(devices)
 window.focus_action=('device-tree',)
 window.area.queue_draw();wait()
def draw_native():
 fixture=native_inventory()
 # The native opening frame has focus on SysTabControl, not the tree.
 assert window.focus_action==('tab',1)
 window.load_devices(fixture);window.area.queue_draw();record('systop');assert len(window.rows())==21
 window.expanded.update(d.category for d in fixture)
 assert len(window.rows())==31
 for name,scroll in (('sysall',0),('sysmiddle',7),('sysend',15)):
  window.scroll=scroll;window.area.queue_draw();record(name)
from gi.repository import GLib
from unittest.mock import patch
def modal(trigger,expected,name):
 seen=[]
 def complete():
  dialogs=[w for w in Gtk.Window.list_toplevels()if isinstance(w,Gtk.Dialog)and w.get_mapped()]
  if dialogs:
   win=dialogs[0]
   seen.append(win.get_title())
   frame=win.get_window()
   Gdk.pixbuf_get_from_window(frame,0,0,frame.get_width(),frame.get_height()).savev(str(a.output/(name+'.png')),'png',[],[])
   code=getkey(d,Gdk.keyval_from_name('Return'));fakekey(d,code,1,0);fakekey(d,code,0,0);sync(d,0)
  return False
 with patch('win95lx.sound.notify'):
  GLib.timeout_add(260,complete)
  trigger();wait(.34)
 assert seen==[expected],seen
 assert not any(isinstance(w,Gtk.Dialog)and w.get_mapped()for w in Gtk.Window.list_toplevels())
 proof[name]=seen[0]
def holdkey(name,down):
 n=getkey(d,Gdk.keyval_from_name(name));assert n;fakekey(d,n,down,0);wait(.02)
def queued_alt(letter):
 mod=getkey(d,Gdk.keyval_from_name('Alt_L'));keycode=getkey(d,Gdk.keyval_from_name(letter));assert mod and keycode
 for code,state in ((mod,1),(keycode,1),(keycode,0),(mod,0)):
  fakekey(d,code,state,0)
 wait(.14)
def double(x,y):
 x0,y0=window.get_position();at(x0+x,y0+y,.07)
 for _ in range(2):
  button(d,1,1,0);button(d,1,0,0);wait(.06)
 wait(.09)
def drag(x,y,x2,y2):
 x0,y0=window.get_position();at(x0+x,y0+y,.04)
 button(d,1,1,0);wait(.08)
 at(x0+x2,y0+y2,.08);button(d,1,0,0);wait(.1)
def shortcuts():
 # Queue the next shortcut before the new page or selection has painted.
 def batch(*chords):
  for chord in chords:
   for name in chord:fakekey(d,getkey(d,Gdk.keyval_from_name(name)),1,0)
   for name in reversed(chord):fakekey(d,getkey(d,Gdk.keyval_from_name(name)),0,0)
  wait(.15)
 key('Tab');assert window.focus_action==('group',False)
 key('Tab');assert window.focus_action==('device-tree',)
 key('Down');assert window.selection==1
 queued_alt('t');assert window.focus_action==('group',False) and window.selection==0
 queued_alt('c');assert window.focus_action==('group',True) and window.by_connection
 assert 'flat list' in window.area.get_accessible().get_description()
 batch(('Control_L','Tab'),('Alt_L','t'))
 assert window.tab==2 and window.focus_action is None and window.by_connection
 batch(('Control_L','Shift_L','Tab'),('Alt_L','c'))
 assert window.tab==1 and window.focus_action==('group',True) and window.by_connection
 click(74,73);assert window.focus_action==('group',False) and not window.by_connection
 key('Tab');assert window.focus_action==('device-tree',) and 'r' not in window.command_mnemonics
 with patch.object(window,'message') as message:
  batch(('Down',),('Right',),('Right',),('Alt_L','r'))
  assert message.call_count==1 and '/fixture/0/0' in message.call_args.args[1]
  assert window.focus_action==('properties',)
  batch(('Shift_L','Tab'));assert window.focus_action==('device-tree',)
  batch(('Home',),('Alt_L','r'))
  assert window.selection==0 and window.focus_action==('device-tree',) and message.call_count==1
 proof['device_mnemonics']=True
def live():
 assert real and all(Path(d.path).is_relative_to('/sys')for d in real)
 inject(real);record('real-start')
 key('Down');category=active()[0];key('KP_Subtract');assert category not in window.expanded
 key('Right');assert category in window.expanded and active()[0]==category
 key('Right');entry=active();assert entry[1] and Path(entry[1]).exists();record('real-device')
 modal(lambda:key('Return'),'Device Properties','real-properties')
 assert active()==entry and window.get_mapped()
 with patch.object(system,'inventory',wraps=system.inventory)as refresh:
  queued_alt('f');assert refresh.call_count==1 and active()==entry and window.focus_action==('refresh',)
  record('alt-f-refreshed')
  modal(lambda:queued_alt('r'),'Device Properties','alt-r-properties')
  assert active()==entry and window.focus_action==('properties',)
  queued_alt('e');queued_alt('n');assert refresh.call_count==1 and active()==entry
  click(151,375);assert refresh.call_count==2 and active()==entry;record('real-refreshed')
  proof['queued_alt_f_calls']=1
 key('Tab');assert window.focus_action==('ok',)
 key('Tab');assert window.focus_action==('cancel',)
 key('Tab');assert window.focus_action==('tab',1)
 key('Tab');assert window.focus_action==('group',False);record('type-focus')
 key('Right');assert window.by_connection and window.focus_action==('group',True)
 assert len(window.rows())==len(real)+1
 key('Left');assert not window.by_connection
 key('Tab');assert window.focus_action==('device-tree',)
 key('Down');key('KP_Subtract');key('Right');key('Right');entry=active()
 assert entry[1];key('Tab');assert window.focus_action==('properties',)
 modal(lambda:key('Return'),'Device Properties','real-properties-by-button')
 assert active()==entry
 key('Tab');assert window.focus_action==('refresh',)
 with patch.object(system,'inventory',side_effect=OSError('The device inventory could not be read.')):
  modal(lambda:key('Return'),'System Properties','refresh-error')
 assert active()==entry
 key('Return');assert active()==entry and window.get_mapped();record('real-recovery')
def interactions():
 inject(native_inventory())
 drag(38,116,260,130);assert 'CDROM' not in window.expanded and window.focus_action==('device-tree',)
 click(38,116);assert 'CDROM' in window.expanded and window.selection==0
 click(101,132);assert active()[1]=='/fixture/0/0';record('leaf-selected')
 click(38,116);assert active()==['CDROM',None] and 'CDROM' not in window.expanded;record('parent-after-collapse')
 key('KP_Add');assert 'CDROM'in window.expanded
 key('Right');assert active()[1]=='/fixture/0/0'
 key('Left');assert active()==['CDROM',None] and 'CDROM'in window.expanded
 key('Left');assert 'CDROM'not in window.expanded
 key('Left');assert window.selection==0
 key('Right');assert active()==['CDROM',None]
 key('Right');assert 'CDROM'in window.expanded and active()==['CDROM',None]
 key('KP_Subtract');assert 'CDROM'not in window.expanded
 double(82,116);assert 'CDROM'in window.expanded
 modal(lambda:double(119,132),'Device Properties','double-properties')
 assert active()[1]=='/fixture/0/0'
 key('Left');key('KP_Subtract');assert 'CDROM'not in window.expanded
 holdkey('Shift_L',1);key('equal');holdkey('Shift_L',0);assert 'CDROM'in window.expanded
 key('minus');assert 'CDROM'not in window.expanded
 key('End');assert window.scroll==len(window.rows())-16
 key('Page_Up');assert window.selection==4
 key('Home');assert window.scroll==window.selection==0
 key('Page_Down');assert window.selection==16 and window.scroll==1
 key('Home');record('scroll-reset')
 inject([Device('No. '+str(i),'System devices','/fixture/scroll/'+str(i))for i in range(60)])
 bar=window.device_bar()
 drag(370,92+bar.thumb_top(0)+5,370,380);assert window.scroll==bar.maximum;record('thumb-end')
 drag(370,92+bar.thumb_top(window.scroll)+5,370,76);assert window.scroll==0
 x0,y0=window.get_position();at(x0+165,y0+150);hit(5);assert window.scroll==3
 hit(4);assert window.scroll==0
 key('End');assert window.selection==61 and window.scroll==46
 with patch.object(system,'inventory',return_value=(Device('Replacement','System devices','/fixture/alt'),)):
  click(155,373)
 assert active()==['System devices',None] and not window.scroll;record('removed-device')
 with patch.object(system,'inventory',return_value=()):
  click(155,373)
 assert active()==['Computer',None] and len(window.rows())==1;record('empty')
 click(104,41);key('Down');key('Right');key('Left');key('End')
 assert active()==['Computer',None]
 inject([Device('Node '+str(i),'Category %02d'%i,'/fixture/cat/'+str(i))for i in range(35)])
 click(370,347);assert window.scroll==1
 x0,y0=window.get_position();at(x0+166,y0+135);hit(5);assert window.scroll==4
 click(38,116);assert 'Category 04' in window.expanded and window.scroll==4;record('scroll-expand')
 click(38,116);assert window.scroll==4
 click(152,375);assert window.devices==real
 key('Escape');assert not window.get_mapped()
try:
 wait(.18);window.get_window().focus(Gdk.CURRENT_TIME);wait(.12);click(105,37)
 assert window.tab==1
 real=window.devices;proof['real_devices']=len(real)
 draw_native()
 if not a.reference_only:shortcuts();live();interactions()
 assert before==inventory(a.src)
 from pixels import read
 reference_config=json.loads((ROOT/'config/system-device-tree-reference.json').read_text())
 comparisons=[]
 for name,case in reference_config['entries'].items():
  path=ROOT/case['source'];assert hashlib.sha256(path.read_bytes()).hexdigest()==case['sha256']
  rw,rh,ref=read(path);aw,ah,actual=read(a.output/(case['state']+'.png'));rx,ry,cw,ch=case['tree_rect'];ax,ay=28,90
  assert rx+cw<=rw and ry+ch<=rh and ax+cw<=aw and ay+ch<=ah
  mismatches=sum(ref[(ry+y)*rw+rx+xx]!=actual[(ay+y)*aw+ax+xx]for y in range(ch)for xx in range(cw))
  comparisons.append({'reference':name,'pixels':cw*ch,'differences':mismatches,'scope':'synthetic native-label full tree, not whole sheet or actual Linux names'})
  assert mismatches==0,comparisons[-1]
 proof['native_tree_comparisons']=comparisons
 proof['passed']=True
 (a.output/'events.json').write_text(json.dumps(proof,indent=2)+'\n')
finally:
 window.destroy();shell.destroy();wait(.05)

"""Drive all four Regional numeric lists through real XTest input on an owned display."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--origin',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if not a.child:
 a.output.mkdir(exist_ok=False);run(__file__,sys.argv[1:],a.size,timeout=120);raise SystemExit
assert owns_display(os.environ['DISPLAY'],a.display_pid)
sys.path.insert(0,str(a.src.resolve()))
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps import regional
from win95lx.shell import text_entry
from candidate_scope import inventory
before=inventory(a.src)
assert all(Path(m.__file__).resolve().is_relative_to(a.src.resolve())for m in (regional,text_entry))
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
def chord(value):
 buttons=[{'Ctrl':'Control_L','Shift':'Shift_L'}.get(k,k)for k in value.split('+')]
 for k in buttons:fakekey(d,getkey(d,Gdk.keyval_from_name(k)),1,0)
 for k in reversed(buttons):fakekey(d,getkey(d,Gdk.keyval_from_name(k)),0,0)
 wait(.08)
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
from gi.repository import GLib
from win95lx.control_panel.regional_preferences import config_path,current
cfg=config_path();assert not cfg.exists() and 'win95lx-owned-x11-' in str(cfg)
proof={'source':str(a.src.resolve()),'modules':{k:before[k]for k in ['win95lx/apps/regional.py','win95lx/shell/text_entry.py']},'size':a.size,'checks':[],'frames':[]}
def checkpoint(msg):
 proof['checks'].append(msg);print(msg,flush=True);(a.output/'report.json').write_text(json.dumps(proof,indent=2)+'\n')
def open_sheet():
 global window
 window=regional.RegionalWindow(shell);window.show_all();wait(.11);window.get_window().focus(Gdk.CURRENT_TIME);wait()
 assert window.tab==0 and window.get_mapped()
def click(x,y):
 x0,y0=window.get_position();at(x0+x,y0+y,.03);hit()
def tab(index):
 click((52,121,185,226,268)[index],38);assert window.tab==index
def field(name):
 x,y,w,h=dict(regional.FIELDS[window.tab])[name];click(x+12,y+8)
 assert window.focus_action==('field',name) and window.editing_key==name
 return window.entry
def capture(tag):
 x0,y0=window.get_position()
 path=a.output/(tag+'.png')
 Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x0,y0,404,448).savev(str(path),'png',[],[])
 proof['frames'].append(dict(tag=tag,hash=hashlib.sha256(path.read_bytes()).hexdigest(),page=window.tab,field=window.editing_key,selection=window.entry.selection,caret=window.entry.cursor,text=window.entry.text))
def burst(*chords):
 for values in chords:
  seq=[{'Ctrl':'Control_L','Shift':'Shift_L','Alt':'Alt_L'}.get(b,b)for b in values.split('+')]
  for k in seq:fakekey(d,getkey(d,Gdk.keyval_from_name(k)),1,0)
  for k in reversed(seq):fakekey(d,getkey(d,Gdk.keyval_from_name(k)),0,0)
 wait(.19)
def cancel():
 key('Escape');assert not window.get_mapped()
clip=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
def paste(value):
 clip.set_text(value,-1);wait(.035);chord('Ctrl+v')
def capture_state(folder,n,name):
 wait(.07)
 k='s%02d'%n
 tag=folder+'-'+k
 capture(tag)
 pop=window.numeric_popup
 frame=proof['frames'][-1];frame.update(name=name,value=getattr(window.controller.pending,name),focus=window.focus_action,caption=window.caption_active,open=bool(pop),window=window.get_position()[:])
 if pop:
  px,py=pop.get_position();w,h=pop.get_size();wx,wy=window.get_position()
  frame['popup']=[px-wx,py-wy,w,h];frame['choice']=pop.value
  Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),px,py,w,h).savev(str(a.output/(tag+'-popup.png')),'png',[],[])
  assert pop.has_grab() and (w,h)==(120,132)
 else:assert Gtk.grab_get_current() is None
 assert not window.editing_key or n==0
 initial=2 if name.endswith('digits') else 3
 step=(n-1)%10+1 if n else 0
 assert frame['value']==(initial,initial,initial,initial+1,7,7,9,9,0,0,4)[step]
 assert bool(pop)==(step in (1,5,6,9)) and window.caption_active
 if n:assert window.focus_action==('field',name)
 print(folder,n,name,frame['value'],frame['open'],frame['focus'],frame['caption'],flush=True)
 (a.output/'report.json').write_text(json.dumps(proof,indent=2)+'\n')
def exercise(folder,page,n,name):
 x,y,w,h=dict(regional.FIELDS[page])[name]
 click(x+30,y+10);capture_state(folder,n+1,name)
 assert window.numeric_popup
 for i,event in enumerate(('Escape','Down','7','F4','End','Escape','Home','F4'),2):
  key(event);capture_state(folder,n+i,name)
  assert window.get_mapped()
 assert window.numeric_popup
 px,py=window.numeric_popup.get_position();at(px+23,py+59,.07);hit()
 capture_state(folder,n+10,name)
 assert not window.numeric_popup and getattr(window.controller.pending,name)==4
def native():
 for folder,page,prefix in [('number',1,''),('currency',2,'currency_')]:
  open_sheet()
  if a.origin is not None:
   window.move(a.origin,a.origin);wait(.16);assert tuple(window.get_position())==(a.origin,a.origin)
  tab(page)
  capture_state(folder,0,prefix+'digits')
  exercise(folder,page,0,prefix+'digits')
  exercise(folder,page,10,prefix+'group_size')
  cancel();assert not cfg.exists()
  checkpoint(folder+' native flow and cancel')
def dropdown(name):
 x,y,w,h=dict(regional.FIELDS[window.tab])[name]
 click(x+w-8,y+10)
 assert window.focus_action==('field',name) and not window.editing_key
 assert window.numeric_popup and window.numeric_popup.has_grab()
def inputs():
 for page,prefix in [(1,''),(2,'currency_')]:
  open_sheet();tab(page)
  for kind in ('digits','group_size'):
   name=prefix+kind
   dropdown(name);key('Escape')
   original=getattr(window.controller.pending,name)
   paste('7');burst('BackSpace','Delete','z','Ctrl+x')
   assert getattr(window.controller.pending,name)==original and not window.editing_key
   for digit in range(10):
    key(str(digit),.03)
    assert getattr(window.controller.pending,name)==digit and not window.editing_key
   burst('Alt+Down');assert window.numeric_popup
   burst('Home','Down','Return')
   assert not window.numeric_popup and getattr(window.controller.pending,name)==1 and window.get_mapped()
   key('F4');key('Tab');assert not window.numeric_popup and window.focus_action!=('field',name)
   chord('Shift+Tab');assert window.focus_action==('field',name) and not window.editing_key
   key('F4');px,py=window.numeric_popup.get_position()
   at(px+34,py+6+8*13,.04);hit()
   assert not window.numeric_popup and getattr(window.controller.pending,name)==8
   assert Gtk.grab_get_current() is None
  cancel();assert not cfg.exists()
 checkpoint('Four arrows, all 40 digit choices, ignored text mutations, F4, Alt+Down, Tab and reverse, row 8, Enter, Cancel')
 open_sheet();tab(1);key('Tab');assert window.focus_action==('field','digits') and not window.editing_key
 dropdown('digits');click(185,136)
 assert Gtk.grab_get_current() is None and not window.numeric_popup and window.editing_key=='decimal'
 key('Delete');assert not window.entry.text
 modal(lambda:click(183,164),'Regional Settings Properties','invalid-before-combo')
 assert window.editing_key=='decimal' and window.focus_action==('field','decimal') and not window.numeric_popup
 paste('.');assert window.entry.text=='.'
 dropdown('digits');shell.get_window().focus(Gdk.CURRENT_TIME);wait(.18)
 assert not window.caption_active and not window.numeric_popup and Gtk.grab_get_current() is None
 window.get_window().focus(Gdk.CURRENT_TIME);wait(.15)
 assert window.caption_active
 dropdown('digits');popup=window.numeric_popup;window.destroy();wait()
 assert not window.numeric_popup and not popup.get_mapped() and Gtk.grab_get_current() is None
 assert not cfg.exists()
 checkpoint('Outside click delivered, invalid preceding edit kept, owner destruction released popup')
def effects():
 open_sheet()
 chosen={'digits':0,'group_size':4,'currency_digits':1,'currency_group_size':2}
 for page,prefix in [(1,''),(2,'currency_')]:
  tab(page)
  for kind in ('digits','group_size'):
   name=prefix+kind
   dropdown(name);px,py=window.numeric_popup.get_position()
   at(px+32,py+6+13*chosen[name],.04);hit()
   assert not window.numeric_popup and getattr(window.controller.pending,name)==chosen[name]
  capture('preview-'+str(page))
 assert current().number(123456789)=='1,2345,6789' and current().currency_digits==2
 prior=cfg.read_bytes()
 def effect(p):
  assert p.number(123456789)=='1,2345,6789' and p.number(123456789,True)=='$1,23,45,67,89.0'
 effect(window.controller.pending)
 with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Simulated save error')):
  modal(lambda:burst('Alt+a'),'Regional Settings Properties','save-failure')
 assert cfg.read_bytes()==prior and window.controller.applied.digits==0 and window.controller.applied.currency_digits==2 and window.get_mapped()
 effect(window.controller.pending)
 click(346,424);assert window.get_mapped()
 effect(current());effect(window.controller.applied);saved=cfg.read_bytes();payload=json.loads(saved)
 assert all(type(payload[k]) is int and payload[k]==v for k,v in chosen.items())
 tab(1);dropdown('digits');burst('End','Escape')
 assert window.controller.pending.digits==9
 click(271,425);assert not window.get_mapped() and cfg.read_bytes()==saved
 open_sheet();effect(window.controller.pending);tab(2)
 dropdown('currency_group_size');burst('Home','Return');click(187,425)
 assert not window.get_mapped() and current().number(123456789,True)=='$123456789.0'
 open_sheet();assert window.controller.applied.currency_group_size==0
 assert window.controller.applied.number(123456789)=='1,2345,6789'
 cancel()
 checkpoint('Both live formatters, failed Apply and retry, integer JSON, Cancel after Apply, OK and reopen, grouping off')
try:
 wait(.21);native()
 inputs();effects()
 assert before==inventory(a.src)
 proof['passed']=True;checkpoint('PASS')
finally:
 shell.destroy();wait(.04)

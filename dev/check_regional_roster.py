"""Exercise Regional page transitions and failure recovery through real XTest input on an owned display."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument("--origin",type=int,default=0);p.add_argument("--all",action="store_true");p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if not a.child:
 a.output.mkdir(exist_ok=False);run(__file__,sys.argv[1:],a.size,timeout=165);raise SystemExit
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
from win95lx.control_panel.preferences import save_preferences
cfg=config_path();assert not cfg.exists() and 'win95lx-owned-x11-' in str(cfg)
proof={'source':str(a.src.resolve()),'modules':{k:before[k]for k in ['win95lx/apps/regional.py','win95lx/control_panel/regional_preferences.py']},'size':a.size,'checks':[],'frames':[]}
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
from dataclasses import asdict
from datetime import datetime
from win95lx.control_panel import regional_preferences as model
assert Path(model.__file__).resolve().is_relative_to(a.src.resolve())
proof['matrix']=[]
def reset():
 save_preferences(model.RegionalPreferences(),cfg)
 assert current()==model.RegionalPreferences()
from win95lx.control_panel import regional_locales as data
from win95lx.apps import choice_dialog
assert all(Path(m.__file__).resolve().is_relative_to(a.src.resolve())for m in (model,data,choice_dialog))
assert len(model.REGIONS)==50 and model.REGIONS[14]=='English (United States)'and model.REGIONS[7]=='English (British)'
proof['roster']=[]
def frame(index):
 pop=window.list_popup
 snap=window.controller.pending
 capture('s%02d'%index)
 proof['roster'].append(dict(state=index,pending=snap.region,applied=window.controller.applied.region,focus=window.focus_action,open=pop is not None,scroll=pop.scroll if pop else None,value=pop.value if pop else None,apply=('apply',) in window.command_actions))
def trace():
 reset();open_sheet();window.move(a.origin,a.origin);wait(.12)
 assert tuple(window.get_position())==(a.origin,a.origin)
 frame(1)
 for begin,direction,end in ((2,'Up',7),(14,'Down',14)):
  initial=current()
  click(352,117);pop=window.list_popup
  assert isinstance(pop,regional.RegionPopup) and Gtk.grab_get_current() is pop and pop.has_grab()
  assert tuple(pop.get_position())==(a.origin+42,a.origin+129) and tuple(pop.get_size())==(318,171)
  assert pop.value==pop.scroll==model.REGIONS.index(initial.region)
  frame(begin)
  for k in range(1,8):
   key(direction)
   assert pop.value==(14-k if direction=='Up' else 7+k) and window.controller.pending==model.regional_preset(model.REGIONS[pop.value])
   assert pop.scroll==min(7 if direction=='Down' else 14,pop.value)
   assert current()==initial and window.controller.applied==initial
   frame(begin+k)
  key('Return')
  assert window.get_mapped()and not window.list_popup and not Gtk.grab_get_current()
  assert window.controller.pending.region==model.REGIONS[end] and current()==initial
  frame(begin+8)
  if begin==2:
   tab(1);assert current().region==model.REGIONS[7]
   tab(0);frame(13)
 cancel();assert current().region==model.REGIONS[7]
 checkpoint('US to British, page exit, British to US, Cancel preserved committed British')
def roster_effects():
 reset();open_sheet()
 key('Tab');assert window.focus_action==('region',)
 key('F4');pop=window.list_popup
 assert pop and pop.has_grab()
 key('Home')
 for index,label in enumerate(model.REGIONS):
  if index:key('Down',.026)
  assert pop.value==index and pop.scroll==max(0,index-12)and pop.choices[index]==label
  assert window.controller.pending==model.regional_preset(label)
  assert current().region==model.DEFAULT_REGION
 capture('last-page');key('Return')
 assert window.controller.pending.region=='Swedish'
 burst('Alt+a');assert current().region=='Swedish'
 for i,name in enumerate(model.REGIONS):
  if i==0:key('Home',.03)
  else:key('Down',.03)
  assert window.controller.pending==model.regional_preset(name)
  key('F4',.035)
  assert window.list_popup.value==i
  key('Return',.03)
  burst('Alt+a')
  assert current()==model.regional_preset(name)==model.RegionalController(cfg).applied
  assert json.loads(cfg.read_text())==asdict(current())
  assert not window.list_popup and Gtk.grab_get_current() is None
 cancel();open_sheet();assert window.controller.pending.region=='Swedish'
 key('Tab');key('Home');key('End');assert window.controller.pending.region=='Swedish'
 key('g');assert window.controller.pending.region=='German (Austrian)'
 key('g');assert window.controller.pending.region=='German (Liechtenstein)'
 cancel();assert current().region=='Swedish'
 checkpoint('All 50 rows visited by keyboard while open, then applied, individually read back and reopened. Closed letters and wrap matched candidate policy.')
def pointers():
 reset();open_sheet();click(352,117);pop=window.list_popup
 x,y=pop.get_position()
 def point(dx,dy):at(x+dx,y+dy,.05)
 def press(dx,dy):point(dx,dy);hit()
 def drag(start,end):
  point(309,start);button(d,1,1,0);wait(.04);assert pop.drag is not None
  point(309,end);button(d,1,0,0);wait(.05);assert pop.drag is None
 press(310,7);assert pop.scroll==13
 press(310,163);assert pop.scroll==14
 point(310,147);hit(5);assert pop.scroll==15
 hit(4);assert pop.scroll==14
 press(310,20);assert pop.scroll==1
 press(310,140);assert pop.scroll==14
 drag(1+pop.bar.thumb_top(14)+4,160);assert pop.scroll==37
 capture('thumb-last')
 drag(1+pop.bar.thumb_top(37)+4,10);assert pop.scroll==0
 capture('thumb-first');press(65,5)
 assert not window.list_popup and window.controller.pending.region=='Afrikaans'
 key('F4');key('Escape');assert window.get_mapped()and not window.list_popup and not Gtk.grab_get_current()
 key('F4');tab(1)
 assert not window.list_popup and current().region=='Afrikaans'
 tab(0);burst('Alt+Down');assert window.list_popup
 burst('Alt+Up');assert not window.list_popup
 key('F4');key('Tab');assert not window.list_popup and window.focus_action==('ok',)
 click(352,117);pop=window.list_popup;window.destroy();wait()
 assert not window.list_popup and not pop.get_mapped() and Gtk.grab_get_current() is None
 checkpoint('Wheel, arrows, track pages, drag both endpoints, click row, Escape, outside tab, Alt keys, Tab and destroy release grab')
def previous():
 from dataclasses import replace
 original=replace(model.regional_preset('Japanese'),currency='ZZZ',short_date='yy/MM/dd')
 save_preferences(original,cfg);raw=cfg.read_bytes()
 open_sheet();click(352,117);pop=window.list_popup
 assert len(pop.choices)==51 and pop.value==50
 key('Home');key('End');key('Return');assert window.controller.pending==original
 cancel();assert cfg.read_bytes()==raw
 open_sheet();click(352,117);burst('Home','Return')
 with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Cannot save regional profile')):
  modal(lambda:chord('Ctrl+Tab'),'Regional Settings Properties','legacy-write-failed')
 assert window.get_mapped() and window.tab==0 and window.controller.applied==original
 assert window.controller.pending.region=='Afrikaans'and cfg.read_bytes()==raw
 chord('Ctrl+Tab');assert window.tab==1 and current().region=='Afrikaans'
 tab(0);click(352,117);assert len(window.list_popup.choices)==50
 key('Escape');cancel()
 checkpoint('Legacy custom Japanese preserved unchanged, failed replacement keeps bytes, retry transitions to 50 official rows')
def italy():
 reset();open_sheet();click(352,117)
 burst('Home',*(['Down']*28),'Return')
 assert window.controller.pending.region=='Italian (Standard)'
 tab(2)
 assert current().currency_decimal=='' and current().currency_digits==0
 rect=dict(regional.FIELDS[2])['currency_digits'];click(rect[0]+110,rect[1]+10)
 assert window.list_popup
 modal(lambda:key('2'),'Regional Settings Properties','italian-fractions')
 assert window.get_mapped() and not window.list_popup and Gtk.grab_get_current()is None
 assert window.controller.pending.currency_digits==0
 field('currency_decimal');paste(',');click(rect[0]+110,rect[1]+10)
 burst('2','Return')
 assert window.controller.pending.currency_digits==2
 tab(0);assert current().currency_decimal==',' and current().currency_digits==2
 key('F4');key('Up');key('Down');key('Return');assert window.controller.pending==current()
 cancel()
 checkpoint('Italian nonfractional default, blank-decimal rejection and successful retry with explicit separator, same-region customization retained')

try:
 wait(.21);trace()
 if a.all:pointers();previous();italy();roster_effects()
 assert before==inventory(a.src)
 proof['passed']=True;checkpoint('PASS')
finally:
 shell.destroy();wait(.04)

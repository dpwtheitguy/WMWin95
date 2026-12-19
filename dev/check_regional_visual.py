"""Check Regional labels, hit rectangles and sample update policy through real XTest input on an owned display."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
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
 # Re-clicking an active edit places the caret. Request an explicit whole
 # selection before exercises that replace its contents.
 if window.entry.selection!=[0,len(window.entry.text)]:burst('Home','Shift+End')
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
def dropdown(name):
 x,y,w,h=dict(regional.FIELDS[window.tab])[name]
 click(x+w-8,y+10)
 assert window.focus_action==('field',name) and not window.editing_key
 assert window.numeric_popup and window.numeric_popup.has_grab()
def sample():
 x,y=window.get_position()
 pix=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x+81,y+81,289,25)
 return hashlib.sha256(pix.get_pixels()).hexdigest()
def fixed(name,expected,via='arrow',direction='End'):
 x,y,w,h=dict(regional.FIELDS[window.tab])[name]
 click(x+(w-1 if via=='arrow' else 7),y+9)
 popup=Gtk.grab_get_current()
 assert isinstance(popup,regional.ChoicePopup) and popup.has_grab() and not window.editing_key
 if name in ('currency_negative','currency_position'):
  assert all('¤' in v and '$'not in v for v in popup.choices)
  assert all('$' in v and '¤'not in v for v in regional.CHOICES[name])
  assert len(set(popup.choices))==len(popup.choices)
  assert tuple(k.replace('¤','$')for k in popup.choices)==regional.CHOICES[name]
 key(direction);key('Return');assert not popup.get_mapped()and Gtk.grab_get_current()is None
 assert getattr(window.controller.pending,name)==expected
def visual():
 open_sheet();tab(1)
 assert not cfg.exists()
 for name,y in [('grouping',184),('list_separator',365)]:
  click(182,y);assert window.editing_key==name and window.entry.text==','
 base=sample()
 fixed('negative_format','(1.1)',direction='Home');assert sample()==base
 fixed('leading_zero',False,via='body',direction='Home');assert window.controller.pending.number('0.7')=='.70'
 fixed('measurement','Metric',direction='Home')
 assert window.controller.pending.number(-1234)=='(1,234.00)'
 capture('number-fixed')
 tab(2);fixed('currency_position','1.1 $');fixed('currency_negative','(1.1 $)',via='body')
 assert window.controller.pending.number(-1234,True)=='(1,234.00 $)'
 capture('currency-fixed')
 click(346,424);assert window.get_mapped() and current().currency_negative=='(1.1 $)'
 payload=json.loads(cfg.read_text());assert payload['currency_position']=='1.1 $' and '¤' not in cfg.read_text()
 assert current().number(1234,True)=='1,234.00 $'
 cancel();open_sheet();tab(2)
 assert window.controller.pending.currency_negative=='(1.1 $)' and current().measurement=='Metric'
 assert window.controller.pending.negative_format=='(1.1)'
 checkpoint('Both corrected editable rows; five fixed lists from body and far arrow edge; 20 pattern labels preserve raw dollar tokens, formatting and reopened JSON')
 for page,name in [(2,'currency_digits'),(1,'digits')]:
  if window.tab!=page:tab(page)
  previous=sample()
  dropdown(name);burst('Home','Escape')
  assert not window.numeric_popup and getattr(window.controller.pending,name)==0
  assert getattr(current(),name)==2 and sample()==previous
  capture(name+'-pending')
  with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Read only')):
   modal(lambda:burst('Alt+a'),'Regional Settings Properties',name+'-failure')
  assert getattr(current(),name)==2 and sample()==previous
  capture(name+'-failed')
  click(346,424)
  assert not window.sample_numbers and getattr(current(),name)==0 and sample()!=previous
  capture(name+'-applied')
  previous=sample();dropdown(name);burst('End','Escape');assert sample()==previous
  assert getattr(window.controller.pending,name)==9
  cancel();assert getattr(current(),name)==0
  open_sheet()
 checkpoint('Number and Currency sample pixels unchanged on pending numeric edits and failed save; successful Apply refreshed samples, Cancel retained persisted values')
 tab(2);dropdown('currency_digits');burst('7','Escape')
 assert window.sample_numbers=={'currency_digits':0}
 tab(0);assert current().currency_digits==7 and not window.sample_numbers
 click(352,117);popup=Gtk.grab_get_current();assert popup
 key('Return')
 assert window.controller.pending.region=='English (United States)' and window.controller.pending.currency_digits==7
 click(352,117);burst(*(['Up']*7+['Return']));assert window.controller.pending.region=='English (British)'
 tab(2);assert window.controller.pending.currency_digits==2
 field('currency');paste('USD');key('Tab')
 assert window.controller.pending.currency=='USD'
 capture('custom-symbol')
 assert window.controller.pending.number(1234,True)=='USD1,234.00'
 cancel();assert current().currency=='£' and current().currency_digits==2
 checkpoint('Page exit saves numeric samples; a new Region resets them. Editable currency symbol still formats pending amounts dynamically.')
try:
 wait(.21);visual()
 assert before==inventory(a.src)
 proof['passed']=True;checkpoint('PASS')
finally:
 shell.destroy();wait(.04)

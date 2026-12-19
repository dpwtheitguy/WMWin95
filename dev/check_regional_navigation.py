"""Check Regional access keys, focus traversal, popup ownership and failed saves on owned X11."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if not a.child:
 a.output.mkdir(exist_ok=False);run(__file__,sys.argv[1:],a.size,timeout=165);raise SystemExit
if not __debug__ or not owns_display(os.environ['DISPLAY'],a.display_pid):
 raise RuntimeError('Regional navigation requires enabled assertions and an owned X11 display.')
sys.path.insert(0,str(a.src.resolve()))
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
root_window=Gdk.get_default_root_window()
assert (root_window.get_width(),root_window.get_height())==tuple(map(int,a.size.split('x')))
callback_errors=[]
def record_callback_error(kind,error,traceback):
 callback_errors.append(str(error))
 sys.__excepthook__(kind,error,traceback)
sys.excepthook=record_callback_error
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
proof={'source':str(a.src.resolve()),'source_inventory':before,'size':a.size,'checks':[],
       'modules':{k:before[k]for k in ('win95lx/apps/regional.py','win95lx/shell/text_entry.py',
                                       'win95lx/control_panel/regional_preferences.py')}}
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
from win95lx.control_panel import regional_preferences as model
assert Path(model.__file__).resolve().is_relative_to(a.src.resolve())
def reset():
 save_preferences(model.RegionalPreferences(),cfg)
 assert current()==model.RegionalPreferences()
# Expected targets are independent of the implementation's ACCESS_KEYS map.
TARGETS={
 1:(('d','decimal'),('t','digits'),('g','grouping'),('i','group_size'),('e','negative_sign'),('f','negative_format'),('z','leading_zero'),('m','measurement'),('l','list_separator')),
 2:(('s','currency'),('c','currency_position'),('f','currency_negative'),('d','currency_decimal'),('t','currency_digits'),('g','currency_grouping'),('i','currency_group_size')),
 3:(('m','am'),('p','pm'),('s','time_separator'),('t','time_style')),
 4:(('s','short_date'),('d','date_separator'),('l','long_date'))}
def route(letter):chord('Alt_L+'+letter)
def selected(name):
 assert window.focus_action==('field',name),(window.focus_action,name)
 if name in regional.EDIT_LIMITS:
  assert window.editing_key==name and window.entry.selection==[0,len(window.entry.text)],(name,window.editing_key,window.entry)
 else:assert window.editing_key is None
def focus():
 for page,fields in TARGETS.items():
  open_sheet();tab(page);selected(fields[0][1])
  expected=[('field',key) for _,key in fields]+[('ok',),('cancel',),('tab',page)]
  for direction in (1,-1):
   for i in range(1,len(expected)+1):
    if direction==1:key('Tab',.04)
    else:chord('Shift+Tab')
    assert window.focus_action==expected[(direction*i)%len(expected)],(page,window.focus_action,i,direction)
  route(fields[-1][0])
  for letter,name in fields:
   assert window.focus_action!=('field',name)
   route(letter);selected(name)
   if name in regional.EDIT_LIMITS:
    key('Home',.03);route(letter);selected(name)
  if page==4:
   route('d');route('c');selected('long_date')
  cancel()
 checkpoint('23 enabled field access keys, disabled calendar label forwarding, repeated Alt and complete forward and reverse clean traversal')
 open_sheet()
 burst('Ctrl+Tab','Alt+t');selected('digits')
 burst('Ctrl+Tab','Alt+f');selected('currency_negative')
 burst('Ctrl+Tab','Alt+t');selected('time_style')
 burst('Ctrl+Tab','Alt+d');selected('date_separator')
 burst('Ctrl+Tab','Alt+d');assert window.tab==0 and window.focus_action==('region',)
 cancel()
 checkpoint('Queued Ctrl+Tab followed by duplicate page-local access keys, stale page route ignored')
def edit_popups():
 for page,fields in TARGETS.items():
  open_sheet();tab(page)
  for letter,name in fields:
   if name not in regional.EDIT_LIMITS:continue
   route(letter);selected(name);value=window.entry.text
   key('F4',.06);pop=window.list_popup;assert pop and window.caption_active and Gtk.grab_get_current()is pop
   if name not in ('short_date','long_date','time_style'):assert pop.choices==(value,)
   key('Escape',.055);selected(name)
   assert not window.list_popup and not Gtk.grab_get_current()
   key('x',.05);assert window.entry.text=='x'
   burst('Home','Shift+End');paste(value)
   assert window.entry.text==value
  cancel()
 checkpoint('Editable F4 and Escape, live caption, restored selection and typing for all 14 fields')
 open_sheet();tab(3);route('t')
 for i in range(1,4):
  key('Down',.06);selected('time_style')
  assert window.entry.text==('hh:mm:ss tt','H:mm:ss','HH:mm:ss')[i-1]
 for i in range(3):
  key('Up',.06)
 assert window.entry.text=='h:mm:ss tt'
 burst('F4','Down','Escape');assert window.entry.text=='hh:mm:ss tt'
 burst('F4','Down','Return');assert window.entry.text=='H:mm:ss'
 key('F4');assert window.list_popup.value==0 and window.entry.text=='H:mm:ss'
 key('Escape');assert window.entry.text=='H:mm:ss'
 burst('Alt+t','F4','Down','Tab')
 assert window.focus_action==('ok',) and not window.list_popup
 route('t');key('F4');click(118,196)
 assert not window.list_popup and window.focus_action==('field','am')
 route('t');key('F4');pop=window.list_popup;window.destroy();wait()
 assert not pop.get_mapped() and not Gtk.grab_get_current()
 checkpoint('Style arrows through mixed case, open Return and Escape, prefix match, popup Tab, outside click and owner destruction')
def assert_owner_focus():
 from gi.repository import GdkX11
 xid=u();revert=i()
 f(x,'XGetInputFocus',i,v,C.POINTER(u),C.POINTER(i))(d,C.byref(xid),C.byref(revert))
 assert xid.value==window.get_window().get_xid() and window.is_active() and window.caption_active
 assert not window.list_popup and Gtk.grab_get_current()is None
def fixed():
 for page,letter,name,values in (
   (1,'f','negative_format',('(1.1)','1.1 -')),
   (1,'z','leading_zero',(False,True)),
   (1,'m','measurement',('Metric','U.S.')),
   (2,'c','currency_position',('$1.1','1.1 $')),
   (2,'f','currency_negative',('($1.1)','(1.1 $)'))):
  open_sheet();tab(page);route(letter)
  key('Home',.06);assert getattr(window.controller.pending,name)==values[0]
  key('Down',.06);assert getattr(window.controller.pending,name)!=values[0]
  key('Up',.06);assert getattr(window.controller.pending,name)==values[0]
  assert ('apply',)in window.command_actions
  burst('F4','End','Escape');assert getattr(window.controller.pending,name)==values[1]
  assert_owner_focus()
  key('F4');pop=window.list_popup;assert pop and window.caption_active
  if name=='currency_negative':
   assert pop.visible==10 and pop.scroll==6
   x,y=pop.get_position();at(x+110,y+7,.05);hit();assert pop.scroll==5
   at(x+110,y+122,.05);hit();assert pop.scroll==6
  key('Escape');cancel()
 checkpoint('All five nonnumeric fixed lists, retained first/last, sticky Apply after reversal, 16-row currency list scrolling')
def queued_ownership():
 open_sheet();key('Tab')
 for target in ('region','digits','time_style','long_date'):
  if target!='region':
   page,letter={'digits':(1,'t'),'time_style':(3,'t'),'long_date':(4,'l')}[target]
   tab(page);route(letter)
  for closing in ('Escape','Return','F4'):
   burst('F4','End',closing)
   assert_owner_focus()
  if target=='region':burst('Home',*(['Down']*14))
  elif target=='digits':key('2')
  elif target=='time_style':burst('Home','Shift+End');paste('h:mm:ss tt')
 cancel()
 checkpoint('Queued F4, End and close returned actual X11 focus to owner for region, digits and both editable styles')
def failures():
 open_sheet();tab(3);route('t');key('Delete')
 modal(lambda:route('m'),'Regional Settings Properties','blocked-alt')
 assert window.editing_key=='time_style' and not window.entry.text and not window.list_popup
 paste('H:mm:ss');route('p');selected('pm')
 saved=cfg.read_bytes()
 with patch.object(Path,'replace',side_effect=PermissionError('Write failed')):
  modal(lambda:route('a'),'Regional Settings Properties','failed-apply')
 assert cfg.read_bytes()==saved and window.get_mapped()and window.editing_key=='pm'
 route('a');assert current().time_style=='H:mm:ss'
 cancel();open_sheet();tab(3);route('t');selected('time_style')
 assert window.entry.text=='H:mm:ss'
 cancel();checkpoint('Invalid field blocks access key, failed save retains prior file and focus, retry and reopen')
try:
 wait(.2);reset();raw=cfg.read_bytes()
 focus();edit_popups();fixed();queued_ownership()
 assert cfg.read_bytes()==raw
 failures()
finally:shell.destroy();wait(.05)
assert before==inventory(a.src) and not callback_errors,callback_errors
proof['passed']=True;checkpoint('PASS')

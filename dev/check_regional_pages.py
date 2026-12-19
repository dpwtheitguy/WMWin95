"""Exercise Regional page transitions and failure recovery through real XTest input on an owned display."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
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
from dataclasses import asdict
from datetime import datetime
from win95lx.control_panel import regional_preferences as model
assert Path(model.__file__).resolve().is_relative_to(a.src.resolve())
proof['matrix']=[]
def reset():
 save_preferences(model.RegionalPreferences(),cfg)
 assert current()==model.RegionalPreferences()
def choose(name,direction):
 if name=='region':click(352,117)
 else:
  x,y,w,h=dict(regional.FIELDS[window.tab])[name];click(x+w-7,y+9)
 pop=Gtk.grab_get_current();assert isinstance(pop,regional.ChoicePopup)
 if name=='region':burst(*(['Up' if direction=='Down' else 'Down']*7))
 else:key(direction)
 key('Return');assert Gtk.grab_get_current() is None and window.get_mapped()
def values(p):
 return dict(region=p.region,digits=p.digits,group_size=p.group_size,currency_group_size=p.currency_group_size,currency_digits=p.currency_digits,time_style=p.time_style,short_date=p.short_date)
def matrix():
 for method in ('pointer','keyboard'):
  for page,name in enumerate(('region','digits','currency_digits','time_style','short_date')):
   reset();open_sheet()
   if page:tab(page)
   first=current();raw=cfg.read_bytes()
   choose(name,'End'if page==1 else'Down')
   if page==1:choose('group_size','End')
   candidate=window.controller.pending
   assert candidate!=first and current()==first and window.controller.applied==first
   if page==0:
    assert candidate.region=='English (British)'and candidate.short_date=='dd/MM/yy'and candidate.time_style=='HH:mm:ss'
   if page==1:assert candidate.digits==candidate.group_size==9
   if page==2:assert candidate.currency_digits==3
   if page==3:assert candidate.time_style=='hh:mm:ss tt'
   if page==4:assert candidate.short_date=='M/d/yyyy'
   capture(method+'-'+name+'-pending')
   tab(page)
   assert cfg.read_bytes()==raw and window.controller.pending==candidate and window.tab==page
   assert ('apply',)in window.command_actions
   if method=='pointer':target=2 if page==1 else 1;tab(target)
   else:target=(page+1)%5;chord('Ctrl+Tab')
   assert window.tab==target
   assert current()==candidate==window.controller.applied==window.controller.backend.preferences(),(page,method,current(),candidate)
   assert cfg.read_bytes()!=raw and json.loads(cfg.read_text())==asdict(candidate)
   assert ('apply',)not in window.command_actions
   capture(method+'-'+name+'-committed')
   saved=cfg.read_bytes()
   if method=='pointer':tab(page)
   else:chord('Ctrl+Shift+Tab')
   assert window.tab==page and window.controller.pending==candidate
   choose(name,'2'if page==1 else'Home'if page==0 else'Up')
   if page==1:choose('group_size','3')
   reverted=window.controller.pending
   assert getattr(reverted,name)==getattr(first,name)and reverted!=candidate
   if method=='pointer':cancel()
   else:click(273,425);assert not window.get_mapped()
   assert saved==cfg.read_bytes()and current()==candidate
   open_sheet();assert window.controller.applied==candidate
   if page:tab(page)
   assert window.controller.pending==candidate
   cancel()
   proof['matrix'].append(dict(method=method,page=page,field=name,initial=values(first),saved=values(candidate),discarded=values(reverted),reopened=values(current())))
   checkpoint(method+' '+name+' changed on page exit, retained after active-page Cancel and reopen')
def failed_switches():
 reset();open_sheet();tab(3);entry=field('time_style')
 key('Delete')
 modal(lambda:click(270,41),'Regional Settings Properties','invalid-field')
 assert window.tab==3 and window.focus_action==('field','time_style')and window.editing_key=='time_style'and entry.text==''
 assert current()==model.RegionalPreferences()
 paste('HH:mm:ss');chord('Shift+Left');selection=entry.selection[:]
 prior=cfg.read_bytes()
 for i,task in enumerate((lambda:click(265,37),lambda:chord('Ctrl+Tab'),lambda:burst('Alt+a'),lambda:key('Return'))):
  with patch.object(Path,'replace',side_effect=PermissionError('Test write refused')):
   modal(task,'Regional Settings Properties','save-failure-'+str(i))
  assert window.get_mapped()and window.tab==3 and window.entry is entry
  assert window.editing_key=='time_style' and window.focus_action==('field','time_style')
  assert entry.text=='HH:mm:ss'and entry.selection==selection and window.controller.pending.time_style=='HH:mm:ss'
  assert cfg.read_bytes()==prior and window.controller.backend.preferences()==window.controller.applied==current()
  assert not list(cfg.parent.glob('regional.json.*.tmp'))
 chord('Ctrl+Tab');assert window.tab==4 and current().time_style=='HH:mm:ss'
 assert current().short_time(datetime(2026,5,3,15,4,5))=='15:04'
 saved=cfg.read_bytes()
 field('short_date');paste('yyyy-MM-dd')
 with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Disk full')):
  modal(lambda:chord('Ctrl+Tab'),'Regional Settings Properties','second-page-failure')
 assert window.tab==4 and saved==cfg.read_bytes()
 cancel();assert saved==cfg.read_bytes()and current().short_date=='M/d/yy'
 checkpoint('Validation, atomic replace denial by pointer, Ctrl+Tab, Apply and OK; selection, rollback, temporary cleanup, retry and next-page failure')
def queued():
 reset();open_sheet();tab(3)
 with patch('win95lx.control_panel.preferences.save_preferences',wraps=save_preferences) as spy:
  burst('Alt+t','h','Ctrl+Tab','Tab')
  assert window.tab==4 and window.editing_key=='date_separator' and current().time_style=='h'
  assert spy.call_count==1
  burst('Ctrl+Tab','Ctrl+Tab','Ctrl+Tab','Ctrl+Tab');assert window.tab==3
  assert spy.call_count==1
  tab(3);assert spy.call_count==1
  burst('Alt+F4');assert not window.get_mapped()and spy.call_count==1
 assert current().time_style=='h'
 checkpoint('Queued edit, Ctrl+Tab and Tab before repaint; same tab, clean pages and Alt+F4 caused no additional saves')
def calculator_effect():
 from win95lx.apps import calculator
 assert Path(calculator.__file__).resolve().is_relative_to(a.src.resolve())
 reset();calc=calculator.build_window();calc.show_all();wait(.2);shell.accessory_windows['calc']=calc
 try:
  for k in '1.5':calc.press(k)
  assert calc.readout.get_text()=='1.5'
  open_sheet();tab(1);field('grouping');paste(' ');field('decimal');paste(',')
  assert calc.readout.get_text()=='1.5'
  with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Test save refused')):
   modal(lambda:chord('Ctrl+Tab'),'Regional Settings Properties','calculator-save-failure')
  assert calc.readout.get_text()=='1.5' and calc.decimal_button.get_label()=='.'
  chord('Ctrl+Tab');assert window.tab==2 and current().decimal==','
  assert calc.readout.get_text()=='1,5' and calc.decimal_button.get_label()==','
  field('currency');paste('USD');cancel()
  assert calc.readout.get_text()=='1,5'and current().currency=='$'
  assert current().number('1234.5')=='1 234,50' and current().calculator_input('1 234,50')=='1234.50'
  open_sheet();tab(1);field('decimal');paste('.')
  with patch.object(calc,'refresh',side_effect=RuntimeError('Test stale Calculator')):
   modal(lambda:chord('Ctrl+Tab'),'Regional Settings Properties','stale-calculator')
  assert current().decimal=='.' and window.controller.applied==current() and window.tab==2
  assert calc.readout.get_text()=='1,5'
  calc.refresh();assert calc.readout.get_text()=='1.5'
  cancel()
  checkpoint('Post-save Calculator refresh failure reported without undoing a saved decimal or trapping navigation')
  checkpoint('Live Calculator decimal button and readout, persisted formatter, rollback and active-page Cancel')
 finally:
  del shell.accessory_windows['calc'];calc.destroy();wait(.1)
try:
 wait(.21);matrix();failed_switches();queued();calculator_effect()
 assert before==inventory(a.src)
 proof['passed']=True;checkpoint('PASS')
finally:
 shell.destroy();wait(.04)

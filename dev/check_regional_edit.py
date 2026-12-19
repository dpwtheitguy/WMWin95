"""Exercise Regional edits through real XTest input on an owned display and disposable HOME."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if not a.child:
 a.output.mkdir(exist_ok=False);run(__file__,sys.argv[1:],a.size,timeout=85);raise SystemExit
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
from types import SimpleNamespace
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
def navigation():
 open_sheet();tab(3);entry=field('time_style');paste('hh mm ss')
 actions=[('End',8,8),('Ctrl+a',8,8),('Home',0,0),('Shift+End',0,8),('Ctrl+c',0,8),
          ('Left',7,7),('Shift+Home',0,7),('Right',1,1),('End Shift+Home',0,8),('Left',0,0),
          ('Home Shift+Right Shift+Right Shift+Right',0,3),('Ctrl+c',0,3),('Shift+Left',0,2),
          ('Ctrl+a',0,2),('End Ctrl+Left',6,6),('Ctrl+Right',8,8),('Home Ctrl+Shift+Right',0,3),('End',8,8)]
 for n,(keys,left,right) in enumerate(actions):
  if keys=='Ctrl+c':clip.set_text('guard',-1)
  for k in keys.split():chord(k)
  assert entry.selection==[left,right],(n,keys,entry)
  if keys=='Ctrl+c':assert clip.wait_for_text()==entry.text[left:right]
  capture('navigation-%02d'%n)
 cancel();assert not cfg.exists()
 checkpoint('18 measured directional ranges and full or partial copy')
def native():
 open_sheet();tab(3);entry=field('time_style')
 paste('hh:mm:ss tt');assert entry.text=='hh:mm:ss tt'
 keys=['End','Ctrl+Left','Ctrl+Left','Home Ctrl+Right','End Ctrl+Shift+Left','Ctrl+Insert','Ctrl+x','Ctrl+v','Ctrl+Shift+Left','Shift+Delete','Shift+Insert','Home Shift+End Ctrl+c','End Shift+Left Shift+Left Right','Home Shift+Right Shift+Right Left']
 for n,keyset in enumerate(keys):
  if n in [5,6,9,11]:clip.set_text('guard',-1)
  for c in keyset.split():chord(c)
  tag='s%02d'%n
  capture(tag)
  # Native Regional Settings, Time style, OSR2.5 classic, Desktop Update and Plus.
  expected=((11,11),(9,9),(0,0),(9,9),(9,11),(9,11),(9,9),(11,11),
            (9,11),(9,9),(11,11),(0,11),(10,10),(1,1))
  assert tuple(entry.selection)==expected[n],(n,entry)
  assert entry.text==('hh:mm:ss 'if n in (6,9)else'hh:mm:ss tt')
  if n in [5,6,9,11]:assert clip.wait_for_text()==('hh:mm:ss tt'if n==11 else'tt')
 cancel();assert not cfg.exists()
 checkpoint('14 punctuation navigation and clipboard states. Escape discarded edits.')
def exercise_fields():
 open_sheet();capture('region')
 edits=[]
 for page in (1,2,3,4):
  chord('Ctrl+Tab');assert window.tab==page
  capture('page-'+str(page))
  for name,_ in regional.FIELDS[page]:
   if name not in regional.EDIT_LIMITS:continue
   entry=field(name);edits.append(name)
   assert isinstance(entry,text_entry.ClassicEdit)
   expected=entry.text;assert expected and entry.selection==[0,len(expected)]
   clip.set_text('guard',-1);chord('Ctrl+c');assert clip.wait_for_text()==expected
   key('Left',.04);assert entry.cursor==len(expected)-1
   key('Home',.04);chord('Shift+End');assert entry.selection==[0,len(expected)]
   chord('Ctrl+x');assert entry.text=='' and window.controller.edited==name
   chord('Ctrl+v');assert entry.text==expected and window.controller.edited==name and ('apply',) in window.command_actions
 assert len(edits)==14
 proof['edits']=edits
 chord('Ctrl+Tab');assert window.tab==0
 chord('Ctrl+Shift+Tab');assert window.tab==4
 tab(3);assert window.editing_key=='am'
 key('Tab');assert window.editing_key=='pm'
 key('Tab');assert window.editing_key=='time_separator'
 key('Tab');assert window.editing_key=='time_style'
 chord('Shift+Tab');assert window.editing_key=='time_separator'
 cancel();assert not cfg.exists()
 checkpoint('All five tabs, 14 editable fields, tab order and Escape')
def errors():
 open_sheet();tab(3);entry=field('time_style')
 original=entry.text
 clip.set_text('long'*22,-1)
 modal(lambda:chord('Ctrl+v'),'Regional Settings Properties','invalid-paste')
 assert entry.text==original and entry.selection==[0,len(original)]
 key('Delete');assert not entry.text
 modal(lambda:key('Return'),'Regional Settings Properties','invalid-time')
 assert window.get_mapped()and window.editing_key=='time_style'and not cfg.exists()
 paste('HH:mm:ss');assert entry.text=='HH:mm:ss'
 with patch('win95lx.control_panel.preferences.save_preferences',side_effect=OSError('Temporary write error')):
  modal(lambda:burst('Alt+a'),'Regional Settings Properties','apply-error')
 assert not cfg.exists()and window.controller.applied.time_style==original and window.controller.pending.time_style=='HH:mm:ss'
 burst('Alt+a');assert cfg.exists()and current().time_style=='HH:mm:ss'
 assert window.get_mapped();capture('applied')
 saved=cfg.read_bytes()
 field('time_style');paste('h:mm tt');tab(4);assert current().time_style=='h:mm tt';cancel()
 assert cfg.read_bytes()!=saved and current().time_style=='h:mm tt'
 checkpoint('Oversized paste, invalid format, Apply error and retry, Cancel retained last page switch')
 open_sheet();tab(3);entry=field('time_style');assert entry.text=='h:mm tt'
 burst('h','Alt+a');assert window.get_mapped()and current().time_style=='h',entry
 field('time_style');paste('hh:mm:ss tt');burst('Alt+F4')
 assert not window.get_mapped()and current().time_style=='h'
 open_sheet();tab(3);field('time_style');paste('hh:mm:ss tt');key('Return')
 assert not window.get_mapped()and current().time_style=='hh:mm:ss tt'
 open_sheet();tab(3);burst('Alt+t');assert window.entry.text=='hh:mm:ss tt'
 click(302,426)
 assert not window.get_mapped()
 checkpoint('Immediate Alt+A, Alt+F4, default Return, reopen')
class Delayed:
 def __init__(self):self.pending=[]
 def request_text(self,cb,token):self.pending.append((cb,token))
 def deliver(self,text):
  cb,tok=self.pending.pop(0);cb(self,text,tok);wait(.05)
 def set_text(self,*args):raise RuntimeError('Clipboard unavailable')
def pointer_apply():
 open_sheet();tab(3);field('time_style');paste('H:mm:ss')
 assert ('apply',)in window.command_actions and current().time_style!='H:mm:ss'
 click(346,424);assert current().time_style=='H:mm:ss' and window.get_mapped()
 field('time_style');paste('hh:mm:ss tt')
 click(271,425);assert not window.get_mapped()and current().time_style=='H:mm:ss'
 open_sheet();tab(3);burst('Alt+t');assert window.entry.text=='H:mm:ss'
 field('time_style');paste('HH:mm');click(187,425)
 assert not window.get_mapped()and current().time_style=='HH:mm'
 checkpoint('Pointer Apply, Cancel, OK and reopen')
def replay():
 open_sheet();tab(3);entry=field('time_style');existing=entry.text
 delayed=Delayed()
 with patch.object(regional,'Gtk',SimpleNamespace(Clipboard=SimpleNamespace(get=lambda *_:delayed))):
  chord('Ctrl+v');key('Home');delayed.deliver('wrong');assert entry.text==existing
  chord('Ctrl+v');chord('Ctrl+Tab');delayed.deliver('wrong')
  assert window.tab==4 and entry.text==existing
  tab(3);entry=field('time_style')
  chord('Ctrl+v');chord('Ctrl+v');delayed.deliver('stale');assert entry.text==existing
  delayed.deliver('H:mm');assert entry.text=='H:mm'
  key('Home');chord('Shift+End')
  modal(lambda:chord('Ctrl+x'),'Regional Settings Properties','cut-failure')
  assert entry.text=='H:mm' and entry.selection==[0,4]
  chord('Ctrl+v')
  shell.get_window().focus(Gdk.CURRENT_TIME);wait(.16)
  assert window.paste_request is None
  window.get_window().focus(Gdk.CURRENT_TIME);wait(.12);delayed.deliver('lost');assert entry.text=='H:mm'
  chord('Ctrl+v');cancel();delayed.deliver('wrong');assert entry.text=='H:mm'
 assert current().time_style==existing
 checkpoint('Delayed replies after navigation, next request and destroy. Clipboard write failure retained selection.')
try:
 wait(.21);navigation();native();exercise_fields();errors();replay();pointer_apply()
 assert before==inventory(a.src)
 proof['passed']=True;checkpoint('PASS')
finally:
 shell.destroy();wait(.04)

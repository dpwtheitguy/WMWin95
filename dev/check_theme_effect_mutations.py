"""Seven-component real-provider mutations on owned X11; saver environment stubbed."""
from pathlib import Path
import os,sys,subprocess,ctypes as C,json,threading,time,traceback,select,hashlib,argparse,uuid
from types import SimpleNamespace as NS
HERE=Path(__file__).resolve().parent;ROOT=next(p for p in HERE.parents if (p/'WIN95LX_PLAN.md').exists())
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
import owned_x11
from candidate_scope import inventory
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,v):path.write_text(json.dumps(v,indent=2)+'\n')
def check(a):
 out=a.output
 assert owned_x11.owns_display(os.environ['DISPLAY'],a.display_pid)
 assert sys.pycache_prefix and not Path(sys.pycache_prefix).exists()
 sys.path.insert(0,str(a.source))
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GLib
 from win95lx.apps import screensaver_host as hostmod, screensaver_ownership as ownership
 from win95lx.control_panel import screensaver_runtime as runtime
 from win95lx.control_panel.screensaver_preferences import ScreenSaverPreferences
 from win95lx.apps.desktop_themes import DesktopThemesWindow
 from win95lx.shell.app import Shell
 def fatal(*exc):
  traceback.print_exception(*exc);os._exit(90)
 sys.excepthook=fatal
 threading.excepthook=lambda a:fatal(a.exc_type,a.exc_value,a.exc_traceback)
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');W=C.c_ulong;D=C.c_void_p;I=C.c_int
 def f(lib,name,res,*args):
  fn=getattr(lib,name);fn.argtypes=args;fn.restype=res;return fn
 display=f(x,'XOpenDisplay',D,C.c_char_p)(None)
 get=f(x,'XGetInputFocus',I,D,C.POINTER(W),C.POINTER(I))
 focus_target=f(x,'XSetInputFocus',I,D,W,I,W)
 flush=f(x,'XSync',I,D,I)
 motion=f(t,'XTestFakeMotionEvent',I,D,I,I,I,W)
 button=f(t,'XTestFakeButtonEvent',I,D,I,I,W)
 press=f(t,'XTestFakeKeyEvent',I,D,I,I,W)
 code=f(x,'XKeysymToKeycode',C.c_ubyte,D,W)
 def focus():
  n=W();revert=I();get(display,C.byref(n),C.byref(revert));return n.value
 def pump(sec=.08):
  deadline=time.monotonic()+sec
  while time.monotonic()<deadline:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.002)
  Gdk.Display.get_default().sync()
 def wait(fn,what,seconds=5):
  deadline=time.monotonic()+seconds
  while not fn():
   if time.monotonic()>deadline:raise AssertionError((what,focus(),host.status,host.busy,layer.get_visible()))
   pump(.012)
  pump(.045)
 def key(name):
  n=code(display,Gdk.keyval_from_name(name));assert n
  assert press(display,n,1,0)and press(display,n,0,0);flush(display,0);pump()
 def click(x,y):
  assert motion(display,-1,int(x),int(y),0);assert button(display,1,1,0)and button(display,1,0,0)
  flush(display,0);pump()
 def hit(w,name):
  rect=next(r for r,k in w.hits if k==(name,));wx,wy=w.get_position()
  click(wx+rect[0]+rect[2]//2,wy+rect[1]+rect[3]//2+w.body_offset)
 def focus_on(w):
  focus_target(display,w.get_window().get_xid(),1,0);flush(display,0);pump()
  assert focus()==w.get_window().get_xid()
 class Owner:
  def __init__(self):self.state=NS(ready=True,active=False,external_inhibited=False,error='',mode=None)
  def refresh(self):return self.state
  def close(self):pass
 class Idle:
  delay=0
  def seconds(self):return self.delay
  def close(self):pass
 from win95lx.apps.desktop_themes import controller_for
 from win95lx.apps.theme_dialogs import ThemeFileDialog,ThemeQuestion
 from win95lx.control_panel.theme_appearance import appearance
 from win95lx.control_panel.theme_preferences import COMPONENTS
 from win95lx.apps import dialogs
 from unittest.mock import patch
 import errno
 from theme_selected_effects import before_effects,assert_selected
 ownership.SaverOwnership=Owner;hostmod.X11Idle=Idle
 shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.24)
 host=hostmod.host_for(shell);layer=shell.taskbar_layer
 if host.idle_source:GLib.source_remove(host.idle_source);host.idle_source=None
 assert appearance.color_state is not None
 name='W95UATCurrent';theme='Nature (high color)'
 rows=[]
 def chord(k,m='Alt_L'):
  mod=code(display,Gdk.keyval_from_name(m));assert press(display,mod,1,0);key(k);assert press(display,mod,0,0);flush(display,0);pump(.04)
 def at(w,px,py):
  x,y=w.get_position();click(x+px,y+py)
 def hit(w,*name):
  rect=next(r for r,k in w.hits if k==name);at(w,rect[0]+rect[2]//2,rect[1]+rect[3]//2+w.body_offset)
 def owned(w):
  assert w.get_window() and focus()==w.get_window().get_xid(),(w,focus())
 def capture(w,tag):
  pump(.1);owned(w)
  x,y=w.get_position();width,height=w.get_size()
  pix=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x,y,width,height)
  assert (pix.get_width(),pix.get_height())==(width,height)
  pix.savev(str(out/(tag+'.png')),'png',[],[])
  widget=w.get_focus()
  rows.append(dict(name=tag,position=[x,y],size=[width,height],focus=focus(),owner=w.get_transient_for().get_window().get_xid(),widget=widget.get_accessible().get_name()if widget else None))
  save(out/'states.json',rows)
 def select(w,index):
  hit(w,'theme');p=w.popup_window;assert p and p.get_visible();key('Home')
  if index==len(w.names)-1:key('End')
  else:
   for _ in range(index):key('Down')
  assert p.value==index,(p.value,index);key('Return');pump(.12)
 def modal(w,cls,op,fn):
  done=[]
  def drive():
   dlgs=[d for d in Gtk.Window.list_toplevels()if isinstance(d,cls)and d.get_visible()and d.get_transient_for()==w]
   if not dlgs:return True
   assert len(dlgs)==1
   d=dlgs[0];pump(.1);owned(d);fn(d);done.append(True)
   return False
  GLib.timeout_add(90,drive);op();pump(.1);assert done
  owned(w)
  assert not any(isinstance(d,cls)and d.get_visible()for d in Gtk.Window.list_toplevels())
 def type_qa(d):
  assert d.get_focus()==d.filename
  for ch in name:
   if ch.isupper():chord(ch.lower(),'Shift_L')
   else:key(ch.lower())
  assert d.filename.get_text()==name,d.filename.get_text()
 def mainwindow():
  c=controller_for(shell)
  w=DesktopThemesWindow(shell,c);w.show_all();pump(.15);focus_on(w);assert c.pending is None
  return w,c
 def palette(index):
  return [sum(v<<(8*i)for i,v in enumerate(appearance.color(k)))for k in roles]
 w,c=mainwindow()
 steps=[]
 def ok(tag):
  steps.append(tag);save(out/'steps.json',steps);print(tag,flush=True)
 def move(d,x,y):
  a,b=d.get_position();assert motion(display,-1,a+x,b+y,0);flush(display,0);pump(.05)
 def hold(on):
  assert button(display,1,int(on),0);flush(display,0);pump(.045)
 def saveqa(d):type_qa(d);key('Return')
 def browse(d):chord('Tab','Shift_L');assert d.columns.has_focus()
 def open_other(fn):
  modal(w,ThemeFileDialog,lambda:select(w,len(w.names)-1),fn)
 try:
  from win95lx.control_panel.theme_store import decode_theme
  from copy import deepcopy
  themes=['Nature (high color)','Travel (high color)','Science (256 color)','Sports (256 color)','Mystery (high color)']
  available=tuple(k for k in COMPONENTS if k in c.providers)
  masks=[('colors',),('fonts',),('metrics',),('icons','pointers'),('sounds',),available]
  assert all(set(COMPONENTS)<=set(c.themes[t]) for t in themes)
  assert set(c.providers)>=set(COMPONENTS)-{'screensaver'},'All seven feasible host providers required'
  scenarios=[]
  from theme_selected_effects import before_effects,assert_selected
  from win95lx.control_panel.theme_appearance import appearance
  from unittest.mock import patch
  base={name:provider.snapshot()for name,provider in c.providers.items()}
  target='Nature (high color)'
  for component in ('colors','fonts','metrics','icons','pointers','sounds','wallpaper'):
   for name,provider in c.providers.items():provider.restore(base[name])
   pump(.08)
   select(w,w.names.index(target))
   for item in COMPONENTS:
    if (item in c.pending.components)!=(item==component):hit(w,'component',item)
   before_live=before_effects(shell,c)
   with patch.object(c.providers[component],'apply',return_value=None):hit(w,'apply')
   after_snapshot=c.capture_current();mutable={component}|({'fonts'}if component=='metrics'else set());legacy_checks=c.component_matches(c.themes[target],(component,),c.providers);legacy_pass=(c.applied.name==target and all(after_snapshot[k]==before_live['current'][k]for k in set(c.providers)-mutable)and all(legacy_checks.values()))
   caught=None
   try:assert_selected(shell,c,c.themes[target],(component,),before_live,pump=pump)
   except AssertionError as error:caught=str(error)
   assert caught,(component,'NOOP WAS NOT CAUGHT')
   # Contrast with actual positive Apply through the same physical control.
   hit(w,'apply');positive=assert_selected(shell,c,c.themes[target],(component,),before_live,pump=pump)
   # A no-op is valid when the actual target is already current.
   same_before=before_effects(shell,c)
   with patch.object(c.providers[component],'apply',return_value=None):hit(w,'apply')
   same=assert_selected(shell,c,c.themes[target],(component,),same_before,pump=pump)
   assert same[component]['target_changed']is False,(component,'genuine unchanged target not distinguished')
   scenarios.append({'component':component,'noop_detected':caught,'legacy_effect_oracle_passed_noop':legacy_pass,'legacy_checked_keys':list(legacy_checks),'genuine_unchanged_target_allowed':True,'positive':positive});save(out/'mutations.json',scenarios);print(scenarios[-1],flush=True)
  # Producer-only icon mutation: correct metadata must not mask stale surfaces.
  for name,provider in c.providers.items():provider.restore(base[name])
  pump(.08);select(w,w.names.index(target))
  for item in COMPONENTS:
   if (item in c.pending.components)!=(item=='icons'):hit(w,'component',item)
  before_live=before_effects(shell,c)
  def producer_only(value):
   shell.theme_icon_values=deepcopy(value);c.providers['icons'].path.write_text(json.dumps({'version':1,'icons':value}))
  with patch.object(c.providers['icons'],'apply',side_effect=producer_only):hit(w,'apply')
  caught=None
  try:assert_selected(shell,c,c.themes[target],('icons',),before_live,pump=pump)
  except AssertionError as error:caught=str(error)
  assert caught and 'surface'in caught,caught
  save(out/'producer-only-icon.json',{'detected':caught})
  save(out/'result.json',{'noop_mutations_caught':len(scenarios),'producer_only_icon_caught':True,'scope':'Actual seven component providers/physicalApply; saver ownership+idle environment stubbed, no screensaver acceptance; test faults, not native acceptance'})
  w.destroy();pump();shell.destroy();pump()
  modules={name:str(Path(m.__file__).resolve()) for name,m in sys.modules.items() if name.startswith('win95lx') and getattr(m,'__file__',None)}
  assert all(Path(p).is_relative_to(a.source) for p in modules.values())

 finally:
  f(x,'XCloseDisplay',I,D)(display)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for key in ('source','assets','output'):parser.add_argument('--'+key,required=True,type=Path)
 parser.add_argument('--size',choices=('800x600','1280x720'),required=True)
 parser.add_argument('--source-manifest',type=Path);parser.add_argument('--asset-manifest',type=Path);
 parser.add_argument('--child',action='store_true');parser.add_argument('--display-pid',type=int)
 a=parser.parse_args()
 a.source=a.source.resolve();a.assets=a.assets.resolve();a.output=a.output.resolve()
 assert __debug__ and sys.dont_write_bytecode
 if a.child:return check(a)
 assert not a.output.is_relative_to(a.source)and not a.output.is_relative_to(a.assets)
 a.output.mkdir()
 prefix=a.output.with_name('absent-'+uuid.uuid4().hex)
 os.environ.update(PYTHONPYCACHEPREFIX=str(prefix),PYTHONDONTWRITEBYTECODE='1')
 sys.pycache_prefix=str(prefix)
 def validate():
  result={}
  for key,path in [('source',a.source),('assets',a.assets)]:
   manifest=(a.source_manifest if key=='source'else a.asset_manifest) or path.parent/(key+'-manifest.json')
   assert inventory(path)==json.loads(manifest.read_bytes())
   result[key]=sha(manifest)
  return result
 before=validate();driver_before=sha(Path(__file__));helper_before=sha(HERE/'theme_selected_effects.py')
 try:owned_x11.run(__file__,sys.argv[1:],size=a.size,timeout=480)
 finally:
  after=validate()
  assert before==after and not prefix.exists()
  assert driver_before==sha(Path(__file__)) and helper_before==sha(HERE/'theme_selected_effects.py')
  save(a.output/'inputs.json',dict(before=before,after=after,driver=driver_before,selected_helper=helper_before))
if __name__=='__main__':main()

"""Real eight-provider Themes30 guest workflows; missing screensaver refuses acceptance."""
from pathlib import Path
import os,sys,subprocess,ctypes as C,json,threading,time,traceback,select,hashlib,argparse,uuid
from types import SimpleNamespace as NS
HERE=Path(__file__).resolve().parent;ROOT=next((p for p in HERE.parents if (p/'WIN95LX_PLAN.md').exists()),HERE)
sys.path[:0]=[str(HERE),str(ROOT/'dev'),str(ROOT/'tools')]
import owned_x11
from candidate_scope import inventory
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,v):path.write_text(json.dumps(v,indent=2)+'\n')
def check(a):
 out=a.output
 assert os.getuid()==os.geteuid()!=0,'Run the guest fixture as the normal nonadmin desktop user.'
 if a.expected_uid is not None:assert os.getuid()==a.expected_uid,(os.getuid(),a.expected_uid)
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
 from win95lx.apps.desktop_themes import controller_for
 from win95lx.apps.theme_dialogs import ThemeFileDialog,ThemeQuestion
 from win95lx.control_panel.theme_appearance import appearance
 from win95lx.control_panel.theme_preferences import COMPONENTS
 from win95lx.apps import dialogs
 from unittest.mock import patch
 import errno
 from theme_selected_effects import before_effects,assert_selected
 shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.24)
 host=hostmod.host_for(shell);layer=shell.taskbar_layer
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
 w,c=mainwindow()
 if 'screensaver'not in c.providers:
  missing={'status':'screensaver_provider_absent','uid':os.getuid(),'euid':os.geteuid(),'valid_customization_scenarios':0,'all_eight_qualified':False,'providers':list(c.providers),'reason':host.error or 'Wine/catalog/runtime availability prerequisites not satisfied','scope':'No fake provider installed; no matrix Apply attempted.'}
  save(out/'capabilities.json',missing);save(out/'result.json',missing);w.destroy();pump();shell.destroy();pump();return 77
 wait(lambda:host.ownership.state.ready,'real screensaver ownership ready',seconds=30)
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
  assert set(c.providers)>=set(COMPONENTS),'All eight REAL guest providers required'
  save(out/'capabilities.json',{'status':'all_eight_present','providers':list(c.providers),'all_eight_present':True,'screensaver_host_type':type(host).__module__+'.'+type(host).__name__,'ownership_type':type(host.ownership).__module__+'.'+type(host.ownership).__name__,'idle_type':type(host.idle).__module__+'.'+type(host.idle).__name__})
  scenarios=[]
  for theme_name in themes:
   for wanted in masks:
    number=len(scenarios)+1
    select(w,w.names.index(theme_name))
    saver_id=c.themes[theme_name].get('screensaver',{}).get('saver','')
    if saver_id:
     def prepared():
      assert not host.error,host.error
      return host.runtime.ready(saver_id)and not host.busy
     wait(prepared,'actual selected screensaver preparation '+saver_id,seconds=180)
    for component in COMPONENTS:
     if (component in c.pending.components)!=(component in wanted):hit(w,'component',component)
    assert set(c.pending.components)==set(wanted)
    before=deepcopy(c.capture_current());before_live=before_effects(shell,c)
    start=time.perf_counter();hit(w,'apply');elapsed=(time.perf_counter()-start)*1000
    assert c.applied is not None and c.applied.name==theme_name and set(c.applied.components)==set(wanted)
    after=deepcopy(c.capture_current())
    mutable=set(wanted)|({'fonts'} if 'metrics' in wanted else set())
    for component in set(available)-mutable:assert after[component]==before[component],(number,'unselected changed',component)
    checks=c.component_matches(c.themes[theme_name],wanted,c.providers)
    for component,value in checks.items():assert value,(number,'component mismatch',component)
    effects=assert_selected(shell,c,c.themes[theme_name],wanted,before_live,pump=pump)
    capture(w,'case-%02d-applied'%number)
    # Save As exports actual Current, not the pending preset's unselected values.
    select(w,0);assert c.pending is None
    name='W95UATCase%02d'%number
    modal(w,ThemeFileDialog,lambda:hit(w,'save'),lambda d:(type_qa(d),key('Return')))
    saved=c.store.directory/(name+'.theme');assert saved.is_file()
    saved_name,saved_value=decode_theme(saved.read_bytes())
    assert saved_name==name and saved_value==after,(number,'save round trip')
    digest=sha(saved);payload_digest=hashlib.sha256(json.dumps(saved_value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    # Real Other workflow must reopen these exact mixed values.
    select(w,0)
    def typed(d):type_qa(d);key('Return')
    open_other(typed)
    assert c.pending.name==name and c.themes[name]==after and sha(saved)==digest
    modal(w,ThemeQuestion,lambda:hit(w,'delete'),lambda d:key('y'))
    assert not saved.exists() and c.capture_current()==after
    # Abandon a different preset and confirm no desktop or file write.
    select(w,w.names.index(themes[(themes.index(theme_name)+1)%len(themes)]))
    hit(w,'cancel');assert not w.get_visible();pump()
    w,c=mainwindow();assert c.pending is None and c.capture_current()==after
    row={'case':number,'theme':theme_name,'components':list(wanted),'apply_ms':elapsed,'selected_effects':effects,'saved_sha256':digest,'actual_payload_sha256':payload_digest,'saved_export_matches_actual_current':True,'other_reopened':True,'owned_delete_preserved_desktop':True,'cancel_and_reopen_preserved':True}
    scenarios.append(row);save(out/'scenarios.json',scenarios);print(row,flush=True)
  assert len(scenarios)==30 and len({(r['theme'],tuple(r['components'])) for r in scenarios})==30
  w.destroy();pump();shell.destroy();pump();wait(lambda:host.runtime._closed and host.idle_runtime._closed and host.ownership.closed,'real runtime teardown',seconds=30)
  modules={name:str(Path(m.__file__).resolve()) for name,m in sys.modules.items() if name.startswith('win95lx') and getattr(m,'__file__',None)}
  assert all(Path(p).is_relative_to(a.source) for p in modules.values())
  save(out/'result.json',{'uid':os.getuid(),'euid':os.geteuid(),'valid_customization_scenarios':30,'unique_actual_payloads':len({r['actual_payload_sha256']for r in scenarios}),'providers':list(available),'all_eight_present':True,'screensaver_selected_cases':sum('screensaver'in r['selected_effects']for r in scenarios),'screensaver_runtime_gate':'Real catalog/prefix/config/idle routing observed; original program rendering remains separate per-program Wine gate','modules':modules,'scope':'Actual isolated X11 provider effects and physical applet file workflows; no whole-app native pixel or hardware acceptance.'})
 finally:
  f(x,'XCloseDisplay',I,D)(display)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for key in ('source','assets','output'):parser.add_argument('--'+key,required=True,type=Path)
 parser.add_argument('--size',choices=('800x600','1280x720'),required=True)
 parser.add_argument('--expected-uid',type=int);parser.add_argument('--source-manifest',type=Path);parser.add_argument('--asset-manifest',type=Path);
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
 try:owned_x11.run(__file__,sys.argv[1:],size=a.size,timeout=1800)
 except subprocess.CalledProcessError as error:
  if error.returncode==77:return 77
  raise
 finally:
  after=validate()
  assert before==after and not prefix.exists()
  assert driver_before==sha(Path(__file__)) and helper_before==sha(HERE/'theme_selected_effects.py')
  save(a.output/'inputs.json',dict(before=before,after=after,driver=driver_before,selected_helper=helper_before))
if __name__=='__main__':raise SystemExit(main()or 0)

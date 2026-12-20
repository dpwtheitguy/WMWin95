"""Six partial-theme imports with real provider effects, Cancel and rollback/retry.

The selection-file write failure is injected after the provider changes; this
checks recovery, not a real full-disk reproduction or native error pixel match.
"""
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

 from copy import deepcopy
 from win95lx.control_panel.theme_import import CURSORS
 import re
 assert {'pointers','sounds','wallpaper'}<=set(c.providers)
 c.store.directory.mkdir(parents=True,exist_ok=True)
 original='[Control Panel\\Desktop]\nWallpaper=\nTileWallpaper=0\nPattern=(None)\n[Control Panel\\Cursors]\n'+''.join(k+'=\n'for k in CURSORS)+'[AppEvents\\Schemes\\Apps\\.Default\\SystemStart\\.Current]\nDefaultValue=\n'
 parts=re.split(r'(?m)(?=^\[)',original)
 fixtures={'NoCursor':''.join(p for p in parts if not p.startswith('[Control Panel\\Cursors]')),'NoSound':''.join(p for p in parts if not p.startswith('[AppEvents\\'))}
 fixtures.update({'EmptyCursor':original.replace(''.join(k+'=\n'for k in CURSORS),''), 'MissingArrow':original.replace('arrow=\n','',1), 'PartialSound':original, 'NoDesktop':''.join(p for p in parts if not p.startswith('[Control Panel\\Desktop]'))})
 from theme_fixture_media import cur,wav,bmp
 (c.store.directory/'help.cur').write_bytes(cur());(c.store.directory/'start.wav').write_bytes(wav());(c.store.directory/'prior.bmp').write_bytes(bmp())
 fixtures['MissingArrow']=fixtures['MissingArrow'].replace('help=\n','help=%ThemeDir%help.cur\n')
 fixtures['PartialSound']=fixtures['PartialSound'].replace('DefaultValue=\n','DefaultValue=%ThemeDir%start.wav\n')
 fixtures['Baseline']=original.replace('Wallpaper=\n','Wallpaper=%ThemeDir%prior.bmp\n').replace('Pattern=(None)','Pattern=3 3 3 3 3 3 3 3')
 for n,text in fixtures.items():(c.store.directory/(n+'.theme')).write_text(text)
 files={n:sha(c.store.directory/(n+'.theme'))for n in fixtures}
 def effects(shell,c,target,selected,before,pump=None):
  if selected!={'wallpaper'}:return assert_selected(shell,c,target,selected,before,pump=pump)
  provider=c.providers['wallpaper'];expected=provider._definition(target['wallpaper']);actual=c.capture_current()['wallpaper']
  assert actual==expected and list(shell.wallpaper.pattern_rows)==expected['pattern_rows']
  saved=json.loads(provider.wallpaper.path.read_text());assert saved['pattern_rows']==expected['pattern_rows'] and saved['pattern']==expected['pattern']
  assert bool(provider._actual_file())==bool(expected['file'])
  if expected['file']:assert shell.wallpaper_images.get(shell.wallpaper.name) is not None
  else:assert shell.wallpaper.name=='(None)' and not provider.descriptor_path.exists()
  return {'wallpaper':{'target_changed':actual!=before['current']['wallpaper'],'live_and_durable_pattern':True,'actual_image_presence':bool(expected['file'])}}
 def subset(wanted):
  for comp in COMPONENTS:
   if (comp in c.pending.components)!=(comp in wanted):hit(w,'component',comp)
  assert set(c.pending.components)==set(wanted)
 def imported(n):
  def entered(d):
   nonlocal name
   name=n;chord('a','Control_L');type_qa(d);key('Return')
  modal(w,ThemeFileDialog,lambda:select(w,len(w.names)-1),entered)
  assert c.pending.name==n,(c.pending,n)
 def baseline(comp):
  select(w,w.names.index(theme));subset({'pointers','sounds'})
  before=before_effects(shell,c);hit(w,'apply');pump(.12)
  checks=assert_selected(shell,c,c.themes[theme],{'pointers','sounds'},before,pump=pump)
  if comp=='wallpaper':
   imported('Baseline');subset({'wallpaper'});hit(w,'apply');pump(.12)
   assert list(shell.wallpaper.pattern_rows)==[3]*8 and c.capture_current()['wallpaper']['file']
 try:
  scenarios=[]
  for n,comp in [('NoCursor','pointers'),('NoSound','sounds'),('EmptyCursor','pointers'),('MissingArrow','pointers'),('PartialSound','sounds'),('NoDesktop','wallpaper')]:
   baseline(comp);prior=deepcopy(c.capture_current());imported(n);subset({comp});capture(w,n+'-pending')
   assert c.capture_current()==prior
   hit(w,'cancel');assert not w.get_visible();w,c=mainwindow();assert c.capture_current()==prior
   imported(n);subset({comp});target=deepcopy(c.themes[n]);before=before_effects(shell,c)
   provider=c.providers[comp];saved_path=provider.path if hasattr(provider,'path')else provider.wallpaper.path if comp=='wallpaper'else provider.controller.path;saved_before=saved_path.read_bytes();observed=[]
   def fail_after_provider(selection):
    assert c.capture_current()[comp]==target[comp],(n,'provider did not change before write failure')
    observed.append(True)
    raise OSError(errno.ENOSPC,'controlled selection write failure')
   with patch.object(c,'_save_selection',side_effect=fail_after_provider):
    modal(w,Gtk.Dialog,lambda:hit(w,'apply'),lambda d:key('Return'))
   assert observed and c.capture_current()==prior and saved_path.read_bytes()==saved_before
   rollback_checks=effects(shell,c,prior,{comp},before,pump=pump)
   assert c.pending.name==n and set(c.pending.components)=={comp}
   hit(w,'apply');pump(.12)
   if comp=='wallpaper':
    assert c.capture_current()[comp]==target[comp] and shell.wallpaper.name=='(None)' and list(shell.wallpaper.pattern_rows)==[0]*8
    assert not provider.descriptor_path.exists()
    checks={comp:{'target_changed':True,'actual_no_image':True,'actual_pattern_rows_cleared':True}}
   else:checks=assert_selected(shell,c,target,{comp},before,pump=pump)
   assert checks[comp]['target_changed']
   after=deepcopy(c.capture_current())
   for other in set(c.providers)-{comp}:assert after[other]==prior[other],(n,other)
   capture(w,n+'-applied');hit(w,'cancel');w,c=mainwindow();assert c.capture_current()==after
   assert all(sha(c.store.directory/(f+'.theme'))==v for f,v in files.items())
   scenarios.append(dict(name=n,component=comp,cancel_unchanged=True,failed_write_after_actual_provider_effect=True,rollback_actual=rollback_checks,retry_succeeded=True,apply_actual=checks,persisted_after_reopen=True,unselected_components_preserved=True))
  save(out/'result.json',dict(scenarios=scenarios,providers=list(c.providers),saver_simulated=False,scope='Six original-format omission/partial files through physical Other/Apply/Cancel/reopen, real pointer+sound providers. No native full-window or audio-playback claim.'))
  w.destroy();pump();shell.destroy();pump()
  modules={n:str(Path(m.__file__).resolve())for n,m in sys.modules.items()if n.startswith('win95lx')and getattr(m,'__file__',None)}
  assert all(Path(p).is_relative_to(a.source)for p in modules.values());save(out/'modules.json',modules)
 finally:f(x,'XCloseDisplay',I,D)(display)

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
 try:owned_x11.run(__file__,sys.argv[1:],size=a.size,timeout=180)
 except subprocess.CalledProcessError as error:
  if error.returncode==77:return 77
  raise
 finally:
  after=validate()
  assert before==after and not prefix.exists()
  assert driver_before==sha(Path(__file__)) and helper_before==sha(HERE/'theme_selected_effects.py')
  save(a.output/'inputs.json',dict(before=before,after=after,driver=driver_before,selected_helper=helper_before))
if __name__=='__main__':raise SystemExit(main()or 0)

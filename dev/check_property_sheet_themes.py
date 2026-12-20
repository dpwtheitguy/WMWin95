"""Owned-X11 property-sheet color regression; never installs/removes packages.

An empty read-only catalogue isolates rendering from package-service identity.
Controlled ThemeController color Apply is not a physical-input workflow claim.
"""
from pathlib import Path
import argparse,hashlib,json,os,sys,time,subprocess,traceback,uuid,ctypes as C
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'tools')]
import owned_x11
from candidate_scope import inventory

def check(a):
 assert os.getuid()==os.geteuid()==1001
 assert owned_x11.owns_display(os.environ['DISPLAY'],a.display_pid)
 sys.path.insert(0,str(a.source))
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GdkX11,GdkPixbuf
 from win95lx.shell.app import Shell
 from win95lx.apps.addremove import AddRemoveWindow
 from win95lx.apps.desktop_themes import controller_for
 from win95lx.control_panel.addremove_preferences import SetupBackend,Catalogue
 refs=json.loads((a.references/'references.json').read_text())
 for name,expected in refs['images'].items():assert hashlib.sha256((a.references/name).read_bytes()).hexdigest()==expected
 def fatal(*exc):traceback.print_exception(*exc);os._exit(90)
 sys.excepthook=fatal
 def pump(seconds=.08):
  end=time.monotonic()+seconds
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.002)
  Gdk.Display.get_default().sync()
 x=C.CDLL('libX11.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;display=x.XOpenDisplay(None);assert display
 x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)]
 shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump()
 controller=controller_for(shell);cases=[];window=None
 def pixels(pix):
  width,height=pix.get_width(),pix.get_height();channels=pix.get_n_channels();stride=pix.get_rowstride();raw=pix.get_pixels()
  return [tuple(raw[y*stride+xx*channels:y*stride+xx*channels+3])for y in range(height)for xx in range(width)]
 try:
  for profile in ('classic','ie4','plus'):
   shell.control_panel_profile=profile;window=AddRemoveWindow(shell,backend=SetupBackend(Catalogue(())));window.show_all();window.present();pump(.25)
   assert window._theme_frames is not None
   end=time.monotonic()+5
   while window.loading:
    assert time.monotonic()<end; pump()
   for vector in ('first','second'):
    name='QA '+profile+' '+vector;controller.themes[name]={'colors':refs['colors'][profile][vector]};controller.select(name,('colors',));controller.apply();pump()
    for tab in range(3):
     window.action(('tab',tab));window.present();pump(.12)
     focus=C.c_ulong();revert=C.c_int();x.XGetInputFocus(display,C.byref(focus),C.byref(revert));assert focus.value==window.get_window().get_xid()
     left,top=window.get_position();width,height=window.get_size();root=Gdk.get_default_root_window();full=Gdk.pixbuf_get_from_window(root,left,top,width,height);full.savev(str(a.output/f'{profile}-{vector}-{tab}.png'),'png',[],[])
     for region in refs['regions']:
      rx,ry,rw,rh=region['rect'];actual=Gdk.pixbuf_get_from_window(root,left+rx,top+ry+window.body_offset,rw,rh)
      file=a.references/f'{profile}-{vector}-{tab}-{region["name"]}.png';expected=GdkPixbuf.Pixbuf.new_from_file(str(file))
      expected_pixels=pixels(expected);actual_pixels=pixels(actual);different=sum(v!=q for v,q in zip(expected_pixels,actual_pixels));record=dict(profile=profile,vector=vector,tab=tab,region=region['name'],pixels=len(actual_pixels),different_pixels=different)
      cases.append(record);(a.output/'cases.json').write_text(json.dumps(cases,indent=2)+'\n');assert different==0,record
   window.destroy();window=None;pump()
  (a.output/'result.json').write_text(json.dumps(dict(passed=True,uid=os.getuid(),regions=cases,scope=__doc__),indent=2)+'\n')
 finally:
  if window is not None:window.destroy()
  shell.destroy();pump();x.XCloseDisplay.argtypes=[C.c_void_p];x.XCloseDisplay(display)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('source','assets','output','references'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--size',choices=('800x600','1280x720'),default='800x600');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
 for name in ('source','assets','output','references'):setattr(a,name,getattr(a,name).resolve())
 assert sys.dont_write_bytecode
 if a.child:return check(a)
 assert os.getuid()==os.geteuid()==1001
 a.output.mkdir();before={}
 for name in ('source','assets'):
  path=getattr(a,name);before[name]=inventory(path);assert before[name]==json.loads((path.parent/(name+'-manifest.json')).read_text())
 prefix=a.output.with_name('absent-'+uuid.uuid4().hex);os.environ.update(PYTHONPYCACHEPREFIX=str(prefix),PYTHONDONTWRITEBYTECODE='1');sys.pycache_prefix=str(prefix)
 try:owned_x11.run(__file__,sys.argv[1:],size=a.size,timeout=120)
 finally:
  assert not prefix.exists()and before=={name:inventory(getattr(a,name))for name in ('source','assets')}
  (a.output/'inputs.json').write_text(json.dumps({name:hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()for name,value in before.items()},indent=2)+'\n')
if __name__=='__main__':raise SystemExit(main()or 0)

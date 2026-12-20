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

def focused_rows(a,shell,controller,pump):
 from gi.repository import Gdk,GdkPixbuf
 from win95lx.apps.addremove import AddRemoveWindow
 from win95lx.control_panel.addremove_preferences import SetupBackend,Catalogue,Programme
 refs=json.loads((a.references/'focus.json').read_text());cases=[]
 xlib=C.CDLL('libX11.so.6');xt=C.CDLL('libXtst.so.6')
 xlib.XOpenDisplay.argtypes=[C.c_char_p];xlib.XOpenDisplay.restype=C.c_void_p;display=xlib.XOpenDisplay(None);assert display
 xlib.XFlush.argtypes=[C.c_void_p];xlib.XCloseDisplay.argtypes=[C.c_void_p]
 xlib.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)]
 xlib.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];xlib.XKeysymToKeycode.restype=C.c_uint
 xt.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong]
 xt.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 def key(*symbols):
  codes=[xlib.XKeysymToKeycode(display,symbol)for symbol in symbols];assert all(codes)
  for code in codes:xt.XTestFakeKeyEvent(display,code,1,0)
  for code in reversed(codes):xt.XTestFakeKeyEvent(display,code,0,0)
  xlib.XFlush(display);pump(.05)
 def pixels(image):
  raw=image.get_pixels();stride=image.get_rowstride();channels=image.get_n_channels()
  return [tuple(raw[y*stride+x*channels:y*stride+x*channels+3])for y in range(image.get_height())for x in range(image.get_width())]
 for row in refs['states']:
  expected=a.references/row['image'];assert hashlib.sha256(expected.read_bytes()).hexdigest()==row['sha256']
  shell.control_panel_profile=row['profile']
  programmes=tuple(Programme('native-'+str(i),'Microsoft Chat 2.0'if i==0 else 'Other native row '+str(i),(),True)for i in range(row['count']))
  window=AddRemoveWindow(shell,backend=SetupBackend(Catalogue((),programmes)));window.show_all();window.present();pump(.15)
  try:
   until=time.monotonic()+5
   while window.loading:assert time.monotonic()<until;pump()
   name='Focused native '+row['profile']+str(row['vector']);controller.themes[name]={'colors':row['colors']};controller.select(name,('colors',));controller.apply()
   window.present();pump(.1)
   assert window._list_focus is not None
   x,y=window.get_position();window.focus_action=('install',);window.selection=-1
   xt.XTestFakeMotionEvent(display,-1,x+35,y+230+window.body_offset,0)
   xt.XTestFakeButtonEvent(display,1,1,0);xt.XTestFakeButtonEvent(display,1,0,0);xlib.XFlush(display);pump(.08)
   expected_action=('select',0 if programmes else -1)
   assert window.focus_action==expected_action and window.selection==expected_action[1]
   # The empty list is a real keyboard stop, even without a selected item.
   assert expected_action in window.focus_order()
   key(0xff09);assert window.focus_action!=expected_action
   key(0xffe1,0xff09);assert window.focus_action==expected_action
   if len(programmes)>1:
    key(0xff54);assert window.selection==1
    key(0xff52);assert window.selection==0
   focus=C.c_ulong();revert=C.c_int();xlib.XGetInputFocus(display,C.byref(focus),C.byref(revert));assert focus.value==window.get_window().get_xid()
   xt.XTestFakeMotionEvent(display,-1,0,0,0);xlib.XFlush(display);pump(.03)
   x,y=window.get_position();full=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x,y,*window.physical_size)
   full.savev(str(a.output/(row['profile']+'-'+str(row['vector'])+'-full.png')),'png',[],[])
   rx,ry,rw,rh=row['rect'];actual=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x+rx,y+ry+window.body_offset,rw,rh)
   original=GdkPixbuf.Pixbuf.new_from_file(str(expected));different=sum(v!=w for v,w in zip(pixels(actual),pixels(original)))
   record=dict(profile=row['profile'],vector=row['vector'],pixels=rw*rh,different_pixels=different,selected_row=bool(programmes),input='XTest click; Tab/ShiftTab; Down/Up when populated; actual X11 focus readback',focus_xid=focus.value);cases.append(record)
   (a.output/'focus-cases.json').write_text(json.dumps(cases,indent=2)+'\n');assert different==0,record
  finally:window.destroy();pump(.01)
 xlib.XCloseDisplay(display)
 (a.output/'focus-result.json').write_text(json.dumps(dict(passed=True,cases=cases,scope='Actual original first program row or empty classic client; guest XTest pointer/arrow keys. No full-window/package/native input or viewer-zoom acceptance'),indent=2)+'\n')

def preset_matrix(a,shell,controller,pump):
 """Consumer propagation check, not native full-theme pixel acceptance."""
 import cairo
 from copy import deepcopy
 from unittest.mock import patch
 from gi.repository import Gdk
 from win95lx.apps.addremove import AddRemoveWindow
 from win95lx.control_panel.addremove_preferences import SetupBackend,Catalogue,Programme
 from win95lx.control_panel.theme_appearance import appearance
 names=tuple(controller.themes);assert len(names)==13,names
 components=('colors','fonts','metrics')
 original={key:provider.snapshot()for key,provider in controller.providers.items()if key in components}
 rows=tuple(Programme('fixture-'+str(i),'Rendering fixture '+str(i),(),True)for i in range(18))
 results=[];window=None
 def opened():
  value=AddRemoveWindow(shell,backend=SetupBackend(Catalogue((),rows)));value.show_all();value.present();pump(.1)
  until=time.monotonic()+5
  while value.loading:
   assert time.monotonic()<until;pump()
  assert not value.load_error,value.load_error
  return value
 def capture(value,name):
  value.present();pump(.04);x,y=value.get_position();w,h=value.get_size()
  assert (w,h)==value.physical_size
  image=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x,y,w,h)
  assert image is not None;image.savev(str(a.output/(name+'.png')),'png',[],[])
 def retained(value):
  return (deepcopy(value.controller.pending),deepcopy(value.controller.applied),value.selection,value.scroll,value.focus_action)
 try:
  for profile in ('classic','ie4','plus'):
   shell.control_panel_profile=profile;window=opened()
   for index,name in enumerate((None,*names)):
    window.action(('tab',0));window.selection=8;window.scroll=3;window.focus_action=('select',8)
    before=retained(window);start=time.monotonic()
    if name is None:
     for key in components:controller.providers[key].restore(original[key])
    else:
     controller.select(name,tuple(key for key in components if key in controller.themes[name]));controller.apply()
    apply_seconds=time.monotonic()-start;pump(.03);assert retained(window)==before
    label=profile+'-'+str(index)
    for tab in range(3):
     window.action(('tab',tab));capture(window,label+'-live-'+str(tab))
    # Warm paints must consume already prepared frames. No file/font/art reads
    # or frame preparation may be deferred into these callbacks.
    surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,*window.physical_size)
    start=time.perf_counter()
    with patch.object(Path,'read_bytes',side_effect=AssertionError('warm paint read')),patch.object(Path,'read_text',side_effect=AssertionError('warm paint text read')),patch.object(window._theme_frames,'build',side_effect=AssertionError('warm frame preparation')):
     for unused in range(10):window._appearance_draw(window.area,cairo.Context(surface))
    paint_average=(time.perf_counter()-start)/10
    fresh=opened()
    try:
     assert fresh._theme_frames is not None
     assert len(fresh._theme_frames.current)==3
     capture(fresh,label+'-fresh')
    finally:fresh.destroy();pump(.01)
    window.destroy();pump(.01);window=opened();capture(window,label+'-reopened')
    results.append(dict(profile=profile,theme=name or 'Initial session settings',apply_seconds=apply_seconds,warm_paint_average_seconds=paint_average,size=list(window.physical_size),focus_operation=('prepared-dotted'if profile=='plus'else 'prepared-solid')if window._list_focus is not None else 'legacy-unqualified',colors=deepcopy(appearance.values['colors']),scope='Controlled provider Apply; live/fresh/reopen rendering and state preservation, not native whole-window or physical input acceptance'))
    (a.output/'matrix-cases.json').write_text(json.dumps(results,indent=2)+'\n')
  (a.output/'matrix-result.json').write_text(json.dumps(dict(passed=True,cases=results,preset_names=names,scope='All13 catalog presets plus initial settings per prepared consumer profile; no native preset screenshot acceptance or package operations'),indent=2)+'\n')
 finally:
  if window is not None:window.destroy();pump(.01)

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
  if a.focused_rows:
   focused_rows(a,shell,controller,pump)
   return
  if a.presets:
   preset_matrix(a,shell,controller,pump)
   return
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
 p.add_argument('--size',choices=('800x600','1280x720'),default='800x600');p.add_argument('--presets',action='store_true');p.add_argument('--focused-rows',action='store_true');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
 for name in ('source','assets','output','references'):setattr(a,name,getattr(a,name).resolve())
 assert sys.dont_write_bytecode
 if a.child:return check(a)
 assert os.getuid()==os.geteuid()==1001
 a.output.mkdir();before={}
 for name in ('source','assets'):
  path=getattr(a,name);before[name]=inventory(path);assert before[name]==json.loads((path.parent/(name+'-manifest.json')).read_text())
 prefix=a.output.with_name('absent-'+uuid.uuid4().hex);os.environ.update(PYTHONPYCACHEPREFIX=str(prefix),PYTHONDONTWRITEBYTECODE='1');sys.pycache_prefix=str(prefix)
 try:owned_x11.run(__file__,sys.argv[1:],size=a.size,timeout=300 if a.presets else 120)
 finally:
  assert not prefix.exists()and before=={name:inventory(getattr(a,name))for name in ('source','assets')}
  (a.output/'inputs.json').write_text(json.dumps({name:hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()for name,value in before.items()},indent=2)+'\n')
if __name__=='__main__':raise SystemExit(main()or 0)

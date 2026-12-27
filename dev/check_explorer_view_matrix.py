"""Owned-display callback: physical Explorer View commands and cached XDG launch.

Used by the frozen guest supervisor. A virtual-resolution/input gate, not a
claim of full-window native or physical-monitor pixel parity.
"""
from pathlib import Path
import sys,time,json,ctypes,ctypes.util
from unittest.mock import patch

def run(a):
 sys.path.insert(0,str(a.source));import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk
 from win95lx.shell.app import Shell
 from win95lx.shell.namespace_state import entries
 config=Path.home()/'.config/win95lx';config.mkdir(parents=True,exist_ok=True);(config/'desktop-enhancements.json').write_text('{"schema":1,"ie4":false,"plus":false}')
 x=ctypes.CDLL(ctypes.util.find_library('X11'));t=ctypes.CDLL(ctypes.util.find_library('Xtst'));x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;display=x.XOpenDisplay(None);assert display
 x.XFlush.argtypes=[ctypes.c_void_p];x.XCloseDisplay.argtypes=[ctypes.c_void_p];t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 x.XStringToKeysym.argtypes=[ctypes.c_char_p];x.XStringToKeysym.restype=ctypes.c_ulong;x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XKeysymToKeycode.restype=ctypes.c_ubyte;t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 def pump(delay=.03):
  end=time.monotonic()+delay
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.001)
  Gdk.Display.get_default().sync()
 def key(*names):
  codes=[x.XKeysymToKeycode(display,x.XStringToKeysym(n.encode()))for n in names]
  for code in codes:t.XTestFakeKeyEvent(display,code,1,0)
  for code in reversed(codes):t.XTestFakeKeyEvent(display,code,0,0)
  x.XFlush(display);pump()
 def click(action):
  shell.area.queue_draw();pump();h=next(h for h in reversed(shell.hits)if h[4]==action);xx,yy,w,hg=h[:4];t.XTestFakeMotionEvent(display,-1,int(xx+w/2),int(yy+hg/2),0);t.XTestFakeButtonEvent(display,1,1,0);x.XFlush(display);pump();t.XTestFakeButtonEvent(display,1,0,0);x.XFlush(display);pump()
 def view(win,mode):
  head=next(h[4]for h in shell.hits if h[4][:3]==('window-menu',win,'View'));click(head);click(('namespace-view',win,mode))
 def snap(name,win):
  # Window crop bounds memory even at8K; raw display size is recorded separately.
  pump();root=Gdk.get_default_root_window();pb=Gdk.pixbuf_get_from_window(root,win.x,win.y,min(win.width,root.get_width()-win.x),min(win.height,root.get_height()-win.y));assert pb;pb.savev(str(a.output/(name+'.png')),'png',[],[])
 rows=[]
 def check(name,ok,**detail):
  rows.append(dict(name=name,passed=bool(ok),**detail));(a.output/'progress.json').write_text(json.dumps(rows,indent=2));assert ok,(name,detail)
 with patch('win95lx.shell.app.is_development_guest',return_value=False):shell=Shell(a.assets)
 shell.disconnect_by_func(Gtk.main_quit);shell.show_all();shell.present();pump(.1)
 try:
  sw,sh=map(int,a.size.split('x'));root=Gdk.get_default_root_window();check('actual-resolution',(root.get_width(),root.get_height())==(sw,sh));folder=shell._drive.view.root;assert folder.is_relative_to(Path.home());(folder/'Destination').mkdir(exist_ok=True)
  for i in range(70):(folder/f'File{i:03}.txt').write_text('fixture '+str(i))
  for kind in ('control','computer','drive'):
   shell.open(kind);win=shell.state.active;win.x=win.y=20;win.width=min(700,sw-40);win.height=min(500,sh-70);shell.present();shell.area.queue_draw();pump()
   for mode in ('large','small','list','details'):
    view(win,mode);check(kind+'-'+mode+'-selected',win.namespace_view==mode);check(kind+'-'+mode+'-all-items',len(win.namespace_layout.positions)==len(entries(shell,win)))
    if mode=='details':
     check(kind+'-header-client-edge',win.namespace_viewport[:2]==(26,64),origin=win.namespace_viewport[:2]);before=win.namespace_scroll;view(win,mode);check(kind+'-radio-reselect',win.namespace_scroll==before)
    key('End');labels=[r[1]for r in entries(shell,win)];check(kind+'-'+mode+'-keyboard-last',not labels or (shell.browser_for(win).anchor if kind=='drive'else win.focus_item)==labels[-1])
    snap(kind+'-'+mode,win)
    win.width=220;win.height=180;win.namespace_scroll=(0,0);shell.area.queue_draw();pump();key('End');layout=win.namespace_layout
    if labels:
     xx,yy=layout.positions[-1];sx,sy=win.namespace_scroll;check(kind+'-'+mode+'-narrow-reveal',0<=xx-sx<layout.viewport[0]and layout.header<=yy-sy<layout.viewport[1])
    win.width=min(700,sw-40);win.height=min(500,sh-70);shell.area.queue_draw();pump()
   view(win,'large')
   def auto():
    head=next(h[4]for h in shell.hits if h[4][:3]==('window-menu',win,'View'));click(head);click(('namespace-auto',win))
   if not win.namespace_auto:auto()
   grid=win.namespace_positions;auto();check(kind+'-auto-off-preserves-grid',not win.namespace_auto and win.namespace_positions==grid)
   if grid:
    from win95lx.shell.file_view import storage_key
    rootkey=storage_key(shell.browser_for(win))if kind=='drive'else'namespace:'+kind
    first=entries(shell,win)[0][1];shell.shortcut_icons.move(rootkey+':large',first,(grid[0][0]+7,grid[0][1]+9));win.namespace_positions=();shell.area.queue_draw();pump()
   auto();check(kind+'-auto-on-reflows',win.namespace_auto and win.namespace_positions==grid);auto();check(kind+'-auto-off-no-old-position-jump',not win.namespace_auto and win.namespace_positions==grid)
   view(win,'details')
   if kind=='computer':check('computer-real-details-columns',[c[0]for c in win.namespace_columns]==['Name','Type','Total Size','Free Space'])
   if kind=='drive':
    (folder/'Refresh.txt').write_text('new file');key('F5');check('file-refresh-adds-file','Refresh.txt'in dict(shell.browser_for(win).entries));(folder/'Refresh.txt').unlink();key('F5');check('file-refresh-removes-file','Refresh.txt'not in dict(shell.browser_for(win).entries))
   else:
    before=win.namespace_view;key('F5');check(kind+'-refresh-preserves-view',win.namespace_view==before)
  from pixels import read
  from compare import crop,compare_images
  reference=Path(__file__).parent/'native-classic-details.png'
  if reference.is_file():
   frame=a.output/'control-details.png';ref=read(reference);actual=read(frame)
   for label,rr,ar in (('headers',(94,132,320,17),(6,44,320,17)),('date-name',(94,183,120,17),(6,95,120,17)),('display-name',(94,200,120,17),(6,112,120,17)),('fonts-name',(94,217,120,17),(6,129,120,17))):
    report,_=compare_images(crop(ref,rr),crop(actual,ar),[]);check('native-'+label,report['passed'],different_pixels=report['differing_pixels'])
   import hashlib
   (a.output/'reference.json').write_text(json.dumps(dict(sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),profile='prepared classic OSR2.5; stock8bit reference named regions only',actual_size=a.size)))
  apps=shell.installed_apps;fixture=next((ident for ident,r in apps.applications.items()if r.name=='Setup Regression Fixture'),None);check('xdg-fixture-imported',bool(fixture))
  check('xdg-accessories-placement',any(row[2]==('installed-application',fixture)for row in shell.shortcut_folders.entries('accessories')))
  shell.action(('installed-application',fixture));pump(.1);check('xdg-launch-effect',(Path.home()/'.cache/win95lx-setup-fixture/launched').read_text()=='launched\n')
  (a.output/'result.json').write_text(json.dumps(dict(passed=all(r['passed']for r in rows),size=a.size,rows=rows,scope=__doc__),indent=2))
 finally:shell.destroy();pump();x.XCloseDisplay(display)

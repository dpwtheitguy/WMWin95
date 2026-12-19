"""Real Add Fonts input, local media and isolated Fontconfig installation."""
from pathlib import Path
import argparse,sys,json,ctypes as C,time,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import owns_display,run
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,default=ROOT/'private/shell-assets');p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--size',default='800x600');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if not a.child:
 a.output.mkdir(exist_ok=False);run(__file__,sys.argv[1:],a.size,timeout=165);raise SystemExit
assert owns_display(os.environ['DISPLAY'],a.display_pid)
sys.path.insert(0,str(a.src.resolve()))
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps import fonts,add_fonts
from win95lx.control_panel import font_catalog,font_sources
from win95lx.control_panel.font_sources import Drive
from gi.repository import GLib
import shutil,subprocess
from candidate_scope import inventory
before=inventory(a.src)
assert all(Path(m.__file__).resolve().is_relative_to(a.src.resolve()) for m in (fonts,add_fonts,font_catalog,font_sources))
home=Path.home()
assert 'win95lx-owned-x11-' in str(home)
root=home/'.local/share/fonts/Win95LX'
config=home/'isolated-font.conf'
config.write_text(f'<fontconfig><dir>{root}</dir><cachedir>{home}/cache</cachedir></fontconfig>')
os.environ['FONTCONFIG_FILE']=str(config)
catalog=font_catalog.FontCatalog();catalog.scanner.refresh()
assets=a.assets
shell=Shell(assets);shell.disconnect_by_func(Gtk.main_quit)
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
proof=dict(size=a.size,source=str(a.src.resolve()),modules={k:before[k] for k in before if k.endswith(('font_catalog.py','font_sources.py','add_fonts.py','/fonts.py'))},checks=[],frames=[])
def checkpoint(text):
 proof['checks'].append(text);print(text,flush=True)
 (a.output/'report.json').write_text(json.dumps(proof,indent=2)+'\n')
def until(fn):
 end=time.monotonic()+4
 while not fn() and time.monotonic()<end:wait(.02)
 assert fn(),repr(fn)
def snap(name):
 wait(.05)
 x0,y0=win.get_position()
 out=a.output/(name+'.png')
 Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),x0,y0,402,314).savev(str(out),'png',[],[])
 proof['frames'].append([name,win.focus,sorted(win.selection),win.copy,win.drive,hashlib.sha256(out.read_bytes()).hexdigest()])
def click(xpos,ypos,modifier=None,n=1):
 ax,ay=win.get_position();at(ax+xpos,ay+ypos,.025)
 if modifier:fakekey(d,getkey(d,Gdk.keyval_from_name(modifier)),1,0)
 for q in range(n):
  button(d,1,1,0);button(d,1,0,0);wait(.045)
 if modifier:fakekey(d,getkey(d,Gdk.keyval_from_name(modifier)),0,0)
 wait(.09)
def ready():
 until(lambda:win.pending is None and win.listing)
def open_dialog():
 global win
 owner.present();owner.get_window().focus(Gdk.CURRENT_TIME);wait()
 chord('Alt_L+f');assert owner.menu_popup
 key('i');until(lambda:owner.add_fonts)
 win=owner.add_fonts;ready();assert win.focus=='ok'
 assert win.get_size()==(402,314) and win.get_modal()
def fc():
 return set(subprocess.check_output(['fc-list','--format','%{file}\n'],text=True).splitlines())
c=home/'c';windows=c/'windows';media=home/'a';cd=home/'d'
for path in (c,windows,media,cd):path.mkdir()
for label in ('command','config','Cookies','cursors','desktop','fonts','help','History','java','media','options','SendTo','Start Menu','system','temp','Temporary Internet Files','wangsamp'):(windows/label).mkdir()
for name,target in [('fonts-source-arial.ttf','ARIAL.TTF'),('fonts-source-arial-bold.ttf','ARIALBD.TTF'),('fonts-preview-serif.ttf','SERIF.TTF')]:
 shutil.copyfile(assets/name,media/target)
drives=(Drive('a',media,'floppy'),Drive('c',c),Drive('d',cd,'cd'))
owner=fonts.FontsWindow(shell,catalog);owner.show_all();wait()
assert not fc()
library=(assets/'font-library').resolve()
def library_faces(faces):
 return sorted((str(face.path.relative_to(library)),face.index,face.family,face.style,face.format,face.version)
               for face in faces if face.path.is_relative_to(library))
initial=library_faces(owner.faces)
assert initial and len({Path(row[0]).parts[0] for row in initial})>1
proof['session_fonts']=[]
def check_session(stage):
 current=library_faces(owner.faces)
 scanner=library_faces(catalog.scanner.inventory())
 proof['session_fonts'].append(dict(stage=stage,listed=len(current),loaded=len(scanner),
    exact=current==scanner==initial,sha256=hashlib.sha256(json.dumps(current).encode()).hexdigest()))
 (a.output/'report.json').write_text(json.dumps(proof,indent=2)+'\n')
 assert current==scanner==initial,(stage,len(initial),len(current),len(scanner))
check_session('startup')
def staged(owner):return original(owner,drives=drives,start=windows)
original=add_fonts.AddFonts
with patch.object(add_fonts,'AddFonts',staged):
 open_dialog()
 idx=0
 def shot(group):
  global idx
  snap(group+'-s%02d'%idx);idx+=1
 shot('empty')
 for item in ('cancel','help','copy','folders','drives','ok'):
  key('Tab');assert win.focus==item,(item,win.focus);shot('empty')
 for k in ('c','c','d'):chord('Alt_L+'+k);shot('empty')
 key('Down');shot('empty');key('Home');shot('empty');chord('Alt_L+v');shot('empty')
 key('Escape');assert win.dead and not owner.add_fonts
 checkpoint('File via Alt+F then I, native empty Tab loop, Copy toggle, folder and drive mnemonics, Escape leaves inventory empty')
 open_dialog();idx=0;shot('selected')
 chord('Alt_L+d');key('Down');shot('selected')
 click(75,238,n=2);ready();assert win.listing.directory==windows/'command',win.listing;shot('selected')
 click(75,224,n=2);ready();assert win.listing.directory==windows;shot('selected')
 click(290,208);assert win.popup;shot('selected')
 click(202,228);ready();assert win.drive==0 and len(win.rows('fonts'))==3;shot('selected')
 chord('Alt_L+f');assert win.focus=='fonts';shot('selected')
 for k,selection in [('Home',[0]),('Shift+Down',[0,1]),('Ctrl+Down',[2]),('Ctrl+space',[2])]:
  chord(k);assert win.selection==set(selection),(k,win.selection);shot('selected')
 for j,modifier,selection in [(0,None,[0]),(1,'Control_L',[0,1]),(2,'Shift_L',[1,2])]:
  click(45,56+j*13,modifier);assert win.selection==set(selection);shot('selected')
 chord('Ctrl+a');assert win.selection=={0};shot('selected')
 chord('Alt_L+s');assert win.selection=={0,1,2} and win.focus=='fonts';shot('selected')
 chord('Alt_L+c');assert not win.copy;shot('selected')
 for item in ('fonts','folders','drives','ok','cancel','all','help','copy'):
  key('Tab');assert win.focus==item,(item,win.focus);shot('selected')
 click(340,69);assert win.dead and not fc() and not catalog.manifest.exists()
 checkpoint('Child and parent double-click, real three-font media scan, populated Ctrl/Shift and Tab states, Cancel makes no files')
 open_dialog();chord('Alt_L+v');key('Home');ready();assert win.drive==0
 click(342,107);assert win.selection=={0,1,2}
 click(339,43);until(lambda:win.dead)
 assert len(catalog.ledger())==3 and len(fc())==3 and len(owner.selection)==3
 check_session('copy-three')
 assert all(not p.is_symlink() and p.read_bytes()==(media/p.name).read_bytes() for p in root.iterdir())
 checkpoint('Select All and pointer OK copy three independent files with verified cache and parent selection')
 for pth in tuple(root.iterdir()):catalog.remove(pth)
 owner.refresh();assert not fc()
 check_session('removed-three')
 open_dialog();chord('Alt_L+v');key('Home');ready()
 chord('Alt_L+f');key('Home');chord('Alt_L+c');key('Return');until(lambda:win.dead)
 link=root/'ARIAL.TTF';assert link.is_symlink() and fc()=={str(link)}
 check_session('registered-link')
 source=media/link.name;original_data=source.read_bytes()
 assert font_catalog.FontCatalog().removal_reason(link) is None
 source.rename(media/'moved.ttf');owner.refresh();assert any(f.format=='Unavailable' for f in owner.faces)
 catalog.remove(link);assert not fc() and not link.is_symlink()
 (media/'moved.ttf').rename(source);assert source.read_bytes()==original_data
 owner.refresh()
 check_session('unregistered-link')
 checkpoint('Unchecked Copy registers only the link, restart recognizes it, removal after unplugging the source preserves all original bytes')
 open_dialog()
 modal(lambda:chord('Alt_L+h'),'Add Fonts','help')
 modal(lambda:key('Return'),'Add Fonts','empty')
 chord('Alt_L+d');key('End');assert win.scroll['folders']==13
 key('Home');assert not win.scroll['folders']
 click(139,292);assert win.scroll['folders']==1
 ax,ay=win.get_position();at(ax+139,ay+231);button(d,1,1,0);wait();at(ax+139,ay+276);button(d,1,0,0);wait()
 assert win.scroll['folders']>1,win.scroll
 key('Home');key('Down');key('Down');key('Return');ready();assert win.listing.directory==windows/'command'
 key('Up');key('Return');ready();assert win.listing.directory==windows
 start=win.get_position();chord('Alt_L+space');assert win.menu_popup;key('m');assert win.operation
 key('Right');assert win.get_position()[0]==start[0]+8
 key('Escape');assert win.get_position()==start and not win.operation
 chord('Alt_L+F4');assert win.dead
 checkpoint('Help and empty OK prompts, End/Home, folder scrollbar arrow and thumb, Enter, Move cancellation and Alt+F4')
 open_dialog();chord('Alt_L+v');key('Home');ready()
 chord('Alt_L+f');key('Home')
 cache=catalog.cache
 with patch.object(catalog,'cache',side_effect=RuntimeError('The test font cache is unavailable.')):
  modal(lambda:key('Return'),'Add Fonts','failure')
 assert win.selection=={0} and not catalog.ledger() and not fc()
 check_session('cache-error')
 key('Return');until(lambda:win.dead);assert len(fc())==1 and len(catalog.ledger())==1
 check_session('retry')
 open_dialog();chord('Alt_L+v');key('Home');ready();chord('Alt_L+s')
 modal(lambda:key('Return'),'Add Fonts','partial')
 assert win.selection=={0} and len(fc())==3 and len(owner.selection)==2
 key('Escape');assert win.dead and len(catalog.ledger())==3
 check_session('partial-cancel')
 for path in tuple(root.iterdir()):catalog.remove(path)
 owner.refresh();assert not fc()
 checkpoint('Real cache failure rollback and retry, partial success reports collision, leaves failed item selected, Cancel preserves committed files')
 open_dialog();chord('Alt_L+v')
 for _ in range(10):
  for k in ('F4','End','Escape'):
   code=getkey(d,Gdk.keyval_from_name(k));fakekey(d,code,1,0);fakekey(d,code,0,0)
  wait(.09)
  assert not win.popup and not win.dead and win.drive==1 and win.focus=='drives'
  focused=C.c_ulong();revert=C.c_int()
  f(x,'XGetInputFocus',C.c_int,v,C.POINTER(C.c_ulong),C.POINTER(C.c_int))(d,C.byref(focused),C.byref(revert))
  assert focused.value==win.get_window().get_xid(),(focused.value,win.get_window().get_xid())
 key('Escape');assert win.dead
 checkpoint('Ten queued F4, End, Escape cycles retain the Add Fonts owner XID and original drive')
 open_dialog()
 (cd/'bad.ttf').write_bytes(b'invalid-font-data')
 chord('Alt_L+v');modal(lambda:key('End'),'Add Fonts','damaged-file')
 assert win.drive==2 and not win.rows('fonts') and len(win.listing.errors)==1
 (cd/'bad.ttf').unlink();key('Home');ready();assert win.drive==0
 cd.rmdir()
 modal(lambda:key('End'),'Add Fonts','missing-drive')
 assert win.drive==0 and len(win.rows('fonts'))==3
 cd.mkdir();key('End');ready();assert win.drive==2 and not win.listing.errors
 key('Escape')
 checkpoint('Damaged font reports the skipped file, unavailable drive retains the previous list, retry succeeds')
 open_dialog();chord('Alt_L+v')
 from threading import Event
 entered=Event();resume=Event();finished=Event();scan_real=add_fonts.scan
 def slow_scan(*args):
  entered.set();resume.wait(3);result=scan_real(*args);finished.set();return result
 with patch.object(add_fonts,'scan',side_effect=slow_scan) as blocked:
  key('Home');assert entered.is_set()
  for n in range(8):key('F5',.02)
  assert blocked.call_count==1 and win.pending
  key('Escape');assert win.dead
  resume.set();until(finished.is_set)
 assert not owner.add_fonts and not fc() and not win.popup
 checkpoint('A blocked scan leaves Escape responsive, eight rapid refreshes coalesce and no late callback updates a destroyed owner')
 open_dialog();chord('Alt_L+v');key('Home');ready();chord('Alt_L+f');key('Home')
 text=source.read_bytes();source.write_bytes(text+b'changed')
 modal(lambda:key('Return'),'Add Fonts','stale')
 assert win.selection=={0} and not fc()
 check_session('rejected-replacement')
 source.write_bytes(text);key('F5');ready();assert not win.selection
 snap('refreshed')
 click(38,56,n=2);until(lambda:win.dead)
 assert len(fc())==1
 catalog.remove(root/source.name);owner.refresh()
 checkpoint('Changed media refuses stale installation, F5 clears selection and double-click installs the refreshed file')
 open_dialog()
 def menu_snap(i):
  snap('menu-s%02d'%i)
 menu_snap(0);chord('Alt_L+space');menu_snap(1);assert win.menu_popup
 key('Down');menu_snap(2);assert win.menu_popup.value==1
 key('Escape');menu_snap(3);assert win.focus=='ok' and not win.menu_popup
 chord('Alt_L+d');key('Down');menu_snap(4)
 chord('Alt_L+space');menu_snap(5);assert win.menu_popup and win.cursor['folders']==2
 key('Escape');menu_snap(6);assert not win.menu_popup and win.focus=='folders'
 click(12,12);menu_snap(7);assert win.menu_popup and win.menu_popup.value==-1
 key('Escape');menu_snap(8);assert not win.menu_popup and win.focus=='folders' and win.cursor['folders']==2
 click(343,70);assert win.dead
 open_dialog();chord('Alt_L+space');key('c');assert win.dead
 open_dialog();chord('Alt_L+v')
 entered.clear();resume.clear();finished.clear()
 with patch.object(add_fonts,'scan',side_effect=slow_scan):
  key('Home');assert entered.is_set()
  key('Down');resume.set();ready()
  assert win.drive==1 and win.listing.directory==windows
  key('Escape')
 checkpoint('An older, delayed drive response cannot override returning to the current drive')
 open_dialog();chord('Alt_L+v');key('Home');ready();chord('Alt_L+s')
 install_current=add_fonts.install_source
 def cancel_after_one(*args):
  result=install_current(*args)
  GLib.idle_add(lambda:win.invoke('cancel'),priority=GLib.PRIORITY_DEFAULT)
  return result
 with patch.object(add_fonts,'install_source',side_effect=cancel_after_one) as batch:
  key('Return');until(lambda:win.dead)
  assert batch.call_count==1 and len(fc())==1 and len(owner.selection)==1
 check_session('batch-interruption')
 for path in tuple(root.iterdir()):catalog.remove(path)
 owner.refresh()
 checkpoint('Injected cancellation between files stops batch work and publishes the one completed install')
 open_dialog();chord('Alt_L+v');key('F4');assert win.popup
 chord('Alt_L+F4');assert win.dead and not Gtk.grab_get_current()
 checkpoint('Measured 116x40 caption menus retain selected folder and focus, keyboard and pointer menu starts, Close and Alt+F4 from drive menu')
 open_dialog();chord('Alt_L+v');key('F4');assert win.popup;key('Escape');assert not win.popup
 chord('Alt_L+c');assert not win.copy
 click(280,209);assert win.popup
 click(168,294);assert not win.popup and win.copy
 chord('Alt_L+v');key('F4');assert win.popup
 owner.destroy();wait();assert win.dead and not Gtk.grab_get_current()
 checkpoint('Drive popup Escape, outside click exactly once and destruction while expanded leave no GTK grab')
owner=fonts.FontsWindow(shell,catalog);owner.show_all();wait()
ordinary=shell._drive.view.root
assert ordinary.is_relative_to(home)
shutil.copyfile(assets/'fonts-source-arial.ttf',ordinary/'live.ttf')
open_dialog();assert win.drives[win.drive].root==ordinary and win.listing.directory==ordinary
assert [f.path.name for f in win.rows('fonts')]==['live.ttf']
chord('Alt_L+f');key('Home');key('Return');until(lambda:win.dead)
assert len(fc())==1 and fc()=={str(root/'live.ttf')}
check_session('reopen-copy')
catalog.remove(root/'live.ttf');owner.refresh();check_session('final-removal');owner.destroy();wait()
checkpoint('Unmodified AddFonts constructor uses Explorer drive root and installs its actual discovered file')
shell.destroy();wait();assert inventory(a.src)==before

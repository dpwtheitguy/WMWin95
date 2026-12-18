import os,sys,argparse,json,ctypes,ctypes.util,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
p=argparse.ArgumentParser();p.add_argument('--size',default='800x600');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--source',required=True);p.add_argument('--output',required=True);a=p.parse_args()
if not a.child:
 from owned_x11 import run
 run(__file__,['--source',a.source,'--output',a.output],size=a.size);sys.exit()
from owned_x11 import owns_display
assert owns_display(os.environ['DISPLAY'],a.display_pid)
sys.path.insert(0,a.source)
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_foreign('cairo')
from win95lx.shell.app import Shell,Gtk
from win95lx.apps.keyboard import KeyboardWindow
from win95lx.control_panel.keyboard_preferences import KeyboardPreferences
from check_menu_seams import flush_draws
class Backend:
 def preferences(self):return KeyboardPreferences()
 def snapshot(self):raise AssertionError('No backend mutation permitted')
 def apply(self,*_):raise AssertionError('No backend mutation permitted')
shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit)
w=KeyboardWindow(shell,Backend());w.show_all();w.present();flush_draws(Gtk)
x=ctypes.CDLL(ctypes.util.find_library('X11'));t=ctypes.CDLL(ctypes.util.find_library('Xtst'));x.XOpenDisplay.restype=ctypes.c_void_p;d=x.XOpenDisplay(None);x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p]
def key(code,down):t.XTestFakeKeyEvent(d,x.XKeysymToKeycode(d,code),down,0)
def alt(code):
 key(0xffe9,1);key(code,1);key(code,0);key(0xffe9,0);x.XFlush(d);flush_draws(Gtk)
import cairo
states=[]
def record(name):
 states.append({'input':name,'tab':w.tab,'focus':w.focus_action,'selection':w.driver_entry.selection})
 surface=cairo.ImageSurface(cairo.FORMAT_RGB24,*w.size);w.draw(w.area,cairo.Context(surface));surface.write_to_png(a.output+'.'+name+'.png')
 old=w.caret
 for phase in (False,True):
  w.caret=phase;surface=cairo.ImageSurface(cairo.FORMAT_RGB24,*w.size);w.draw(w.area,cairo.Context(surface));surface.write_to_png(a.output+'.'+name+('.caret-on.png' if phase else '.caret-off.png'))
 w.caret=old
def chord(code,ctrl=False,shift=False):
 if ctrl:key(0xffe3,1)
 if shift:key(0xffe1,1)
 key(code,1);key(code,0)
 if shift:key(0xffe1,0)
 if ctrl:key(0xffe3,0)
 x.XFlush(d);flush_draws(Gtk)
t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
def click(px,py):
 ox,oy=w.get_position();t.XTestFakeMotionEvent(d,-1,ox+px,oy+py,0);t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);flush_draws(Gtk)
if os.environ.get('DRIVER_NATIVE_LABEL'):
 from win95lx.shell.text_entry import TextEntry
 w.driver_entry=TextEntry('Standard 101/102-Key or Microsoft Natural Keyboard')
chord(0xff55,True);entry=w.driver_entry;text=entry.text;native='Standard 101/102-Key or Microsoft Natural Keyboard'
# Pure helper checks are independently measured word boundaries, including punctuation.
position=len(native);lefts=[]
for i in range(8):position=w.driver_word_left(native,position);lefts.append(position)
position=0;rights=[]
for i in range(8):position=w.driver_word_right(native,position);rights.append(position)
assert lefts==[42,34,24,21,9,0,0,0] and rights==[9,21,24,34,42,50,50,50]
chord(0xff57);record('InitialEnd');positions=[]
for i in range(8):chord(0xff51,True);positions.append(entry.cursor)
assert positions==lefts if text==native else positions==[7,0,0,0,0,0,0,0]
record('CtrlWordLeft');chord(0xff50);positions=[]
for i in range(8):chord(0xff53,True);positions.append(entry.cursor)
assert positions==rights if text==native else positions==[7,15,15,15,15,15,15,15]
record('CtrlWordRight');chord(0xff57);chord(0xff51,True,True);assert entry.selection==([42,50] if text==native else [7,15]);record('CtrlShiftLeft1');chord(0xff51,True,True);assert entry.selection==([34,50] if text==native else [0,15]);record('CtrlShiftLeft2')
chord(0xff50);chord(0xff53,True,True);assert entry.selection==([0,9] if text==native else [0,7]);record('CtrlShiftRight1');chord(0xff53,True,True);assert entry.selection==([0,21] if text==native else [0,15]);record('CtrlShiftRight2')
chord(0xff57,True);assert entry.selection==[len(text),len(text)];chord(0xff50,True,True);assert entry.selection==[0,len(text)];chord(0xff57,True,True);assert entry.selection==[len(text),len(text)];chord(0xff50,True);assert entry.selection==[0,0];record('HomeEndModifiers')
chord(0xff57,False,True);chord(0xff63,True);assert Gtk.Clipboard.get(__import__('gi').repository.Gdk.SELECTION_CLIPBOARD).wait_for_text()==text;record('CtrlInsert')
for code,ctrl,shift in ((0xffff,False,True),(ord('x'),True,False),(ord('v'),True,False),(0xff63,False,True)):
 before=entry.selection;chord(code,ctrl,shift);assert entry.text==text and entry.selection==before
record('ReadonlyMutationAliases')
# Inspect the actual server cursor under the injected pointer, not only the role cache.
class CursorImage(ctypes.Structure):
 _fields_=[('x',ctypes.c_short),('y',ctypes.c_short),('width',ctypes.c_ushort),('height',ctypes.c_ushort),('xhot',ctypes.c_ushort),('yhot',ctypes.c_ushort),('serial',ctypes.c_ulong),('pixels',ctypes.POINTER(ctypes.c_ulong)),('atom',ctypes.c_ulong),('name',ctypes.c_char_p)]
fixes=ctypes.CDLL(ctypes.util.find_library('Xfixes'));fixes.XFixesGetCursorImage.argtypes=[ctypes.c_void_p];fixes.XFixesGetCursorImage.restype=ctypes.POINTER(CursorImage);x.XFree.argtypes=[ctypes.c_void_p]
from pixels import read
cursor_checks=[]
def check_cursor(role):
 image=fixes.XFixesGetCursorImage(d);got=image.contents;frame=shell.pointer_library.frame(shell.mouse_preferences.scheme,role,0);ew,eh,pixels=read(shell.assets/frame['file'])
 expected=[((a<<24)|(red<<16)|(green<<8)|blue) if a else 0 for red,green,blue,a in pixels]
 actual=[int(got.pixels[i])&0xffffffff for i in range(got.width*got.height)]
 assert (got.width,got.height,got.xhot,got.yhot)==(ew,eh,*frame['hotspot']) and actual==expected,(role,got.width,got.height,ew,eh)
 cursor_checks.append({'role':role,'actual_server_pixels_match':True,'size':[got.width,got.height],'hotspot':[got.xhot,got.yhot]});x.XFree(image)
for role,point in (('beam',(170,143)),('arrow',(350,250))):
 ox,oy=w.get_position();t.XTestFakeMotionEvent(d,-1,ox+point[0],oy+point[1],0);x.XFlush(d);flush_draws(Gtk);check_cursor(role)
 if role=='beam':
  chord(0xff56,True);check_cursor('arrow');chord(0xff55,True);check_cursor('beam')
# Two physical clicks, then GTK's actual _2BUTTON_PRESS delivers word selection.
px=170 if text==native else 50
click(px,143);click(px,143);assert entry.selection==([24,34] if text==native else [0,7]);record('DoubleClickWord')
assert w.controller.pending==w.controller.applied;chord(0xff1b);assert not w.get_visible()
result={'keyboard_sha256':hashlib.sha256(Path(__import__('win95lx.apps.keyboard',fromlist=['KeyboardWindow']).__file__).read_bytes()).hexdigest(),'passed':True,'unit_word_vectors':16,'states':states,'text':text,'source':a.source,'CtrlInsert_copies':True,'readonly_aliases_rejected':True,'actual_doubleclick_word_selection':True,'cursor_checks':cursor_checks};Path(a.output).write_text(json.dumps(result,indent=2));print(json.dumps(result));shell.destroy()

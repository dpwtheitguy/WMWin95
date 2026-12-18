#!/usr/bin/env python3
"""Date/Time modifier routing using an owned X server and non-mutating fake clock."""
import argparse,ctypes as C,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
from owned_x11 import run,owns_display
p=argparse.ArgumentParser();p.add_argument('--src',type=Path,default=ROOT/'src');p.add_argument('--output',type=Path,required=True);p.add_argument('--size',default='800x600');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
if not a.child:
 a.output.mkdir();run(__file__,['--src',str(a.src.resolve()),'--output',str(a.output.resolve()),'--size',a.size],a.size,timeout=35);raise SystemExit
assert owns_display(os.environ['DISPLAY'],a.display_pid);sys.path.insert(0,str(a.src.resolve()))
import gi
gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps.datetime import DateTimeWindow
from win95lx.control_panel.datetime_settings import DateTimePreferences
from datetime import datetime
from candidate_scope import inventory
before=inventory(a.src);assert Path(sys.modules[DateTimeWindow.__module__].__file__).resolve().is_relative_to(a.src.resolve())
class Backend:
 def __init__(self):self.value=DateTimePreferences();self.edited=None;self.calls=[]
 def preferences(self):return self.value
 def snapshot(self):return self.value,self.edited
 def restore(self,v):self.value,self.edited=v
 def apply(self,v,edited):self.calls.append(edited);self.value,self.edited=v,edited
shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();shell.resize(*map(int,a.size.split('x')))
backend=Backend();w=DateTimeWindow(shell,backend);w.show_all()
x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None)
x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint;x.XFlush.argtypes=[C.c_void_p];x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong];t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
def wait(dt=.12):
 end=time.monotonic()+dt
 while time.monotonic()<end:
  while Gtk.events_pending():Gtk.main_iteration_do(False)
  time.sleep(.002)
def key(*names):
 codes=[x.XKeysymToKeycode(d,Gdk.keyval_from_name(n))for n in names];assert all(codes)
 for code in codes:t.XTestFakeKeyEvent(d,code,1,0)
 for code in reversed(codes):t.XTestFakeKeyEvent(d,code,0,0)
 x.XFlush(d);wait()
wait();x.XSetInputFocus(d,w.get_window().get_xid(),1,0);x.XFlush(d);wait()
results=[]
def state(name):
 results.append({'case':name,'hour':w.value().hour,'calls':len(backend.calls),'edited':str(w.controller.edited),'tab':w.tab});(a.output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
w.controller.edited=datetime(1997,11,1,13,25,18);w.focus_action=('time',0);w.area.queue_draw();wait();key('Alt_L','a');state('Alt+A Apply from time');assert backend.calls==[datetime(1997,11,1,13,25,18)],results;assert w.controller.edited is None
w.controller.edited=datetime(1997,11,1,13,25,18);w.focus_action=('time',0);key('a');state('plain a AM');assert w.value().hour==1
key('p');state('plain p PM');assert w.value().hour==13
key('Control_L','a');state('Ctrl+A must not edit clock');assert w.value().hour==13
key('Alt_L','p');state('Alt+P must not edit clock');assert w.value().hour==13
key('Control_L','Tab');state('next tab');assert w.tab==1
key('Control_L','Shift_L','Tab');state('previous tab');assert w.tab==0
key('Escape');assert not w.get_visible();assert len(backend.calls)==1
assert inventory(a.src)==before
(a.output/'source.json').write_text(json.dumps(before,indent=2)+'\n');shell.destroy();print('7 keyboard cases plus Cancel persistence passed; fake backend only')

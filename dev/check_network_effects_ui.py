"""Actual Network error/retry focus with saved-success/live-failure fixture.

No real network configuration or session policy is changed.
"""
import sys,time,json,ctypes as C,traceback,os
from dataclasses import replace

def run(a):
 sys.path.insert(0,str(a.source))
 import gi
 gi.require_version('Gtk','3.0');gi.require_version('GdkX11','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GdkX11,GLib
 from win95lx.shell.app import Shell
 from win95lx.apps.network import NetworkWindow
 from win95lx.control_panel.network_preferences import NetworkState,Connection,IPv4Config
 from win95lx.control_panel.network_runtime import RuntimeMismatch
 def fatal(*exc):traceback.print_exception(*exc);os._exit(90)
 sys.excepthook=fatal
 def pump(delay=.05):
  end=time.monotonic()+delay
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.002)
  Gdk.Display.get_default().sync()
 def wait(test):
  end=time.monotonic()+5
  while not test():assert time.monotonic()<end,'UI timeout';pump(.01)
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');D=C.c_void_p
 x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=D;d=x.XOpenDisplay(None);assert d
 x.XFlush.argtypes=[D];x.XKeysymToKeycode.argtypes=[D,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
 x.XGetInputFocus.argtypes=[D,C.POINTER(C.c_ulong),C.POINTER(C.c_int)];x.XCloseDisplay.argtypes=[D]
 t.XTestFakeKeyEvent.argtypes=[D,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeMotionEvent.argtypes=[D,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[D,C.c_uint,C.c_int,C.c_ulong]
 def focus():
  n=C.c_ulong();r=C.c_int();x.XGetInputFocus(d,C.byref(n),C.byref(r));return n.value
 def key(name):
  code=x.XKeysymToKeycode(d,Gdk.keyval_from_name(name));assert code
  t.XTestFakeKeyEvent(d,code,1,0);t.XTestFakeKeyEvent(d,code,0,0);x.XFlush(d);pump()
 def click(w,action):
  rect=next(r for r,act in w.hits if act==action);wx,wy=w.get_position();rx,ry,rw,rh=rect
  t.XTestFakeMotionEvent(d,-1,wx+rx+rw//2,wy+ry+rh//2,0)
  t.XTestFakeButtonEvent(d,1,1,0);t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);pump()
 def capture(w,name):
  wx,wy=w.get_position();ww,hh=w.get_size();root=Gdk.get_default_root_window();assert 0<=wx and 0<=wy and wx+ww<=root.get_width()and wy+hh<=root.get_height()
  Gdk.pixbuf_get_from_window(root,wx,wy,ww,hh).savev(str(a.output/(name+'.png')),'png',[],[])
 rows=[]
 def check(name,value):assert value,name;rows.append(name)
 identity='15f427dd-57f1-4a02-9c2f-3764d6230565'
 initial=NetworkState('test',(Connection(identity,'Ethernet Adapter','ens9','802-3-ethernet',IPv4Config(method='manual',address='192.0.2.10',netmask='255.255.255.0'),False,True),))
 class Backend:
  def __init__(self):self.state=initial;self.restores=0;self.writes=0;self.fail=True;self.verified=[]
  def preferences(self):return self.state
  def apply(self,state,*_):self.writes+=1;self.state=state
  def restore(self,state):self.restores+=1;self.state=state
  def verify_runtime(self,c):
   self.verified.append(c.ipv4.address)
   if self.fail and c.ipv4.address=='192.0.2.20':raise RuntimeMismatch('The requested IP address is not active.')
 shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();backend=Backend();window=NetworkWindow(shell,backend);window.show_all();window.present();wait(lambda:not window.loading)
 # Pending setup is a fixture; commit,error dismissal and retry are real input.
 window.controller.pending=initial.change_connection(identity,ipv4=replace(initial.connections[0].ipv4,address='192.0.2.20'));window.area.queue_draw();pump()
 errors=[]
 def dismiss():
  modals=[w for w in Gtk.Window.list_toplevels()if w is not window and w.get_visible()and w.get_transient_for()is window]
  if not modals:return True
  modal=modals[0];check('error owns actual keyboard focus',focus()==modal.get_window().get_xid());capture(modal,'live-verification-error');key('Escape');errors.append(True);return False
 timer=GLib.timeout_add(30,dismiss);click(window,('ok',));wait(lambda:bool(errors));pump()
 check('failed live effect restores backend',backend.state==initial and backend.restores==1)
 check('saved and restored runtime both verified',backend.verified==['192.0.2.20','192.0.2.10'])
 check('pending edit retained after error',window.controller.pending.connections[0].ipv4.address=='192.0.2.20'and window.controller.applied==initial)
 check('error releases grab and returns focus',Gtk.grab_get_current()is None and focus()==window.get_window().get_xid()and not window.busy)
 capture(window,'pending-after-failure');backend.fail=False;click(window,('ok',));wait(lambda:window.closed)
 check('retry commits requested value',backend.state.connections[0].ipv4.address=='192.0.2.20'and backend.writes==2)
 check('parent closes after verified success',not window.get_visible())
 (a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=rows,size=a.size,scope=__doc__),indent=2)+'\n');shell.destroy();pump();x.XCloseDisplay(d)

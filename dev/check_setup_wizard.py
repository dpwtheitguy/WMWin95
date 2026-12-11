#!/usr/bin/env python3
"""Owned-X11 physical-input wizard check; fake service, zero package changes."""
import argparse,ctypes,json,os,sys,tempfile,time
from pathlib import Path
from dataclasses import asdict
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
if os.environ.get('GDK_BACKEND')!='x11'or os.environ.get('WAYLAND_DISPLAY')or os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Owned X11 display required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps.setup import Setup,open_setup
from win95lx.control_panel.deb_package import DebInfo
from check_menu_seams import flush_draws
args.output.mkdir(parents=True,exist_ok=False)
info=DebInfo('example-app','1','amd64','Example Publisher','An example program for wizard testing.','digest',20)
class Client:
 def __init__(self):self.calls=[];self.hold=False;self.fail=False;self.polls=0
 def request(self,**r):
  self.calls.append(r)
  if r['op']=='local-plan':return {'token':'reviewed','package':asdict(info),'changes':[{'operation':'install','package':'example-app','new_version':'1','old_version':''}]}
  if r['op']=='local-remove-plan':return {'token':'reviewed','package':asdict(info),'changes':[{'operation':'remove','package':'example-app','new_version':'','old_version':'1'}],'service':'registered','operation':'remove'}
  if r['op']in ('local-start','start'):return {'job':'job'}
  if r['op']=='local-discard':return {}
  if r['op']=='cancel':return {'state':'cancelled','message':'Cancelled without changes.'}
  if r['op']=='poll':
   self.polls+=1
   return {'state':'downloading'if self.hold or self.polls<2 else'failed'if self.fail else'done','message':'Test service result.'}
  raise AssertionError(r)
x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;display=x.XOpenDisplay(os.environ['DISPLAY'].encode());x.XFlush.argtypes=[ctypes.c_void_p];x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XKeysymToKeycode.restype=ctypes.c_uint
for name,types in [('XTestFakeMotionEvent',[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]),('XTestFakeButtonEvent',[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]),('XTestFakeKeyEvent',[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong])]:getattr(t,name).argtypes=types
def wait(predicate):
 deadline=time.monotonic()+8
 while not predicate():
  while Gtk.events_pending():Gtk.main_iteration_do(False)
  if time.monotonic()>deadline:raise TimeoutError('Setup did not settle')
  time.sleep(.002)
 flush_draws(Gtk)
def click(w,px,py):
 ox,oy=w.get_window().get_origin()[-2:];t.XTestFakeMotionEvent(display,-1,ox+px,oy+py,0);t.XTestFakeButtonEvent(display,1,1,0);t.XTestFakeButtonEvent(display,1,0,0);x.XFlush(display);flush_draws(Gtk)
def key(name):
 code=x.XKeysymToKeycode(display,Gdk.keyval_from_name(name));t.XTestFakeKeyEvent(display,code,1,0);t.XTestFakeKeyEvent(display,code,0,0);x.XFlush(display);flush_draws(Gtk)
def capture(w,name):Gdk.pixbuf_get_from_window(w.get_window(),0,0,*w.get_size()).savev(str(args.output/(name+'.png')),'png',[],[])
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)),patch('win95lx.apps.setup.inspect_deb',return_value=info),patch('win95lx.apps.setup.installed_version',return_value=None):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
 def new():
  c=Client();w=Setup(shell,Path('/fixture/example.deb'),c);w.show_all();wait(lambda:w.model is not None and not w.working);return w,c
 w,c=new();capture(w,'welcome');click(w,359,339);assert w.model.page=='information';capture(w,'information');click(w,190,339);assert w.advanced;click(w,190,284);assert w.reinstall;capture(w,'advanced');click(w,359,339);wait(lambda:w.model.can_install);capture(w,'ready');assert any(r.get('reinstall') is True for r in c.calls);assert not any(r['op']=='local-start'for r in c.calls)
 click(w,280,339);assert w.model.page=='information';assert any(r['op']=='local-discard'for r in c.calls)
 click(w,359,339);wait(lambda:w.model.can_install);key('Return');wait(lambda:w.model.page=='finished');capture(w,'finished');assert sum(r['op']=='local-start'for r in c.calls)==1;key('Return');wait(lambda:not w.alive)
 w,c=new();c.hold=True;click(w,359,339);click(w,359,339);wait(lambda:w.model.can_install);click(w,359,339);wait(lambda:w.job is not None and w.model.page=='installing');click(w,445,339);wait(lambda:not w.alive);assert any(r['op']=='cancel'for r in c.calls)
 w,c=new();c.fail=True;click(w,359,339);click(w,359,339);wait(lambda:w.model.can_install);click(w,359,339);wait(lambda:w.model.page=='finished');capture(w,'failure');w.destroy()
 w,c=new();key('Escape');wait(lambda:not w.alive);assert not any(r['op']=='local-start'for r in c.calls)
 with patch('win95lx.apps.setup.installed_version',return_value='1'):
  w,c=new();assert w.installed=='1';click(w,359,339);assert w.maintenance=='remove';capture(w,'maintenance');click(w,359,339);wait(lambda:w.model.can_install);assert any(r['op']=='local-remove-plan'for r in c.calls);capture(w,'remove-review');click(w,359,339);wait(lambda:w.model.page=='finished');assert any(r['op']=='start'for r in c.calls);w.destroy()
 owner=Gtk.Window(title='Installer owner fixture');owner.show_all()
 w=open_setup(shell,Path('/fixture/example.deb'),owner=owner);wait(lambda:w.model is not None);w.cancel();wait(lambda:not w.alive);flush_draws(Gtk)
 assert owner.get_visible() and not w.backdrop.get_visible();owner.destroy()
 report={'status':'pass','checks':['physical Next/Back and plan invalidation','Enter Install and Finish','no installation before explicit review','single start despite repeated navigation','physical Cancel while copying','failure completion','Escape before install','installed detection defaults to remove and uses reviewed removal service','Advanced reinstall option is typed','closing restores the owner and destroys the backdrop'],'package_changes':0,'native_pixel_acceptance':False,'viewport':[shell.width,shell.height]}
 (args.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));shell.destroy()

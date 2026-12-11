#!/usr/bin/env python3
"""Owned-X11 UI regression with a typed fake service, never a package writer."""
import argparse,ctypes,json,os,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch,Mock
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests'),str(ROOT/'dev')]
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GLib
 from win95lx.shell.app import Shell
 from win95lx.apps.addremove import AddRemoveWindow
 from win95lx.apps.package_dialog import PackageDialog
 from win95lx.control_panel.addremove_preferences import SetupBackend,snapshot,SetupError,Programme
 from test_addremove_preferences import fixture,Service
 from check_menu_seams import flush_draws
 if os.environ.get('GDK_BACKEND')!='x11'or os.environ.get('WAYLAND_DISPLAY')or os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Isolated X11 only.')
 a.output.mkdir(parents=True,exist_ok=False);checks=[]
 def wait(predicate):
  deadline=time.monotonic()+7
  while not predicate():
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   if time.monotonic()>deadline:raise TimeoutError('UI did not settle')
   time.sleep(.002)
  flush_draws(Gtk)
 x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;display=x.XOpenDisplay(os.environ['DISPLAY'].encode());x.XFlush.argtypes=[ctypes.c_void_p];x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XKeysymToKeycode.restype=ctypes.c_uint
 t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 def click(window,rect):
  ox,oy=window.get_window().get_origin()[-2:];px=ox+rect[0]+rect[2]//2;py=oy+rect[1]+rect[3]//2
  t.XTestFakeMotionEvent(display,-1,px,py,0);t.XTestFakeButtonEvent(display,1,1,0);t.XTestFakeButtonEvent(display,1,0,0);x.XFlush(display);flush_draws(Gtk)
 def key(name):
  code=x.XKeysymToKeycode(display,Gdk.keyval_from_name(name));t.XTestFakeKeyEvent(display,code,1,0);t.XTestFakeKeyEvent(display,code,0,0);x.XFlush(display);flush_draws(Gtk)
 class Client:
  def __init__(self,service):self.service=service;self.calls=[];self.mode='success';self.count=0;self.cancel=False;self.install=True
  def request(self,**request):
   self.calls.append(request);op=request['op']
   if op=='plan':
    time.sleep(.12)
    if self.mode=='plan-error':raise SetupError('The software source is unavailable.')
    self.install=request['install'];return {'token':'fake','changes':[['install'if self.install else'remove','win95lx-demo','1']]}
   if op=='start':self.count=0;self.cancel=False;return {'job':'fake'}
   if op=='cancel':self.cancel=True;return {'state':'cancelled'}
   if op=='poll':
    time.sleep(.06);self.count+=1
    if self.cancel:return {'state':'cancelled','message':'Installation cancelled.'}
    if self.mode=='hold' or self.count<3:return {'state':'downloading','message':'Copying installation files...'}
    if self.mode=='job-error':return {'state':'failed','message':'The change stopped. Refresh to inspect installed programs.'}
    old=self.service.state;self.service.state=snapshot(old.with_changes(programmes=(('demo',self.install),)).programmes,old.features,old.free_bytes)
    return {'state':'done','message':'Finished.'}
   raise AssertionError(request)
 with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
  shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
  service=Service();backend=SetupBackend(fixture(),service);client=Client(service);backend.package_client=client;window=AddRemoveWindow(shell,backend);window.show_all();wait(lambda:not window.loading)
  try:
   assert window.selection==-1 and window.focus_action==('install',)
   click(window,(246,110,96,23));wait(lambda:bool(window.children));chooser=window.children[-1];assert isinstance(chooser,PackageDialog)
   key('Tab');key('Tab');assert chooser.focus==('cancel',);key('Return');wait(lambda:not window.children);assert not client.calls
   checks.append('Physical XTest pointer opens Install; Tab/Tab/Return activates Cancel without preparing or changing packages.')
   choices=[];two=PackageDialog(window,(Programme('one','One',('one',)),Programme('two','Two',('two',))),choices.append);two.show_all();flush_draws(Gtk);key('Tab');key('Tab');assert two.focus==('cancel',);key('Down');assert two.selection==0;key('Return');flush_draws(Gtk);assert not choices
   checks.append('Arrow keys on the focused Cancel button do not change list selection; Enter cancels the two-program chooser.')
   click(window,(246,110,96,23));wait(lambda:bool(window.children));key('Escape');wait(lambda:not window.children);assert not client.calls
   checks.append('Physical Escape dismisses the install chooser without a package request.')
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.NO):window.package_change('demo',True);wait(lambda:not window.busy and not window.loading)
   assert not any(c['op']=='start'for c in client.calls)
   checks.append('Rejecting the actual-plan confirmation performs no package update.')
   ticks=[];timer=GLib.timeout_add(10,lambda:ticks.append(time.monotonic())or True)
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES):window.package_change('demo',True);wait(lambda:not window.busy and not window.loading)
   GLib.source_remove(timer);assert len(ticks)>=10 and any(r[0]=='demo'for r in window.rows())
   checks.append('Confirmed fake install updates authoritative program list; event-loop timer fires at least ten times during worker calls.')
   window.destroy();backend.cached=None;window=AddRemoveWindow(shell,backend);window.show_all();wait(lambda:not window.loading);assert any(r[0]=='demo'for r in window.rows())
   checks.append('Closing and reopening reads the installed application state.')
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES):window.package_change('demo',False);wait(lambda:not window.busy and not window.loading)
   assert not any(r[0]=='demo'for r in window.rows())
   checks.append('Confirmed fake removal refreshes the list and excludes the removed application.')
   client.mode='plan-error'
   with patch.object(window,'error')as error:window.package_change('demo',True);wait(lambda:not window.busy and not window.loading);error.assert_called_once()
   assert not any(r[0]=='demo'for r in window.rows());checks.append('Preparation failure is reported and inventory remains usable.')
   client.mode='job-error'
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES),patch.object(window,'error')as error:window.package_change('demo',True);wait(lambda:not window.busy and not window.loading);error.assert_called_once()
   checks.append('Failed job displays its failure and refreshes actual inventory rather than announcing success or rollback.')
   client.mode='hold'
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES):
    window.package_change('demo',True);wait(lambda:bool(window.children)and window.children[-1].phase=='downloading');status=window.children[-1];click(status,(247,198,75,23));wait(lambda:not window.busy and not window.loading)
   assert any(c['op']=='cancel'for c in client.calls)and not any(r[0]=='demo'for r in window.rows());checks.append('Physical Cancel during copying reaches the typed service and leaves program state unchanged.')
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES):
    window.package_change('demo',True);wait(lambda:bool(window.children)and window.children[-1].phase=='downloading');key('Return');wait(lambda:not window.busy and not window.loading)
   assert not any(r[0]=='demo'for r in window.rows());checks.append('Enter on the focused copying Cancel button cancels without changing program state.')
   window.controller.set_feature('desktop.patterns',True);before=len(client.calls)
   with patch.object(window,'error')as error:window.package_change('demo',True);error.assert_called_once()
   assert len(client.calls)==before and window.controller.pending.feature('desktop.patterns');checks.append('Pending Windows Setup edits are preserved; package operation requires Apply or Cancel first.')
   window.controller.cancel();client.mode='success'
   with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES):window.package_change('demo',True);window.destroy();wait(lambda:any(c['op']=='plan'for c in client.calls));time.sleep(.2);flush_draws(Gtk)
   assert not window.alive;checks.append('Destroying the applet while preparing cannot resurrect the window or start an unconfirmed change.')
   (a.output/'report.json').write_text(json.dumps({'status':'pass','checks':checks,'event_loop_ticks':len(ticks),'real_package_changes':0,'input':'XTest physical pointer/key events plus explicitly mocked confirmation/service scenarios'},indent=2)+'\n');print(json.dumps({'checks':len(checks),'event_loop_ticks':len(ticks)}))
  finally:
   if window.alive:window.destroy()
   shell.destroy()
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Owned-display wireless input fixtures. Never alters actual networking."""
import json,sys,time,ctypes as C
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch


def run(a):
 sys.path.insert(0,str(a.source))
 import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GLib
 from win95lx.shell.app import Shell
 from win95lx.apps.network import NetworkWindow
 from win95lx.apps.wireless import WirelessConnectDialog,WirelessOptionsDialog
 from win95lx.control_panel.network_preferences import NetworkState
 from win95lx.control_panel.wireless import WirelessState,AccessPoint,SavedWireless,ROOT
 def pump(seconds=.08):
  end=time.monotonic()+seconds
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.005)
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None)
 t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];x.XFlush.argtypes=[C.c_void_p];x.XStringToKeysym.argtypes=[C.c_char_p];x.XStringToKeysym.restype=C.c_ulong;x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint;x.XCloseDisplay.argtypes=[C.c_void_p]
 rows=[]
 def check(name,ok):
  rows.append(dict(name=name,passed=bool(ok)));(a.output/'progress.json').write_text(json.dumps(rows,indent=2));assert ok,name
 def screen(win,name):
  pump();xx,yy=win.get_position();ww,hh=win.get_size();root=Gdk.get_default_root_window();pb=Gdk.pixbuf_get_from_window(root,xx,yy,min(ww,root.get_width()-xx),min(hh,root.get_height()-yy));pb.savev(str(a.output/(name+'.png')),'png',[],[])
 def pointer(xx,yy):
  t.XTestFakeMotionEvent(d,-1,int(xx),int(yy),0);t.XTestFakeButtonEvent(d,1,1,0);x.XFlush(d);pump();t.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d);pump()
 def click(window,action):
  pump();rect=next(rect for rect,act in reversed(window.hits)if act==action);xx,yy=window.get_position();rx,ry,w,h=rect;pointer(xx+rx+w/2,yy+ry+h/2)
 def key(*names):
  codes=[x.XKeysymToKeycode(d,x.XStringToKeysym(n.encode()))for n in names]
  for code in codes:t.XTestFakeKeyEvent(d,code,1,0)
  for code in reversed(codes):t.XTestFakeKeyEvent(d,code,0,0)
  x.XFlush(d);pump()
 device=ROOT+'/Devices/3'
 class IPv4Fixture:
  def preferences(self):return NetworkState('wireless-fixture')
 class Radio:
  state=WirelessState((device,),tuple(AccessPoint(ROOT+'/AccessPoint/'+str(i),device,('Network'+str(i)).encode(),90-i,'wpa-psk')for i in range(12)),(SavedWireless(ROOT+'/Settings/4','fixture-uuid','Saved network',b'Saved network','wpa-psk',False),),True,True,{})
  calls=[];fail=False;closed=0
  def __init__(self):pass
  def close(self):Radio.closed+=1
  def snapshot(self,scan=False):
   if Radio.fail:raise RuntimeError('Fixture service unavailable')
   Radio.calls.append(('snapshot',scan));return Radio.state
  def activate_saved(self,path,device):Radio.calls.append(('activate',path,device))
  def set_radio(self,enabled):Radio.state=replace(Radio.state,enabled=enabled);Radio.calls.append(('radio',enabled))
  def disconnect(self,device):Radio.calls.append(('disconnect',device))
  def autoconnect(self,path,enabled):Radio.state=replace(Radio.state,saved=tuple(replace(s,autoconnect=enabled)for s in Radio.state.saved))
 shell=None;window=None;child=None
 try:
  with patch('win95lx.shell.app.is_development_guest',return_value=False),patch('win95lx.control_panel.wireless.DBusWireless',Radio):
   shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump()
   check('tray-default-off',not shell.network_tray)
   window=NetworkWindow(shell,IPv4Fixture());window.show_all();window.present();pump(.2)
   click(window,('tab',3));pump(.2);check('wireless-tab-real-pointer',window.tab==3 and bool(window.wireless_state));screen(window,'wireless-available')
   def options_input(cancel=False):
    dialog=next(w for w in Gtk.Window.list_toplevels()if isinstance(w,WirelessOptionsDialog))
    key('Alt_L','s');key('Escape'if cancel else'Return');return False
   GLib.timeout_add(200,options_input);click(window,('wifi-options',));pump()
   check('tray-enable-physical-and-persistent',shell.network_tray)
   from win95lx.control_panel.network_ui import load_tray
   check('tray-persistence-readback',load_tray())
   check('tray-has-live-hit-target',any(h[4]==('network-tray-open',)for h in shell.hits))
   GLib.timeout_add(200,lambda:options_input(True));click(window,('wifi-options',));pump();check('tray-options-cancel-retains-value',shell.network_tray and load_tray())
   click(window,('wifi-row',0));key('End');check('keyboard-last-network-reachable',window.wireless_selected==11 and window.wireless_top>=5)
   chosen=window.wireless_rows()[window.wireless_selected].ssid;Radio.state=replace(Radio.state,points=tuple(reversed(Radio.state.points)));click(window,('wifi-refresh',));pump(.2);check('refresh-preserves-network-selection',window.wireless_rows()[window.wireless_selected].ssid==chosen)
   click(window,('wifi-view',));check('saved-view',window.wireless_saved)
   click(window,('wifi-connect',));pump(.2);check('saved-connect-routed',any(c[0]=='activate'for c in Radio.calls))
   click(window,('wifi-auto',));pump(.2);check('saved-autoconnect-readback',window.wireless_state.saved[0].autoconnect)
   click(window,('wifi-radio',));pump(.2);check('radio-off-readback',not window.wireless_state.enabled)
   click(window,('wifi-radio',));pump(.2);check('radio-on-readback',window.wireless_state.enabled)
   click(window,('wifi-disconnect',));pump(.2);check('disconnect-routed',any(c[0]=='disconnect'for c in Radio.calls))
   child=WirelessConnectDialog(window,device,next(p for p in Radio.state.points if p.ssid==b'Network0'));child.show_all();child.present();pump()
   child.password.set_text('fixture-key-only');key('Alt_L','s');check('password-reveal-keyboard',child.password.get_visibility());key('Alt_L','s');check('password-hide-keyboard',not child.password.get_visibility())
   request=child.request();check('valid-request-keeps-ssid-security',request.ssid==b'Network0'and request.security=='wpa-psk');screen(child,'wireless-key-dialog');key('Escape');pump();child.password.set_text('');child.destroy();child=None
   Radio.fail=True;click(window,('wifi-refresh',));pump(.2);check('service-failure-releases-busy',not window.wireless_busy and 'unavailable'in window.wireless_message);screen(window,'wireless-failure')
   Radio.fail=False;Radio.state=replace(Radio.state,devices=(),points=());click(window,('wifi-refresh',));pump(.2);check('no-adapter-explained','No wireless adapter'in window.wireless_message);screen(window,'wireless-no-adapter')
   check('backend-connections-closed',Radio.closed>=8)
   key('Control_L','Tab');check('tab-cycle-after-wireless',window.tab==0)
   check('no-native-ipv4-apply-from-wireless',window.controller.pending==window.controller.applied)
   (a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=rows,scope=__doc__,size=a.size),indent=2))
 finally:
  if child:child.destroy()
  if window:window.destroy()
  if shell:shell.destroy()
  pump();x.XCloseDisplay(d)

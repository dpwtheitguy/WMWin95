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
   from threading import Event
   from win95lx.control_panel.network_preferences import NetworkError
   from win95lx.control_panel.wireless import row_identity
   def wait(test):
    end=time.monotonic()+5
    while not test():
     assert time.monotonic()<end,('wait timeout',window.wireless_message)
     pump(.01)
   original=Radio.snapshot;gate=Event();started=Event();mode={'block':False,'fail':False};requests=[]
   def snapshot(backend,scan=False):
    requests.append(scan)
    if scan:
     started.set()
     while mode['block']and not gate.is_set():
      if backend.cancel_event.wait(.02):raise NetworkError('The wireless search was cancelled.')
     if mode['fail']:raise NetworkError('The wireless search timed out. Choose Refresh to try again.')
    return original(backend,False)
   Radio.snapshot=snapshot
   click(window,('wifi-row',0));key('End');chosen=row_identity(window.wireless_rows()[window.wireless_selected])
   mode['block']=True;key('F5');wait(lambda:started.is_set())
   check('search-message-and-busy',window.wireless_busy and 'Searching'in window.wireless_message)
   check('refresh-disabled-while-searching',('wifi-refresh',)not in [act for rect,act in window.hits])
   beats=[];timer=GLib.timeout_add(20,lambda:beats.append(time.monotonic())or True)
   before=len(requests);key('F5');key('F5');pump(.15)
   check('repeated-refresh-does-not-queue-scans',len(requests)==before)
   check('ui-heartbeat-during-search',len(beats)>=4);GLib.source_remove(timer)
   screen(window,'searching')
   click(window,('tab',0));check('tabs-usable-during-search',window.tab==0);click(window,('tab',3))
   Radio.state=replace(Radio.state,points=tuple(reversed(Radio.state.points)));gate.set();wait(lambda:not window.wireless_busy)
   check('selection-survives-reorder',row_identity(window.wireless_rows()[window.wireless_selected])==chosen)
   check('search-completes-with-count','12 wireless networks found.'==window.wireless_message);screen(window,'completed')
   retained=window.wireless_state;mode['block']=False;mode['fail']=True;key('F5');wait(lambda:not window.wireless_busy)
   check('timeout-retains-previous-results',window.wireless_state==retained and 'timed out'in window.wireless_message);screen(window,'timeout')
   mode['fail']=False;key('Alt_L','r');wait(lambda:not window.wireless_busy)
   check('mnemonic-retry-succeeds','networks found'in window.wireless_message)
   Radio.state=replace(Radio.state,points=());key('F5');wait(lambda:not window.wireless_busy)
   check('empty-results-explained','No wireless networks found'in window.wireless_message);screen(window,'empty')
   Radio.state=replace(retained,enabled=False);key('F5');wait(lambda:not window.wireless_busy)
   check('radio-off-does-not-enable-stale-network-connect',('wifi-connect',)not in [act for rect,act in window.hits])
   check('radio-off-explained','Wireless is off'in window.wireless_message);screen(window,'radio-off')
   Radio.state=replace(Radio.state,hardware_enabled=False);key('F5');wait(lambda:not window.wireless_busy)
   check('hardware-block-explained','hardware switch'in window.wireless_message)
   Radio.state=replace(Radio.state,devices=());key('F5');wait(lambda:not window.wireless_busy)
   check('adapter-missing-explained',window.wireless_message=='No wireless adapter was found.');screen(window,'no-adapter')
   Radio.state=replace(Radio.state,devices=(device,),enabled=True,hardware_enabled=True);key('F5');wait(lambda:not window.wireless_busy)
   click(window,('wifi-view',));before=len(requests);key('F5');wait(lambda:not window.wireless_busy)
   check('saved-refresh-does-not-scan',requests[before:]==[False]and window.wireless_saved)
   check('saved-count-correct',window.wireless_message=='1 saved network.')
   click(window,('wifi-view',))
   # All color presets use the same existing Cairo controls/status band.
   from win95lx.control_panel.theme_appearance import appearance,DEFAULT_COLORS
   from copy import deepcopy
   library=json.loads((a.assets/'themes-library.json').read_text())['themes']
   custom=deepcopy(DEFAULT_COLORS);custom.update(ButtonFace=[83,103,121],Window=[241,229,183],ButtonText=[231,207,178])
   cases=[('Stock',DEFAULT_COLORS)]+[(name,v['colors'])for name,v in library.items()]+[('Custom',custom)]
   def pixel(px,py):
    xx,yy=window.get_position();pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),xx+px,yy+py,1,1);return tuple(pb.get_pixels()[:3])
   for i,(name,colors)in enumerate(cases):
    appearance.update('colors',colors);window.wireless_message='Searching for wireless networks...';window.area.queue_draw();pump()
    check(name+' status band follows theme',pixel(20,411)==tuple(appearance.display_color('ButtonFace')))
    check(name+' list follows theme',pixel(334,221)==tuple(appearance.display_color('Window')))
    screen(window,'theme-%02d'%i)
   mode['block']=True;gate.clear();started.clear();key('F5');wait(lambda:started.is_set());before=Radio.closed
   key('Escape');wait(lambda:window.closed);wait(lambda:Radio.closed>before)
   check('close-cancels-pending-search',window.wireless_cancel.is_set())
   check('no-native-network-edits',window.controller.pending==window.controller.applied)
   (a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=rows,size=a.size,scope='Owned XTest and synthetic radio. Not hardware/normal-session authorization or native Win95 wireless parity.'),indent=2))
 finally:
  if window and not window.closed:window.destroy()
  if shell:shell.destroy()
  pump();x.XCloseDisplay(d)

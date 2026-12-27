#!/usr/bin/env python3
"""Actual GTK/Cairo system-role pixels and pending-state theme retention.

No native Windows pixel claim. Never connects or writes real network settings.
"""
import json,sys,time
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch


def run(a):
 sys.path.insert(0,str(a.source))
 import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk
 from win95lx.shell.app import Shell
 from win95lx.apps.network import NetworkWindow
 from win95lx.apps.wireless import WirelessConnectDialog
 from win95lx.control_panel.network_preferences import NetworkState
 from win95lx.control_panel.theme_appearance import appearance,DEFAULT_COLORS
 def pump(delay=.08):
  end=time.monotonic()+delay
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.004)
  Gdk.Display.get_default().sync()
 def pixel(window,x,y):
  xx,yy=window.get_position();pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),xx+int(x),yy+int(y),1,1);return list(pb.get_pixels()[:3])
 def sample(widget,owner,role):
  w=widget.get_allocation();xx,yy=widget.translate_coordinates(owner,max(4,w.width-10),max(4,w.height//2))
  actual=pixel(owner,xx,yy);expected=list(appearance.display_color(role));assert actual==expected,(role,actual,expected)
 def capture(window,name):
  xx,yy=window.get_position();ww,hh=window.get_size();root=Gdk.get_default_root_window();p=Gdk.pixbuf_get_from_window(root,xx,yy,min(ww,root.get_width()-xx),min(hh,root.get_height()-yy));p.savev(str(a.output/(name+'.png')),'png',[],[])
 class Inventory:
  def preferences(self):return NetworkState('theme-fixture')
 shell=window=dialog=None;rows=[]
 old=deepcopy(appearance.values['colors'])
 try:
  with patch('win95lx.shell.app.is_development_guest',return_value=False):shell=Shell(a.assets)
  shell.disconnect_by_func(Gtk.main_quit);shell.show_all();window=NetworkWindow(shell,Inventory());window.show_all();pump(.2)
  window.tab=3;window.wireless_message='Theme validation fixture';window.area.queue_draw();window.present();pump()
  themes=json.loads((a.assets/'themes-library.json').read_text())['themes']
  custom=deepcopy(DEFAULT_COLORS);custom.update(ButtonFace=[83,103,121],ButtonText=[231,207,178],Window=[241,229,183],WindowText=[43,31,59],ActiveTitle=[72,29,81],TitleText=[211,245,215],Hilight=[31,75,149],HilightText=[251,213,171])
  cases=[(name,data['colors'])for name,data in themes.items()]+[('Custom contrast',custom)]
  dialog=WirelessConnectDialog(window,'/org/freedesktop/NetworkManager/Devices/3');dialog.show_all();dialog.name.set_text('Pending network');dialog.password.set_text('fixture-key-only');dialog.present();pump()
  for index,(name,colors)in enumerate(cases):
   appearance.update('colors',colors);pump()
   assert dialog.name.get_text()=='Pending network'and dialog.password.get_text()=='fixture-key-only'and not dialog.password.get_visibility()
   sample(dialog.password,dialog,'Window');sample(dialog.get_widget_for_response(Gtk.ResponseType.CANCEL),dialog,'ButtonFace')
   assert pixel(dialog,2,2)==list(appearance.display_color('ButtonFace'))
   capture(dialog,f'{index:02d}-live-key')
   dialog.destroy();dialog=WirelessConnectDialog(window,'/org/freedesktop/NetworkManager/Devices/3');dialog.show_all();dialog.name.set_text('Pending network');dialog.password.set_text('fixture-key-only');dialog.present();pump()
   sample(dialog.password,dialog,'Window');sample(dialog.get_widget_for_response(Gtk.ResponseType.CANCEL),dialog,'ButtonFace');capture(dialog,f'{index:02d}-fresh-key')
   window.present();window.area.queue_draw();pump()
   assert pixel(window,20,411)==list(appearance.display_color('ButtonFace'))
   assert pixel(window,334,221)==list(appearance.display_color('Window'))
   capture(window,f'{index:02d}-wireless-page');dialog.present();pump()
   rows.append(dict(theme=name,passed=True,checks=7))
   (a.output/'progress.json').write_text(json.dumps(rows,indent=2))
  (a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=rows,size=a.size,scope=__doc__),indent=2))
 finally:
  if dialog:dialog.password.set_text('');dialog.destroy()
  if window:window.destroy()
  if shell:shell.destroy()
  appearance.update('colors',old);pump()

#!/usr/bin/env python3
"""Ten targeted popup/Minesweeper/Notepad theme fixes on an owned display.

Expected system-role pixels and real input. Stock Linux before/after capture is
regression evidence only, not original-Windows pixel acceptance.
"""
import ctypes as C,json,sys,time
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch

def run(a):
 sys.path.insert(0,str(a.source))
 import gi;gi.require_version('Gtk','3.0');gi.require_version('GdkX11','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GLib,GdkX11
 from win95lx.shell.app import Shell
 from win95lx.apps.network import NetworkWindow
 from win95lx.apps.choice_dialog import ChoicePopup
 from win95lx.apps.gtk_controls import TextPromptDialog
 from win95lx.control_panel.network_preferences import NetworkState
 from win95lx.control_panel.theme_appearance import appearance,DEFAULT_COLORS
 baseline=(Path(__file__).parent/'baseline-only').exists()
 x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None)
 x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p];x.XStringToKeysym.argtypes=[C.c_char_p];x.XStringToKeysym.restype=C.c_ulong;x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
 t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 def pump(delay=.07):
  end=time.monotonic()+delay
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.003)
 def key(*names):
  codes=[x.XKeysymToKeycode(d,x.XStringToKeysym(n.encode()))for n in names]
  for c in codes:t.XTestFakeKeyEvent(d,c,1,0)
  for c in reversed(codes):t.XTestFakeKeyEvent(d,c,0,0)
  x.XFlush(d);pump()
 def snap(w,name):
  pump();ox,oy=w.get_position();ww,hh=w.get_size();pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),ox,oy,ww,hh);pb.savev(str(a.output/(name+'.png')),'png',[],[])
 def rgb(w,xx,yy):
  ox,oy=w.get_position();pb=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),ox+xx,oy+yy,1,1);return list(pb.get_pixels()[:3])
 rows=[];errors=[]
 def check(name,ok,**detail):
  rows.append(dict(name=name,passed=bool(ok),**detail));(a.output/'progress.json').write_text(json.dumps(rows,indent=2));assert ok,(name,detail)
 def role(w,xx,yy,expected,name):check(name,rgb(w,xx,yy)==list(appearance.display_color(expected)),actual=rgb(w,xx,yy),expected=list(appearance.display_color(expected)))
 def contains(w,rect,expected):
  ox,oy=w.get_position();xx,yy,ww,hh=rect;p=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),ox+xx,oy+yy,ww,hh);data=p.get_pixels();stride=p.get_rowstride();channels=p.get_n_channels();wanted=bytes(appearance.display_color(expected));return any(data[y*stride+z*channels:y*stride+z*channels+3]==wanted for y in range(hh)for z in range(ww))
 class Inventory:
  def preferences(self):return NetworkState('theme-fixture')
 old=deepcopy(appearance.values['colors']);shell=parent=popup=mine=note=None
 try:
  with patch('win95lx.shell.app.is_development_guest',return_value=False):shell=Shell(a.assets)
  shell.disconnect_by_func(Gtk.main_quit);shell.show_all();parent=NetworkWindow(shell,Inventory());parent.show_all();pump(.2)
  shell.launch_accessory('winmine');mine=shell.accessory_windows['winmine'];pump()
  themes=json.loads((a.assets/'themes-library.json').read_text())['themes'];custom=deepcopy(DEFAULT_COLORS);custom.update(WindowFrame=[29,31,37],Window=[241,229,183],WindowText=[43,31,59],Hilight=[31,75,149],HilightText=[251,213,171],ButtonFace=[83,103,121],ButtonText=[231,207,178],ActiveTitle=[72,29,81],TitleText=[211,245,215])
  cases=[('stock',themes['Windows Default']['colors']),('nature',themes['Nature (high color)']['colors']),('sports',themes['Sports (256 color)']['colors']),('contrast',custom)]
  if baseline:cases=cases[:1]
  for tag,colors in cases:
   appearance.update('colors',themes['Windows Default']['colors']);parent.present();pump();count=len(appearance.listeners);answers=[]
   popup=ChoicePopup(parent,(28,88,180,21),('Alpha','Beta','Gamma'),1,answers.append);pump();appearance.update('colors',colors);pump()
   role(popup,0,0,'WindowFrame',tag+'-01-popup-border');role(popup,174,37,'Window',tag+'-02-popup-background');role(popup,174,17,'Hilight',tag+'-03-popup-selection')
   check(tag+'-04-popup-selected-text',contains(popup,(3,14,50,13),'HilightText'));check(tag+'-05-popup-normal-text',contains(popup,(3,1,50,13),'WindowText'))
   check(tag+'-popup-live-selection-retained',popup.value==1);snap(popup,tag+'-popup');key('Down');key('Return');pump();check(tag+'-popup-commit-once',answers==[2]);popup=None
   check(tag+'-popup-listener-cleaned',len(appearance.listeners)==count)
   for kind in ('custom','times'):
    def interact(kind=kind):
     try:
      dialog=next(w for w in Gtk.Window.list_toplevels()if isinstance(w,Gtk.Dialog)and w.get_title()==('Custom Field'if kind=='custom'else'Best Times'))
      appearance.update('colors',colors);pump();width,_=dialog.get_size()
      role(dialog,width-65,8,'ActiveTitle',tag+'-06-'+kind+'-caption');check(tag+'-06-'+kind+'-caption-text',contains(dialog,(5,3,90,16),'TitleText'))
      if kind=='custom':
       role(dialog,130,48,'Window',tag+'-07-entry-background');check(tag+'-07-label-text',contains(dialog,(13,36,60,13),'ButtonText'))
       check(tag+'-08-selected-text',contains(dialog,(81,35,12,13),'HilightText'));check(tag+'-08-selection-fill',contains(dialog,(81,35,12,13),'Hilight'))
       snap(dialog,tag+'-custom');key('End');role(dialog,81+mine.font.width(str(mine.custom[1])),35,'WindowText',tag+'-08-caret')
      else:
       role(dialog,21,35,'ButtonFace',tag+'-09-score-group-background');check(tag+'-09-score-ink',contains(dialog,(24,54,90,13),'ButtonText'));snap(dialog,tag+'-times')
      key('Escape')
     except Exception as e:
      errors.append(repr(e))
      for w in Gtk.Window.list_toplevels():
       if isinstance(w,Gtk.Dialog):w.response(Gtk.ResponseType.CANCEL)
     return False
    mine.present();pump();count=len(appearance.listeners);GLib.timeout_add(180,interact);result=mine.game_dialog(kind);check(tag+'-'+kind+'-cancel-preserves-result',result is None and not errors);check(tag+'-'+kind+'-listener-cleaned',len(appearance.listeners)==count)
   if not baseline:
    shell.launch_accessory('notepad');note=shell.accessory_windows['notepad'];note.buffer.set_text('needle hay needle');note.buffer.place_cursor(note.buffer.get_start_iter());note.present();pump()
    def find_input(cancel=False):
     try:
      dialog=next(w for w in Gtk.Window.list_toplevels()if isinstance(w,TextPromptDialog)and w.get_title()=='Find')
      key('Control_L','a')
      for ch in ('d','r','a','f','t')if cancel else('n','e','e','d','l','e'):key(ch)
      appearance.update('colors',colors);pump();check(tag+'-10-find-pending-retained',dialog.entry.get_text()==('draft'if cancel else'needle'));snap(dialog,tag+'-find'+('-cancel'if cancel else''));key('Escape'if cancel else'Return')
     except Exception as e:
      errors.append(repr(e))
      for w in Gtk.Window.list_toplevels():
       if isinstance(w,TextPromptDialog):w.response(Gtk.ResponseType.CANCEL)
     return False
    count=len(appearance.listeners);GLib.timeout_add(180,find_input);note.find();selection=note.buffer.get_selection_bounds();check(tag+'-10-find-effect',note.find_text=='needle'and len(selection)==2 and note.buffer.get_text(*selection,True)=='needle'and not errors)
    note.find_next();selection=note.buffer.get_selection_bounds();check(tag+'-10-repeat-find-next',selection[0].get_offset()==11)
    GLib.timeout_add(180,lambda:find_input(True));note.find();check(tag+'-10-cancel-retains-search',note.find_text=='needle'and not errors);check(tag+'-10-listener-cleaned',len(appearance.listeners)==count);note.destroy();note=None
  import os,stat
  runtime=Path(os.environ['XDG_RUNTIME_DIR']);check('private-runtime-0700',runtime.name=='XDG_RUNTIME_DIR'and stat.S_IMODE(runtime.stat().st_mode)==0o700)
  check('private-session-bus',bool(os.environ.get('DBUS_SESSION_BUS_ADDRESS'))and'/run/user/'not in os.environ['DBUS_SESSION_BUS_ADDRESS'])
  (a.output/'isolation.json').write_text(json.dumps({name:os.environ.get(name)for name in('HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR','DBUS_SESSION_BUS_ADDRESS')},indent=2)+'\n')
  root=Gdk.get_default_root_window();check('actual-resolution',(root.get_width(),root.get_height())==tuple(map(int,a.size.split('x'))));(a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=rows,size=a.size,scope=__doc__,baseline=baseline),indent=2))
 finally:
  if popup:popup.destroy()
  for w in Gtk.Window.list_toplevels():
   if isinstance(w,Gtk.Dialog):w.destroy()
  for w in(note,mine,parent,shell):
   if w:w.destroy()
  appearance.update('colors',old);pump();x.XCloseDisplay(d)

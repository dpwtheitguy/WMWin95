#!/usr/bin/env python3
"""Physical heading hover and held-button menu ownership regression."""
import argparse,ctypes as C,ctypes.util,json,os,sys,time,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 import gi;gi.require_foreign('cairo')
 from win95lx.shell.app import Shell,Gtk,Gdk
 from check_menu_seams import flush_draws
 assert Gdk.Display.get_default().get_name()==os.environ['DISPLAY'] and 'X11' in type(Gdk.Display.get_default()).__name__
 x=C.CDLL(ctypes.util.find_library('X11'));xt=C.CDLL(ctypes.util.find_library('Xtst'));x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;x.XSync.argtypes=[C.c_void_p,C.c_int];x.XCloseDisplay.argtypes=[C.c_void_p];x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
 xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];xt.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];xt.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];display=x.XOpenDisplay(os.environ['DISPLAY'].encode())
 def settle():flush_draws(Gtk)
 def motion(px,py):xt.XTestFakeMotionEvent(display,0,px,py,0);x.XSync(display,False);settle()
 def button(down):xt.XTestFakeButtonEvent(display,1,down,0);x.XSync(display,False);settle()
 def click(px,py):motion(px,py);button(True);button(False)
 def alt_edit():
  alt=x.XKeysymToKeycode(display,Gdk.KEY_Alt_L);e=x.XKeysymToKeycode(display,Gdk.KEY_e)
  for code,down in ((alt,1),(e,1),(e,0),(alt,0)):xt.XTestFakeKeyEvent(display,code,down,0)
  x.XSync(display,False);settle()
 def capture(name):
  settle();r=Gdk.get_default_root_window();Gdk.pixbuf_get_from_window(r,0,0,r.get_width(),r.get_height()).savev(str(a.output/(name+'.png')),'png',[],[])
 checks=[]
 with TemporaryDirectory() as home,patch('pathlib.Path.home',return_value=Path(home)):
  shell=Shell(ROOT/'private/shell-assets');shell.show_all();settle();shell.launch_accessory('calc');window=shell.accessory_windows['calc'];window.move(88,88);window.present();window.get_window().focus(Gdk.CURRENT_TIME);settle()
  def point(index):
   item=window.menu_bar.get_children()[index];px,py=item.translate_coordinates(window,0,0);wx,wy=window.get_position();return wx+px+8,wy+py+8
  def visible(name):return [key for key,menu in window.menus.items() if menu.get_mapped()]==[name]
  try:
   window.press('7');before=window.calculator.display
   click(*point(0));assert visible('edit');motion(*point(1));capture('hover-view');assert visible('view'),'Moving from open Edit to View did not switch popup'
   motion(*point(2));capture('hover-help');assert visible('help');motion(*point(0));assert visible('edit');assert window.calculator.display==before
   checks.append('Open Edit then move without clicking across View, Help and back: exactly one corresponding popup')
   window.menus['edit'].popdown();window.menu_bar.cancel();settle()
   alt_edit();assert visible('edit');motion(*point(1));assert visible('view');motion(*point(2));assert visible('help');window.menus['help'].popdown();window.menu_bar.cancel();settle()
   checks.append('Physical Alt+E keyboard opening also switches immediately when pointer moves across headings')
   with patch.object(window,'message') as message:
    # Callback slots were bound at construction, so observe the actual Help callback through its message effect.
    motion(*point(0));button(True);assert visible('edit');motion(*point(1));assert visible('view');motion(*point(2));assert visible('help')
    menu=window.menus['help'];ox,oy=menu.get_window().get_origin()[-2:];motion(ox+35,oy+10);button(False);settle();assert message.call_count==1,message.call_count;assert not any(m.get_mapped() for m in window.menus.values())
   checks.append('Hold primary button on Edit, slide across View/Help and into Help Topics, release: one callback and all popups closed')
   with patch.object(window,'message') as message:
    motion(*point(0));button(True);motion(*point(2));assert visible('help');motion(500,420);button(False);settle();assert message.call_count==0;assert not any(m.get_mapped() for m in window.menus.values())
   assert window.calculator.display==before
   checks.append('Held heading drag released outside cancels without invoking a menu action or changing calculation')
  finally:
   button(False);window.destroy();shell.disconnect_by_func(Gtk.main_quit);shell.destroy();x.XCloseDisplay(display)
 import win95lx.apps.calculator as module
 report={'checks':checks,'failed':0,'source':module.__file__,'source_sha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()};(a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()

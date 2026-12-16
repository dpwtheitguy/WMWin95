#!/usr/bin/env python3
"""Physical Calculator menu-to-native-dialog close/focus/grab regression."""
import argparse,ctypes as C,ctypes.util,json,os,sys,time,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 import gi;gi.require_foreign('cairo');gi.require_version('GdkX11','3.0')
 from win95lx.shell.app import Shell,Gtk,Gdk,GLib
 from gi.repository import GdkX11
 from check_menu_seams import flush_draws
 assert Gdk.Display.get_default().get_name()==os.environ['DISPLAY'] and 'X11' in type(Gdk.Display.get_default()).__name__
 x=C.CDLL(ctypes.util.find_library('X11'));xt=C.CDLL(ctypes.util.find_library('Xtst'));x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;x.XSync.argtypes=[C.c_void_p,C.c_int];x.XCloseDisplay.argtypes=[C.c_void_p];x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint;x.XGetInputFocus.argtypes=[C.c_void_p,C.POINTER(C.c_ulong),C.POINTER(C.c_int)]
 xt.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];xt.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];display=x.XOpenDisplay(os.environ['DISPLAY'].encode())
 def settle():flush_draws(Gtk)
 def click(px,py):
  xt.XTestFakeMotionEvent(display,0,px,py,0);xt.XTestFakeButtonEvent(display,1,1,0);xt.XTestFakeButtonEvent(display,1,0,0);x.XSync(display,False);settle()
 def key(name):
  code=x.XKeysymToKeycode(display,Gdk.keyval_from_name(name));xt.XTestFakeKeyEvent(display,code,1,0);xt.XTestFakeKeyEvent(display,code,0,0);x.XSync(display,False)
 def descendants(widget):
  yield widget
  if isinstance(widget,Gtk.Container):
   for child in widget.get_children():yield from descendants(child)
 checks=[];errors=[];observed=[]
 with TemporaryDirectory() as home,patch('pathlib.Path.home',return_value=Path(home)):
  shell=Shell(ROOT/'private/shell-assets');shell.show_all();settle();shell.launch_accessory('calc');window=shell.accessory_windows['calc'];window.move(88,88);window.present();window.get_window().focus(Gdk.CURRENT_TIME);window.press('7');settle();before=window.calculator.display
  try:
   for index,(menu_name,item_name,close_mode) in enumerate((('help','Help Topics','Escape'),('view','Scientific','OK'),('help','Help Topics','Close'))):
    heading=window.menu_bar.get_children()[('edit','view','help').index(menu_name)];wx,wy=window.get_position();hx,hy=heading.translate_coordinates(window,0,0);click(wx+hx+8,wy+hy+8);menu=window.menus[menu_name];assert menu.get_mapped();item=window.menu_items[item_name];ix,iy=item.translate_coordinates(menu,0,0);mx,my=menu.get_window().get_origin()[-2:]
    deadline=time.monotonic()+3
    def interact():
     dialog=next((top for top in Gtk.Window.list_toplevels() if isinstance(top,Gtk.Dialog) and top.get_visible() and top.get_transient_for() is window),None)
     if dialog is None:
      if time.monotonic()<deadline:return True
      errors.append('No modal explanation dialog appeared');return False
     try:
      assert not isinstance(dialog,Gtk.MessageDialog) and not dialog.get_decorated()
      widgets=list(descendants(dialog));assert any(isinstance(widget,Gtk.DrawingArea) for widget in widgets),'Native Cairo canvas is missing'
      buttons=[widget for widget in widgets if isinstance(widget,Gtk.Button)];assert {'OK','Close'}<={button.get_accessible().get_name() for button in buttons}
      gx,gy=dialog.get_position();width,height=dialog.get_size();pix=Gdk.pixbuf_get_from_window(dialog.get_window(),0,0,width,height);pix.savev(str(a.output/(str(index)+'-'+item_name.replace(' ','-')+'.png')),'png',[],[])
      observed.append({'item':item_name,'title':dialog.get_title(),'size':[width,height],'close':close_mode,'native_canvas':True})
      if close_mode=='Escape':key('Escape')
      else:
       button=next(button for button in buttons if button.get_accessible().get_name()==close_mode);bx,by=button.translate_coordinates(dialog,0,0);allocation=button.get_allocation();click(gx+bx+allocation.width//2,gy+by+allocation.height//2)
     except BaseException as error:errors.append(__import__('traceback').format_exc());dialog.response(Gtk.ResponseType.CANCEL)
     return False
    GLib.timeout_add(100,interact)
    click(mx+ix+30,my+iy+item.get_allocated_height()//2);settle()
    assert not errors,errors;assert len(observed)==index+1
    assert not any(popup.get_mapped() for popup in window.menus.values());assert Gtk.grab_get_current() is None
    focus=C.c_ulong();revert=C.c_int();x.XGetInputFocus(display,C.byref(focus),C.byref(revert));assert focus.value==window.get_window().get_xid(),(focus.value,window.get_window().get_xid())
    assert window.calculator.display==before
    checks.append(item_name+' opens the shared native canvas; '+close_mode+' closes it, restores Calculator X focus and leaves no menu/modal grab or arithmetic change')
  finally:
   window.destroy();shell.disconnect_by_func(Gtk.main_quit);shell.destroy();x.XCloseDisplay(display)
 import win95lx.apps.calculator as module
 report={'checks':checks,'dialogs':observed,'failed':0,'source':module.__file__,'source_sha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),'scope':'Shared original-art native explanation dialog, real pointer/keyboard close and focus/grab; full WinHelp and Scientific remain incomplete.'}
 (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()

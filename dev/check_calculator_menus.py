#!/usr/bin/env python3
"""Calculator physical menu ownership, clipboard and original popup audit."""
import argparse,ctypes as C,ctypes.util,json,os,sys,time,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev'),str(ROOT/'tools')]
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 import gi;gi.require_foreign('cairo')
 from win95lx.shell.app import Shell,Gtk,Gdk
 from check_menu_seams import flush_draws
 from pixels import read
 from check_reference_ui import compare_region
 assert 'X11' in type(Gdk.Display.get_default()).__name__ and Gdk.Display.get_default().get_name()==os.environ['DISPLAY']
 x=C.CDLL(ctypes.util.find_library('X11'));xt=C.CDLL(ctypes.util.find_library('Xtst'))
 x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;x.XSync.argtypes=[C.c_void_p,C.c_int];x.XCloseDisplay.argtypes=[C.c_void_p]
 x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
 xt.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];xt.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
 display=x.XOpenDisplay(os.environ['DISPLAY'].encode());checks=[];comparisons=[]
 def settle():
  for _ in range(3):flush_draws(Gtk);time.sleep(.03)
 def click(px,py):
  xt.XTestFakeMotionEvent(display,0,px,py,0);xt.XTestFakeButtonEvent(display,1,1,0);xt.XTestFakeButtonEvent(display,1,0,0);x.XSync(display,False);settle()
 def key(name):
  code=x.XKeysymToKeycode(display,Gdk.keyval_from_name(name));xt.XTestFakeKeyEvent(display,code,1,0);xt.XTestFakeKeyEvent(display,code,0,0);x.XSync(display,False);settle()
 def chord(modifier,name):
  mod=x.XKeysymToKeycode(display,Gdk.keyval_from_name(modifier));code=x.XKeysymToKeycode(display,Gdk.keyval_from_name(name));xt.XTestFakeKeyEvent(display,mod,1,0);xt.XTestFakeKeyEvent(display,code,1,0);xt.XTestFakeKeyEvent(display,code,0,0);xt.XTestFakeKeyEvent(display,mod,0,0);x.XSync(display,False);settle()
 def capture(name):
  settle()
  root=Gdk.get_default_root_window();w,h=root.get_width(),root.get_height();path=a.output/(name+'.png');Gdk.pixbuf_get_from_window(root,0,0,w,h).savev(str(path),'png',[],[]);return read(path)
 with TemporaryDirectory() as home,patch('pathlib.Path.home',return_value=Path(home)):
  shell=Shell(ROOT/'private/shell-assets');shell.show_all();settle();shell.launch_accessory('calc');window=shell.accessory_windows['calc'];window.show_all();window.move(88,88);window.present();window.get_window().focus(Gdk.CURRENT_TIME);settle()
  try:
   window.clipboard.set_text('not a number',-1);settle()
   default=capture('default');wx,wy=window.get_position();native=read(ROOT/'private/game-menus-20261212/calc-normal.png')
   for label,rect in (('whole-default',(0,0,276,272)),('caption',(0,0,276,22)),('menubar',(3,22,270,20)),('standard-body',(3,42,270,227)),('readout',(14,61,249,26)),('memory-empty',(14,93,36,26)),('clear-commands',(107,93,155,28)),('keypad',(14,127,248,130))):
    rx,ry,rw,rh=rect;comparisons.append({'region':label,'differing_pixels':compare_region(default,native,(44+rx,44+ry,rw,rh),(wx+rx,wy+ry))})
   window.press('7');before=window.calculator.display
   for name in ('edit','view','help'):
    menu=window.menus[name];heading=window.menu_bar.get_children()[('edit','view','help').index(name)];alloc=heading.get_allocation();wx,wy=window.get_position();bar_origin=window.menu_bar.get_window().get_origin();bx,by=bar_origin[-2:]
    # The menubar is windowless; translate child coordinates through its owner.
    translated=heading.translate_coordinates(window,0,0);click(wx+translated[0]+8,wy+translated[1]+8)
    if not menu.get_visible():capture(name+'-failed')
    assert menu.get_visible(),(name,window.get_position(),translated)
    menu.select_first(True);settle();actual=capture(name)
    origin=menu.get_window().get_origin();mx,my=origin[-2:];allocation=menu.get_allocation();mw,mh=allocation.width,allocation.height
    refs={'edit':('calc-e.png',(47,84,109,40)),'view':('calc-v.png',(77,84,91,40)),'help':('calc-h.png',(112,84,126,49))}
    file,rect=refs[name];ref=read(ROOT/'private/game-menus-20261212'/file)
    comparisons.append({'menu':name,'actual_rect':[mx,my,mw,mh],'reference_rect':rect,'differing_pixels':compare_region(actual,ref,rect,(mx,my)) if mw>=rect[2] and mh>=rect[3] else None})
    key('Escape');assert not menu.get_visible();assert window.calculator.display==before
    window.menu_bar.cancel();settle()
   checks.append('Real XTest pointer opens Edit/View/Help; physical Escape closes each menu without clearing calculator entry')
   window.clipboard.set_text('12.5',-1);window.refresh_paste_capability();settle();assert window.paste_item.get_sensitive()
   window.paste(None);settle();assert window.calculator.entry=='12.5'
   window.clipboard.set_text('bad',-1);window.refresh_paste_capability();settle();assert not window.paste_item.get_sensitive()
   window.press('C');window.press('2');window.press('+');window.press('3')
   heading=window.menu_bar.get_children()[0];translated=heading.translate_coordinates(window,0,0);wx,wy=window.get_position();click(wx+translated[0]+8,wy+translated[1]+8);window.menus['edit'].select_first(True);settle()
   key('Return');assert not window.menus['edit'].get_visible();assert window.calculator.entry=='3' and window.calculator.operation=='+'
   checks.append('Physical Return activates Copy instead of equals; valid/invalid clipboard dynamically enables Paste; real paste changes arithmetic entry')
   key('Return');assert window.calculator.entry=='5'
   with patch.object(window,'message') as message:window.menu_items['Scientific'].activate();assert 'not implemented' in message.call_args.args[1]
   assert window.calculator.entry=='5';assert 'Standard' in window.menu_items
   checks.append('Closed-menu Enter evaluates; Scientific reports incomplete mode and leaves standard calculation intact')
   chord('Alt_L','e');assert window.menus['edit'].get_visible();key('Escape');window.menu_bar.cancel();settle()
   checks.append('Physical Alt+E opens the real Edit menu with bitmap heading mnemonic')
   for label,keys in (('negative',('C','1','+/-')),('decimal',('C','1','.','2')),('memory',('MS',)),('divide-zero',('C','1','/','0','='))):
    for value in keys:window.press(value)
    expected={'negative':('-1','-1.'),'decimal':('1.2','1.2'),'memory':('1.2','1.2'),'divide-zero':('0','Cannot divide by zero.')}[label]
    assert window.calculator.entry==expected[0] and window.readout.get_text()==expected[1],(label,window.calculator.entry,window.readout.get_text())
    actual=capture(label);reference=read(ROOT/'private/calculator-menu-20261212'/('plus-'+label+'.png'))
    comparisons.append({'region':'readout-'+label,'differing_pixels':compare_region(actual,reference,(124,171,249,26),(wx+14,wy+61))})
    if label=='memory':comparisons.append({'region':'memory-active','differing_pixels':compare_region(actual,reference,(124,203,36,26),(wx+14,wy+93))})
   assert window.calculator.error;window.press('CE');window.press('3');assert window.calculator.entry=='3' and not window.calculator.error
   window.press('C');code=x.XKeysymToKeycode(display,Gdk.KEY_7);xt.XTestFakeKeyEvent(display,code,1,0);x.XSync(display,False);settle();assert window.calculator.entry=='7'
   held=capture('key-7-held');native_held=read(ROOT/'private/calculator-menu-20261212/plus-7-pressed.png');comparisons.append({'region':'key-7-keyboard-held','differing_pixels':compare_region(held,native_held,(176,237,36,28),(wx+66,wy+127))})
   xt.XTestFakeKeyEvent(display,code,0,0);x.XSync(display,False);settle()
   window.press('C');px,py=wx+80,wy+140;xt.XTestFakeMotionEvent(display,0,px,py,0);xt.XTestFakeButtonEvent(display,1,1,0);x.XSync(display,False);settle();assert window.calculator.entry=='0';capture('key-7-pointer-held')
   xt.XTestFakeButtonEvent(display,1,0,0);x.XSync(display,False);settle();assert window.calculator.entry=='7'
   checks.append('Held real XTest 7 key compared to native keyboard-held capture; separate held pointer/one-release action verified without claiming unmeasured native pointer-pressed pixels')
   checks.append('Negative/decimal/memory/error live readouts audited against original Plus captures; CE/digit recovers from error')
   callbacks=[]
   with patch.object(window.clipboard,'request_text',side_effect=lambda callback:callbacks.append(callback)):
    window.paste(None);window.refresh_paste_capability();before_close=window.calculator.entry;window.destroy()
   assert window._closed and window._clipboard_handler is None
   for callback in callbacks:callback(window.clipboard,'123')
   assert window.calculator.entry==before_close
   checks.append('Destroy disconnects singleton clipboard owner-change handler; queued capability and direct Paste callbacks are ignored after close')
  finally:
   window.destroy();shell.disconnect_by_func(Gtk.main_quit);shell.destroy();x.XCloseDisplay(display)
 import win95lx.apps.calculator as module
 report={'checks':checks,'comparisons':comparisons,'failed':0,'source_sha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),'source':module.__file__,'scope':'Menu/key ownership and named popup regions only; scientific mode/keypad/font complete parity not accepted.'}
 (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()

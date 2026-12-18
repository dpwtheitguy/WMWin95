#!/usr/bin/env python3
"""Owned-X11 FilterKeys radio mnemonic and Cancel checks; no XKB writes."""
import os,sys,argparse,json,ctypes,ctypes.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')]
p=argparse.ArgumentParser();p.add_argument('--size',default='800x600');p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);p.add_argument('--source',default=str(ROOT/'src'));p.add_argument('--output',required=True);a=p.parse_args()
if not a.child:
 from owned_x11 import run
 run(__file__,['--source',a.source,'--output',a.output],size=a.size);sys.exit()
from owned_x11 import owns_display
assert owns_display(os.environ['DISPLAY'],a.display_pid)
sys.path.insert(0,a.source)
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_foreign('cairo')
from win95lx.shell.app import Shell,Gtk
from win95lx.apps.accessibility import AccessibilityWindow,AccessSettings
from candidate_scope import inventory
assert Path(sys.modules[AccessSettings.__module__].__file__).resolve().is_relative_to(Path(a.source).resolve())
source_before=inventory(a.source)
from win95lx.control_panel.access_preferences import AccessPreferences
from check_menu_seams import flush_draws
class Backend:
 def preferences(self):return AccessPreferences()
 def snapshot(self):raise AssertionError('No backend mutation permitted')
 def apply(self,*_):raise AssertionError('No backend mutation permitted')
shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit)
parent=AccessibilityWindow(shell,Backend(),Path.home()/'access.json');parent.show_all();w=AccessSettings(parent,'filter');w.show_all();w.present();flush_draws(Gtk)
x=ctypes.CDLL(ctypes.util.find_library('X11'));t=ctypes.CDLL(ctypes.util.find_library('Xtst'));x.XOpenDisplay.restype=ctypes.c_void_p;d=x.XOpenDisplay(None);x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p]
def key(code,down):t.XTestFakeKeyEvent(d,x.XKeysymToKeycode(d,code),down,0)
def alt(code):
 key(0xffe9,1);key(code,1);key(code,0);key(0xffe9,0);x.XFlush(d);flush_draws(Gtk)
import cairo
surface=cairo.ImageSurface(cairo.FORMAT_RGB24,*w.size);w.draw(w.area,cairo.Context(surface));surface.write_to_png(a.output+'.png')
assert 'u' not in w.command_mnemonics, 'Disabled shortcut must not register'
before=w.filter_mode;alt(ord('n'));after_n=w.filter_mode;alt(ord('o'));after_o=w.filter_mode
prior=parent.controller.pending;key(0xff1b,1);key(0xff1b,0);x.XFlush(d);flush_draws(Gtk)
result={'before':before,'after_AltN':after_n,'after_AltO':after_o,'cancel_parent_unchanged':parent.controller.pending==prior,'passed':after_n=='slow' and after_o=='bounce','source':a.source}
Path(a.output).write_text(json.dumps(result,indent=2));print(json.dumps(result));parent.destroy();shell.destroy()

assert result["passed"] and result["cancel_parent_unchanged"],result
assert inventory(a.source)==source_before,"Candidate changed during test"
Path(a.output+".source.json").write_text(json.dumps(source_before,indent=2)+"\n")

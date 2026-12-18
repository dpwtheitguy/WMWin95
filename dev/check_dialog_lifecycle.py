#!/usr/bin/env python3
"""Owned-X11 modal owner teardown and physical Save/Cancel regression checks."""
import argparse,sys,os,time,json,ctypes as C
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'dev'),str(ROOT/'tools')];from owned_x11 import run,owns_display
p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,default=ROOT/'src');p.add_argument('--output',type=Path,required=True);p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
if not a.child:a.output.mkdir(exist_ok=False);run(__file__,['--source-root',str(a.source_root.resolve()),'--output',str(a.output.resolve())],timeout=45);raise SystemExit
assert owns_display(os.environ.get('DISPLAY'),a.display_pid);sys.path[:0]=[str(a.source_root.resolve()),str(ROOT/'tools')]
import gi;gi.__path__.append(str(ROOT/'private/addremove-qa-tools/runtime/usr/lib/python3/dist-packages/gi'));gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk,GLib
from win95lx.apps import dialogs
from candidate_scope import inventory
assert Path(dialogs.__file__).resolve().is_relative_to(a.source_root.resolve())
source_before=inventory(a.source_root)
from check_menu_seams import flush_draws
Gtk.Settings.get_default().set_property('gtk-cursor-blink',False)
x=C.CDLL('libX11.so.6');t=C.CDLL('libXtst.so.6');x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None);x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint;x.XFlush.argtypes=[C.c_void_p];t.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];t.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];t.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
def key(symbol,down):t.XTestFakeKeyEvent(d,x.XKeysymToKeycode(d,symbol),down,0)
def stroke(symbol):key(symbol,True);key(symbol,False);x.XFlush(d)
def click_widget(widget,dialog):
 left,top=widget.translate_coordinates(dialog,0,0);px,py=dialog.get_position();t.XTestFakeMotionEvent(d,-1,px+left+widget.get_allocated_width()//2,py+top+widget.get_allocated_height()//2,0);t.XTestFakeButtonEvent(d,1,True,0);t.XTestFakeButtonEvent(d,1,False,0);x.XFlush(d)
def widgets(widget):
 yield widget
 if hasattr(widget,'get_children'):
  for child in widget.get_children():yield from widgets(child)
folder=Path.home()/'Documents';folder.mkdir();(folder/'existing.txt').write_text('unchanged');results=[]
filters=(('Text Documents',('*.txt',),'.txt'),('All Files',('*',),''))
def case(name,kind,action):
 owner=Gtk.Window(title='Lifecycle owner');owner.dialog_assets=ROOT/'private/shell-assets';owner.set_default_size(580,400);owner.move(80,65);owner.show_all();flush_draws(Gtk);state={'id':name,'fallback':False};seen=[];fallback=[0]
 def inspect():
  live=[window for window in Gtk.Window.list_toplevels()if isinstance(window,Gtk.Dialog)and window.get_visible()and window.get_mapped()]
  if not live:return True
  dialog=live[-1];seen.append(dialog);state['destroy_with_parent']=dialog.get_destroy_with_parent();state['size']=list(dialog.get_size());Gdk.pixbuf_get_from_window(dialog.get_window(),0,0,*dialog.get_size()).savev(str(a.output/(name+'.png')),'png',[],[])
  if action=='destroy':
   owner.destroy()
   def rescue():
    state['fallback']=True;state['orphan_visible_before_fallback']=dialog.get_visible();state['orphan_grab_before_fallback']=Gtk.grab_get_current()is dialog;dialog.response(Gtk.ResponseType.NONE);return False
   fallback[0]=GLib.timeout_add(350,rescue)
  elif action=='save':
   file=dialog;file.filename.grab_focus();key(0xffe3,True);stroke(ord('a'));key(0xffe3,False)
   for char in 'saved':stroke(ord(char))
   stroke(0xff0d)
  elif action=='ok':
   button=next(widget for widget in widgets(dialog)if isinstance(widget,Gtk.Button)and widget.get_accessible().get_name()=='OK');click_widget(button,dialog)
  else:stroke(0xff1b if action=='escape'else 0xff0d)
  return False
 poll=GLib.timeout_add(40,inspect)
 try:
  with patch('win95lx.sound.notify'):
   if kind in ('file-save','file-open'):
    dialog=dialogs.FileDialog(owner,folder,filters,kind=='file-save','Untitled'if kind=='file-save'else'*.txt');dialog.get_content_area().show_all()
    try:response=dialogs.run_dialog(dialog);path=dialog.path
    finally:dialog.destroy()
    state['path']=str(path.name)if path else None
    if action=='save':assert response==Gtk.ResponseType.OK and path==folder/'saved.txt';path.write_text('saved by consuming app')
    elif action=='escape':assert response==Gtk.ResponseType.CANCEL and path is None
   else:
    namespace=kind=='namespace';response=dialogs.message_box(owner,'Shortcut'if namespace else'Lifecycle prompt','You cannot move or copy this item to this location.\nDo you want the shortcut to be placed on the desktop instead?'if namespace else'Keep the existing document?',Gtk.MessageType.QUESTION if namespace or kind=='default-no'else Gtk.MessageType.ERROR,dialogs.YES_NO if namespace or kind=='default-no'else(('OK',Gtk.ResponseType.OK),),Gtk.ResponseType.NO if kind=='default-no'else Gtk.ResponseType.YES if namespace else Gtk.ResponseType.OK,profile='namespace-drop'if namespace else None)
  if fallback[0]and not state['fallback']:GLib.source_remove(fallback[0])
  state['response']=int(response);state['orphan_after_return']=any(window.get_visible()for window in seen);state['grab_after_return']=Gtk.grab_get_current()is not None
  if action=='destroy':assert response==Gtk.ResponseType.NONE
  elif kind=='default-no':assert response==Gtk.ResponseType.NO
  elif kind=='prompt':assert response==Gtk.ResponseType.OK
  state['namespace_actions']=int(kind=='namespace'and response==Gtk.ResponseType.YES);assert not state['namespace_actions']
  assert not state['orphan_after_return']and not state['grab_after_return'];results.append(state)
 finally:owner.destroy();flush_draws(Gtk)
for name,kind,action in [('prompt-owner-destroy','prompt','destroy'),('namespace-owner-destroy','namespace','destroy'),('file-owner-destroy','file-open','destroy'),('save-as','file-save','save'),('save-cancel','file-save','escape'),('prompt-ok','prompt','ok'),('prompt-escape','prompt','escape'),('default-no','default-no','enter')]:case(name,kind,action)
assert(folder/'existing.txt').read_text()=='unchanged';assert(folder/'saved.txt').read_text()=='saved by consuming app'
(a.output/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results));assert not any(row['fallback']for row in results),'Owner destruction left an active dialog until the test fallback rescued it'

assert inventory(a.source_root)==source_before,"Candidate source changed during dialog checks"
(a.output/"source-identity.json").write_text(json.dumps(source_before,indent=2)+"\n")

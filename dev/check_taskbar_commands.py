#!/usr/bin/env python3
"""Actual shell command effects on disposable internal and GTK windows."""
import argparse,ctypes,json,os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if os.environ.get('DISPLAY','').split('.')[0] in ('',':0',':1'):raise RuntimeError('Owned X11 required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps.taskbar import TaskbarProperties
from win95lx.shell.model import Window
from check_menu_seams import flush_draws
x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;d=x.XOpenDisplay(os.environ['DISPLAY'].encode());x.XFlush.argtypes=[ctypes.c_void_p];x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
a.output.mkdir(parents=True,exist_ok=False)
with tempfile.TemporaryDirectory() as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
 # First menu interaction with PointerRoot focus, before any app activation.
 x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong]
 t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]
 t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 x.XSetInputFocus(d,1,1,0);x.XFlush(d);flush_draws(Gtk)
 width,height=shell.get_size();t.XTestFakeMotionEvent(d,-1,width-200,height-12,0)
 for down in (True,False):t.XTestFakeButtonEvent(d,3,down,0)
 x.XFlush(d);flush_draws(Gtk)
 assert shell.start_context is not None and shell.taskbar_layer.stacking.has_input_focus(),'First popup lost its focus handoff'
 shell.start_context=None;shell.area.queue_draw();flush_draws(Gtk)
 shell.state.windows=[Window('computer','One',20,30,410,300),Window('drive','Two',70,90,450,310)]
 native=Gtk.Window(title='Native test app');native.set_default_size(250,150);native.move(200,100);native.show_all();shell.accessory_windows['qa-native']=native
 props=TaskbarProperties(shell);shell.accessory_windows['taskbar-properties']=props;props.show_all();flush_draws(Gtk)
 shell.area.queue_draw();flush_draws(Gtk)
 assert props.get_skip_taskbar_hint() and props not in shell.task_order
 assert props.get_position()==(2,max(0,shell.height-28-400-3)),props.get_position()
 def capture(name):
  pix=Gdk.pixbuf_get_from_window(Gdk.get_default_root_window(),0,0,*shell.get_size());pix.savev(str(a.output/(name+'.png')),'png',[],[])
 capture('properties-no-task-button')
 original=[(w.x,w.y,w.width,w.height)for w in shell.state.windows]
 for mode in ('cascade','horizontal','vertical'):
  shell.action(('taskbar-arrange',mode));flush_draws(Gtk)
  boxes=[(w.x,w.y,w.width,w.height)for w in shell.state.windows]
  assert boxes!=original
  assert all(y+h<=shell.height-28 for xx,y,w,h in boxes)
  assert props.get_visible() and props.get_position()==(2,max(0,shell.height-431))
  capture(mode)
  shell.action(('taskbar-undo',));flush_draws(Gtk)
  assert [(w.x,w.y,w.width,w.height)for w in shell.state.windows]==original
 shell.action(('taskbar-minimize',));flush_draws(Gtk)
 assert all(w.minimized for w in shell.state.windows) and not native.get_visible() and props.get_visible()
 capture('minimize-all')
 shell.action(('taskbar-minimize',));assert shell.taskbar_undo_available()=='Minimize All','No-op repeat lost Undo history'
 shell.action(('taskbar-undo',));flush_draws(Gtk)
 assert not any(w.minimized for w in shell.state.windows) and native.get_visible()
 shell.action(('taskbar-minimize',));flush_draws(Gtk)
 for window in shell.state.windows:window.minimized=False
 native.show_all();flush_draws(Gtk)
 assert shell.taskbar_undo_available() is None,'Stale Undo Minimize All after manual restore'
 shell.state.windows[0].minimized=True
 shell.action(('taskbar-minimize',));flush_draws(Gtk);assert shell.taskbar_undo_available()=='Minimize All'
 shell.action(('taskbar-undo',));flush_draws(Gtk)
 assert shell.state.windows[0].minimized and not shell.state.windows[1].minimized,'Undo restored previously minimized window'
 shell.state.windows[0].minimized=False

 # Keyboard mnemonic routes through the real GTK/X11 event path.
 from win95lx.shell.start_context import StartContext
 from win95lx.shell.taskbar_commands import context_rows
 shell.start_context=StartContext(400,587,context_rows(True),169,shell.width,shell.height,cursor_anchor=True,mnemonics=True)
 shell.area.queue_draw();flush_draws(Gtk)
 code=x.XKeysymToKeycode(d,Gdk.keyval_from_name('m'))
 for down in (True,False):t.XTestFakeKeyEvent(d,code,down,0)
 x.XFlush(d);flush_draws(Gtk)
 assert shell.start_context is None and all(w.minimized for w in shell.state.windows)
 shell.action(('taskbar-undo',));flush_draws(Gtk)
 t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]
 t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 def motion(px,py):t.XTestFakeMotionEvent(d,-1,px,py,0);x.XFlush(d);flush_draws(Gtk)
 for cancel in (True,False):
  shell.start_context=StartContext(400,587,context_rows(True),169,shell.width,shell.height,cursor_anchor=True,mnemonics=True,activate_on_release=True)
  shell.area.queue_draw();flush_draws(Gtk)
  context=shell.start_context;yy=next(y for y,row in context.entries()if row and row[1]==('taskbar-minimize',))
  motion(context.x+40,yy+5);t.XTestFakeButtonEvent(d,1,True,0);x.XFlush(d);flush_draws(Gtk)
  assert not any(w.minimized for w in shell.state.windows),'Command executed before release'
  if cancel:motion(700,100)
  t.XTestFakeButtonEvent(d,1,False,0);x.XFlush(d);flush_draws(Gtk)
  assert all(w.minimized for w in shell.state.windows)==(not cancel)
  if not cancel:shell.action(('taskbar-undo',));flush_draws(Gtk)
 shell.action(('taskbar-arrange','cascade'));closed=shell.state.windows.pop();shell.action(('taskbar-undo',));assert closed not in shell.state.windows
 document=Path(home)/'A document with spaces.txt';document.write_text('Shortcut document test')
 shell.action(('start-command','notepad.exe "'+str(document)+'"'));flush_draws(Gtk)
 editor=shell.accessory_windows['notepad'];assert editor.path==document
 other=Path(home)/'Other.txt';other.write_text('Other')
 with patch.object(editor,'confirm_discard',return_value=False):shell.action(('start-command','notepad.exe "'+str(other)+'"'))
 assert editor.path==document,'Shortcut launch bypassed unsaved-document cancellation'
 with patch('win95lx.apps.dialogs.message_box')as error:
  shell.action(('start-command','calc.exe /unsupported'));assert error.call_count==1
 with patch('subprocess.Popen')as spawn:
  shell.action(('start-command','/bin/echo "one argument"'));assert spawn.call_args.args[0]==('/bin/echo','one argument');assert 'shell'not in spawn.call_args.kwargs
 editor.destroy();props.destroy();native.destroy();shell.destroy();flush_draws(Gtk)
(a.output/'report.json').write_text(json.dumps({'status':'pass','properties_excluded':True,'lower_left_initial_placement':True,'arrangements_and_undo':3,'native_and_internal_minimize_undo':True,'physical_mnemonic':True,'first_popup_pointer_root_focus':True,'pointer_release_commit_and_outside_cancel':True,'closed_window_undo_safe':True,'undo_minimize_context_after_manual_restore':True,'shortcut_editor_document_and_cancel':True,'external_command_argv_no_shell':True,'native_layout_equality':'not_tested'},indent=2)+'\n')
print('taskbar command effects pass')

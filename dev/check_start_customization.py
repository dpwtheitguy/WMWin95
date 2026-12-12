#!/usr/bin/env python3
"""Isolated Start-menu workflow rendering and functional regression."""
import argparse,json,os,sys,tempfile,ctypes,time,statistics,hashlib
from pathlib import Path
from unittest.mock import patch,Mock
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev'),str(ROOT/'tools')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
if os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Owned isolated X11 required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
import cairo
from gi.repository import Gtk,Gdk,GLib
from win95lx.shell.app import Shell
from win95lx.shell.start_customization import StartMenuEntries
from win95lx.apps.start_customization import StartMenuWizard
from check_menu_seams import flush_draws
from pixels import read
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.shortcut_folders=StartMenuEntries();shell.show_all();flush_draws(Gtk)
 comparisons=[];timings=[]
 def native_rows(state,image,rects):
  ref=read(ROOT/f'private/shell-assets/start-customization-{state}.png');w=image[0]
  for label,(x,y,sw,sh)in rects:
   diff=sum(image[2][yy*w+xx]!=ref[2][yy*w+xx]for yy in range(y,y+sh)for xx in range(x,x+sw));assert diff==0,(state,label,diff);comparisons.append({'state':state,'row':label,'rectangle':[x,y,sw,sh],'differing_pixels':diff})
 def window(removing=False):
  w=StartMenuWizard(shell,removing=removing);w.show_all();flush_draws(Gtk);return w
 def capture(w,name):
  flush_draws(Gtk);s=cairo.ImageSurface(cairo.FORMAT_ARGB32,*w.size);started=time.perf_counter();w.draw(w.area,cairo.Context(s));timings.append((time.perf_counter()-started)*1000);path=a.output/(name+'.png');s.write_to_png(str(path));return read(path)
 xlib=ctypes.CDLL('libX11.so.6');xtst=ctypes.CDLL('libXtst.so.6');xlib.XOpenDisplay.argtypes=[ctypes.c_char_p];xlib.XOpenDisplay.restype=ctypes.c_void_p;display=xlib.XOpenDisplay(os.environ['DISPLAY'].encode());xlib.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];xlib.XFlush.argtypes=[ctypes.c_void_p];xtst.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 def physical(w,key,*modifiers):
  w.get_window().focus(Gdk.CURRENT_TIME);flush_draws(Gtk)
  mods=[xlib.XKeysymToKeycode(display,Gdk.keyval_from_name(name))for name in modifiers];code=xlib.XKeysymToKeycode(display,Gdk.keyval_from_name(key))
  for value in mods:xtst.XTestFakeKeyEvent(display,value,1,0)
  for down in (1,0):xtst.XTestFakeKeyEvent(display,code,down,0)
  for value in reversed(mods):xtst.XTestFakeKeyEvent(display,value,0,0)
  xlib.XFlush(display);flush_draws(Gtk)
 w=window();im=capture(w,'command');ref=read(ROOT/'private/shell-assets/start-customization-command.png');diff=sum(x!=y for x,y in zip(im[2],ref[2]));print('command difference',diff);assert diff==0,('Native first page',diff)
 physical(w,'Tab','Control_L');assert w.tab==0
 physical(w,'n');physical(w,'o');physical(w,'t');physical(w,'e');physical(w,'p');physical(w,'a');physical(w,'d');assert w.command.text=='notepad'
 physical(w,'Tab');assert w.focus_action==('browse',)
 physical(w,'Tab');assert w.focus_action==('next',)
 physical(w,'Return');assert w.tab==1;native_rows('folder',capture(w,'folder'),[('Programs',(174,87,101,16)),('Accessories',(194,103,101,16))]);w.action(('next',));assert w.tab==2;assert w.name.text=='Notepad';w.name.text='My Notes';capture(w,'name');w.action(('finish',));assert any(row[0]=='My Notes'for row in shell.shortcut_folders.entries(0))
 w=window();w.command.text='calc';w.action(('next',));w.action(('cancel',));assert not any(row[0]=='calc'for row in shell.shortcut_folders.entries(0))
 w=window();w.command.text='"unterminated'
 with patch.object(w,'error')as error:w.action(('next',));error.assert_called_once();assert w.tab==0
 w.destroy()
 def reject_target(w,action,label):
  observed=[]
  from win95lx.apps import dialogs
  actual_message=dialogs.message_box
  def message(parent,title,text,kind,*args,**kwargs):
   assert title=='Create Shortcut'and kind==Gtk.MessageType.WARNING,(title,kind)
   assert 'cannot be found'in text,text
   observed.append(text);return actual_message(parent,title,text,kind,*args,**kwargs)
  def capture_warning():
   dialog=next((d for d in Gtk.Window.list_toplevels()if isinstance(d,Gtk.Dialog)and d.get_visible()and d.get_transient_for()is w),None)
   if dialog is None:return True
   flush_draws(Gtk);root=Gdk.get_default_root_window();image=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height());image.savev(str(a.output/(label+'-warning.png')),'png',[],[]);dialog.response(Gtk.ResponseType.OK);return False
  GLib.timeout_add(100,capture_warning)
  with patch('win95lx.apps.dialogs.message_box',side_effect=message):w.action(action)
  assert len(observed)==1
 w=window();w.command.text='win95lx-not-installed.exe';reject_target(w,('next',),'missing-target');assert w.tab==0 and w.command.text=='win95lx-not-installed.exe';capture(w,'missing-target-retained')
 w.command.text='notepad.exe';w.action(('next',));assert w.tab==1;w.destroy()
 target=Path(home)/'temporary-program';target.write_text('fixture');target.chmod(0o700)
 w=window();w.command.text=str(target);w.action(('next',));w.action(('next',));target.unlink();reject_target(w,('finish',),'deleted-before-finish');assert w.tab==2;w.destroy()
 w=window(True);native_rows('remove',capture(w,'remove'),[('StartMenu',(20,76,100,16)),('Programs',(20,92,130,16)),('Accessories',(40,108,130,16))]);w.selected=next(row[0]for row in shell.shortcut_folders.removable()if row[1]=='My Notes')
 with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.NO):w.action(('remove',))
 assert any(row[0]=='My Notes'for row in shell.shortcut_folders.entries(0))
 with patch('win95lx.apps.dialogs.message_box',return_value=Gtk.ResponseType.YES):w.action(('remove',))
 assert not any(row[0]=='My Notes'for row in shell.shortcut_folders.entries(0));w.destroy()
 w=window();w.command.text='notepad';w.action(('next',));w.action(('new-folder',));folder=w.editing_folder;assert shell.shortcut_folders.folder_title(folder).startswith('Program Group (');capture(w,'new-folder-inline')
 physical(w,'t');physical(w,'o');physical(w,'o');physical(w,'l');physical(w,'s');physical(w,'Return');assert w.tab==2 and shell.shortcut_folders.folder_title(folder)=='tools';w.action(('cancel',));assert shell.shortcut_folders.folder_title(folder)=='tools'
 w=window();w.command.text='notepad';w.action(('next',));w.action(('new-folder',));folder=w.editing_folder;physical(w,'Escape');assert folder in shell.shortcut_folders.document['folders']
 w=window();w.command.text='calc';w.action(('next',));w.action(('next',));w.name.text='No write';w.error=Mock()
 with patch.object(shell.shortcut_folders,'add',side_effect=OSError('fixture disk full')):w.action(('finish',))
 w.error.assert_called_once();assert w.get_visible();assert not any(row[0]=='No write'for row in shell.shortcut_folders.entries(0));w.destroy()
 for i in range(15):shell.shortcut_folders.add_folder('Group '+str(i))
 w=window();w.command.text='notepad';w.action(('next',));capture(w,'overflow-tree');assert w.tree_bar is not None
 bar,bx,by=w.tree_bar;wx,wy=w.get_position()
 xtst.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];xtst.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 def pointer(px,py,down=None):
  xtst.XTestFakeMotionEvent(display,-1,wx+px,wy+py,0)
  if down is not None:xtst.XTestFakeButtonEvent(display,1,int(down),0)
  xlib.XFlush(display);flush_draws(Gtk)
 pointer(bx+8,by+bar.height-8,True);pointer(bx+8,by+bar.height-8,False);assert w.scroll==1
 bar,bx,by=w.tree_bar;pointer(bx+8,by+bar.thumb_top(w.scroll)+3,True);pointer(bx+8,by+bar.height-18);pointer(bx+8,by+bar.height-18,False);assert w.scroll==bar.maximum
 capture(w,'overflow-tree-bottom');w.destroy()
 w=window();destroyed=[];w.connect('destroy',lambda *_:destroyed.append(True));shell.destroy();flush_draws(Gtk);assert destroyed,'Owner destroy did not destroy wizard'
 report={'status':'pass','viewport':[Gdk.get_default_root_window().get_width(),Gdk.get_default_root_window().get_height()],'source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()for name in ('src/win95lx/shell/start_customization.py','src/win95lx/apps/start_customization.py','dev/check_start_customization.py')},'command_page_differing_pixels':diff,'native_row_comparisons':comparisons,'draw_median_ms':statistics.median(timings),'scope':'Local workflow/rendering; actual guest and cross-profile native gates remain required','cases':['physical-command-typing+Tab+Enter','CtrlTab-does-not-skip-validation','add3pages+persist','cancel-no-write','invalid-command-remains-on-page','remove-no-preserves','remove-yes-deletes-shortcut','new-folder-inline-Enter-renames-and-advances','new-folder-Escape-keeps-created-folder','owner-destroy-closes-wizard','failed-write-remains-open-preserves-state','physical-scrollbar-arrow-and-thumb-drag','missing-target-native-warning-stays-on-command','missing-target-corrected-retry','target-rechecked-before-Finish']};(a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(report)

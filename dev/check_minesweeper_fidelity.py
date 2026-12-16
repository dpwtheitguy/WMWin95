#!/usr/bin/env python3
"""Bounded owned-X11 Minesweeper original art/menu and real input gate."""
import argparse,ctypes,hashlib,importlib.util,json,os,sys,tempfile,time
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--wrapper',type=Path);p.add_argument('--source-root',type=Path);a=p.parse_args()
if a.source_root:sys.path.insert(0,str(a.source_root.resolve()))
if os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Owned X11 required')
import gi;gi.require_foreign('cairo');gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,GLib
if a.wrapper:
 spec=importlib.util.spec_from_file_location('win95lx.shell.accessories',a.wrapper);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
from win95lx.shell.app import Shell
from win95lx.shell import accessories
from win95lx.apps.minesweeper import GAME_MENU,HELP_MENU
from check_menu_seams import flush_draws
from pixels import read
x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;d=x.XOpenDisplay(os.environ['DISPLAY'].encode());x.XFlush.argtypes=[ctypes.c_void_p];x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
def flush():x.XFlush(d);time.sleep(.025);flush_draws(Gtk)
def key(value,alt=False,ctrl=False):
 codes=([x.XKeysymToKeycode(d,0xffe9)]if alt else[])+([x.XKeysymToKeycode(d,0xffe3)]if ctrl else[])+[x.XKeysymToKeycode(d,value)]
 for code in codes:t.XTestFakeKeyEvent(d,code,1,0)
 for code in reversed(codes):t.XTestFakeKeyEvent(d,code,0,0)
 flush()
def move(px,py):t.XTestFakeMotionEvent(d,-1,int(px),int(py),0);flush()
def click(px,py):
 move(px,py)
 for down in (1,0):t.XTestFakeButtonEvent(d,1,down,0);flush()
a.output.mkdir(parents=True,exist_ok=False)
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush()
 w=accessories.build('winmine',shell);w.show_all();w.move(0,0);w.present();flush()
 field=w.field;state=(set(field.revealed),set(field.flags),set(field.questions),field.state,w.elapsed)
 w.move(350,20);flush();assert tuple(w.get_position())==(350,20),w.get_position()
 move(390,30);t.XTestFakeButtonEvent(d,1,1,0);flush();move(470,90);t.XTestFakeButtonEvent(d,1,0,0);flush()
 assert tuple(w.get_position())==(430,80),('Caption drag did not move window',w.get_position())
 assert w.field is field and state==(set(field.revealed),set(field.flags),set(field.questions),field.state,w.elapsed),'Window movement changed game'
 w.move(0,0);flush();move(700,550)
 def capture(name):
  flush();root=Gdk.get_default_root_window();pix=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height());dest=a.output/(name+'.png');pix.savev(str(dest),'png',[],[]);return dest
 capture('normal')
 report={'window':list(w.get_position())+list(w.get_size()),'content_sprite_scope':'Native readyboard and menus, wholewindow equality separate','checks':['Inherited Gtk.Window.move and physical caption drag change position without changing game']}
 # Independent original resource inventory, including absent legacy menu options.
 original=json.loads((ROOT/'private/game-menus-20261212/winmine-resources.json').read_text())
 expected=original['menus'][0]['items']
 def resource_rows(items):return [None if row['separator']else(row['label'].split('\t')[0],row['command_id'],row['label'].split('\t')[1]if'\t'in row['label']else'')for row in items]
 for profile,rows in zip(expected,(GAME_MENU,HELP_MENU)):
  actual=[None if row is None else(row[0],row[2],row[3])for row in rows];assert actual==resource_rows(profile['items']),(actual,resource_rows(profile['items']))
 report['checks'].append('Menu labels/IDs/accelerators/separators match original resource500')
 for letter,name in ((ord('g'),'game'),(ord('h'),'help')):
  key(letter,alt=True);capture(name)
  menu=w.popup_menus[0 if name=='game'else 1];report[name+'_popup']={'origin':list(menu.get_window().get_origin()),'size':list(menu.get_size_request()),'allocation':[menu.get_allocated_width(),menu.get_allocated_height()],'mapped':menu.get_mapped(),'children':[{'kind':type(item).__name__,'allocation':[item.get_allocation().x,item.get_allocation().y,item.get_allocation().width,item.get_allocation().height],'toggle_request':item.toggle_size_request(0),'padding':str(item.get_style_context().get_padding(Gtk.StateFlags.NORMAL))}for item in menu.get_children()]};key(0xff1b)
 # Actual grabbed-menu tracking, including the held press/release gesture.
 key(ord('g'),alt=True)
 heading=w.menu.get_children()[1];hx,hy=heading.translate_coordinates(w,0,0);wx,wy=w.get_position()
 move(wx+hx+heading.get_allocated_width()//2,wy+hy+8)
 assert w.popup_menus[1].get_mapped() and not w.popup_menus[0].get_mapped(),'Game to Help hover did not switch menus'
 capture('hover-help');key(0xff1b)
 heading=w.menu.get_children()[0];gx,gy=heading.translate_coordinates(w,0,0)
 move(wx+gx+12,wy+gy+8);t.XTestFakeButtonEvent(d,1,1,0);flush()
 move(wx+hx+12,wy+hy+8);assert w.popup_menus[1].get_mapped(),'Held heading slide did not switch to Help'
 move(wx+gx+12,wy+gy+8);assert w.popup_menus[0].get_mapped(),'Held return to Game failed'
 origin=w.popup_menus[0].get_window().get_origin();move(origin[-2]+20,origin[-1]+10)
 with patch.object(w,'new_game',wraps=w.new_game)as reset:
  t.XTestFakeButtonEvent(d,1,0,0);flush();assert reset.call_count==1,reset.call_count
 move(wx+gx+12,wy+gy+8);t.XTestFakeButtonEvent(d,1,1,0);flush();move(700,550);t.XTestFakeButtonEvent(d,1,0,0);flush()
 assert not any(menu.get_mapped()for menu in w.popup_menus),'Held outside release failed to dismiss menu'
 key(ord('g'),alt=True);click(700,550);assert not any(menu.get_mapped()for menu in w.popup_menus),'Outside click failed to dismiss menu'
 report['checks'].append('Physical heading hover/held slide and one release invoke New once; outside click dismisses')
 # Color/marks change real state without restarting a running board.
 field=w.field;field.mark((0,0));field.mark((0,0));field.flags.add((1,1));w.elapsed=27
 w.perform('marks');assert not field.questions and field.flags=={(1,1)} and w.field is field
 w.perform('color');assert not w.color and w.elapsed==27 and w.field is field;capture('mono')
 w.perform('color');w.perform('marks');w.new_game();capture('reset')
 report['checks'].append('Marks off clears questions only; Color preserves board/time/state; New resets')
 # Controller cancellation, persistence, failure recovery and physical F2.
 field=w.field
 with patch.object(w,'game_dialog',return_value=None):w.custom_dialog()
 assert w.field is field
 with patch.object(w,'game_dialog',return_value={'width':'99','height':'99','mines':'9999'}):w.custom_dialog()
 assert w.custom==(30,24,667) and w.field.width==30 and w.field.height==24
 old=(w.difficulty,w.custom,w.field)
 with patch.object(w,'game_dialog',return_value={'width':'8','height':'8','mines':'10'}),patch.object(w,'persist',return_value=False):w.custom_dialog()
 assert (w.difficulty,w.custom,w.field)==old
 with patch.object(w,'persist',return_value=False):
  color=w.color;w.perform('color');assert w.color==color
  times=w.times;assert not w.reset_times() and w.times is times
 w.perform('Beginner');flush()
 with patch.object(w,'new_game',wraps=w.new_game)as reset:
  key(0xffbf);assert reset.call_count==1,reset.call_count
 # Real nested modal + keyboard dismissal, not a mocked dialog return.
 def dismiss_modal():
  dialogs=[v for v in Gtk.Window.list_toplevels()if isinstance(v,Gtk.Dialog)and v.get_visible()]
  if not dialogs:return True
  capture('custom-modal');key(0xff1b);return False
 GLib.timeout_add(100,dismiss_modal);field=w.field;w.custom_dialog();assert w.field is field
 persisted=json.loads((Path(home)/'.config/win95lx/minesweeper.json').read_text());assert persisted['difficulty']=='Beginner'
 report['checks'].append('Custom cancel/clamp/persistence rollback; failed Color and score reset rollback; physical F2 once; modal Escape; saved difficulty')
 # Exact unchanged original pixels, separate profiles, no tolerance or scaling.
 report['pixel_comparisons']=[]
 def crop(path,rect):
  width,height,pixels=read(path);xx,yy,ww,hh=rect;return [pixels[(yy+j)*width+xx+i]for j in range(hh)for i in range(ww)]
 for profile,prefix in [('classic','private/minesweeper-fidelity-20261212/native-'),('ie4','private/game-menus-20261212/ie4-portable-winmine-')]:
  for state,native,actual in [('normal',(76,36,160,239),(0,0,160,239)),('game',(79,76,127,195),(3,40,127,195)),('help',(119,76,142,49),(43,40,142,49))]:
   ref=ROOT/(prefix+state+'.png');got=a.output/(state+'.png');difference=sum(p!=q for p,q in zip(crop(ref,native),crop(got,actual)));assert difference==0,(profile,state,difference)
   report['pixel_comparisons'].append({'profile':profile,'state':state,'native_rect':native,'actual_rect':actual,'different_pixels':difference,'native_sha256':hashlib.sha256(ref.read_bytes()).hexdigest()})
 report['input_device_class']='Owned XTest MOUSE; actual guest device classification and physical VM input acceptance remain separate'
 (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));w.destroy();shell.destroy();flush()

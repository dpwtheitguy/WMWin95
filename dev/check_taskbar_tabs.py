import sys,tempfile,json,argparse,os
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev'),str(ROOT/'tools')]
import gi
gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
import cairo
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from win95lx.apps.taskbar import TaskbarProperties
from check_menu_seams import flush_draws
from pixels import read
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
if os.environ.get('DISPLAY','').split('.')[0] in ('',':0',':1'):raise RuntimeError('Isolated display required')
with tempfile.TemporaryDirectory() as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
 w=TaskbarProperties(shell);w.show_all();flush_draws(Gtk)
 results=[]
 for tab,page in enumerate(('options','programs')):
  for state in ('normal','focus'):
   w.tab=tab;w.focus_action=('tab',tab) if state=='focus' else None
   surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,*w.size);w.draw(w.area,cairo.Context(surface));dest=out/f'{page}-{state}.png';surface.write_to_png(str(dest))
   aw,ah,ap=read(dest);rw,rh,rp=read(ROOT/f'private/taskbar-fidelity-20261211/ie4/synced-{page}-{state}/window.png')
   diff=sum(ap[y*aw+x]!=rp[y*rw+x] for y in range(27,53) for x in range(9,335))
   assert diff==0,(page,state,diff)
   results.append({'tab':page,'state':state,'tab_strip_differing_pixels':diff})
   if page=='options' and state=='focus':
    full_diff=sum(a!=b for a,b in zip(ap,rp))
    assert full_diff==0,('full focused Options sheet',full_diff)
    results.append({'full_focused_options_differing_pixels':full_diff})

 w.tab=0;w.focus_action=('check','always_on_top')
 surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,*w.size);w.draw(w.area,cairo.Context(surface));surface.write_to_png(str(out/'checkbox-native-state.png'))
 aw,ah,actual=read(out/'checkbox-native-state.png');rw,rh,reference=read(ROOT/'private/taskbar-fidelity-20261211/ie4/synced-options-normal/window.png')
 checkbox_diff=sum(actual[y*aw+x]!=reference[y*rw+x] for y in range(225,334) for x in range(34,217))
 assert checkbox_diff==0,('complete checkbox rows',checkbox_diff)
 assert actual==reference,'Full default Options sheet differs'
 results.append({'complete_checkbox_region_differing_pixels':checkbox_diff})
 w.tab=0;w.focus_action=('check','auto_hide');surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,*w.size);w.draw(w.area,cairo.Context(surface));surface.write_to_png(str(out/'checkbox-focus.png'))
 assert ((34,256,183,16),('check','auto_hide')) in w.hits
 assert w.focus_order()[:5]==[('tab',0),('check','always_on_top'),('check','auto_hide'),('check','small_icons'),('check','show_clock')]
 assert w.focus_order().index(('cancel',))>w.focus_order().index(('ok',))
 assert w.command_mnemonics['u']==('check','auto_hide')
 w.action(('tab',1));assert w.focus_action==('tab',1)
 from types import SimpleNamespace
 w.key(w,SimpleNamespace(keyval=Gdk.KEY_Left,state=0));assert w.tab==0 and w.focus_action==('tab',0)
 # Apply and Cancel must affect real layout, pointer rows and persistence.
 from win95lx.control_panel.taskbar_preferences import TaskbarPreferences
 from types import SimpleNamespace
 from unittest.mock import Mock
 pending_before=w.pending;applied_before=w.applied;runtime_before=shell.taskbar_preferences
 w.action(('check','always_on_top'));w.error=Mock()
 with patch.object(shell,'apply_taskbar_preferences',side_effect=OSError('fixture denied write')):
  w.action(('apply',))
 assert w.applied==applied_before and shell.taskbar_preferences==runtime_before
 w.error.assert_called_once();w.pending=pending_before
 w.action(('check','small_icons'));assert not shell.taskbar_preferences.small_icons
 w.action(('apply',));assert shell.taskbar_preferences.small_icons
 assert TaskbarPreferences.load(shell.taskbar_preferences_path).small_icons
 shell.show_start();flush_draws(Gtk)
 assert shell.start_layout().small
 x,y=shell.menu_origin();row=shell.start_layout().row_top(y,3)
 shell.motion(shell.area,SimpleNamespace(x=x+40,y=row+10))
 assert shell.state.menu_index==3 and shell.menu_path[0][0]==3
 flush_draws(Gtk)
 assert shell.submenu_geometry() is not None
 shell.state.menu_index=-1;shell.menu_path.clear()
 surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,shell.width,shell.height);shell.draw(shell.area,cairo.Context(surface));surface.write_to_png(str(out/'small-start.png'))
 # Full compact-menu comparison uses the original framebuffer, not output art.
 aw,ah,actual=read(out/'small-start.png')
 rw,rh,reference=read(ROOT/'private/taskbar-fidelity-20261211/ie4-small-start-confirmed.png')
 def compare_menu(pixels,expected):
  return sum(pixels[(y+dy)*aw+x+dx]!=expected[(382+dy)*rw+2+dx] for dy in range(194) for dx in range(107))
 assert compare_menu(actual,reference)==0
 for row in range(9):
  shell.state.menu_index=row;shell.menu_path.clear()
  surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,shell.width,shell.height);shell.draw(shell.area,cairo.Context(surface));dest=out/f'small-selected-{row}.png';surface.write_to_png(str(dest))
  _,_,actual=read(dest);_,_,reference=read(ROOT/f'private/taskbar-fidelity-20261211/ie4-small-selected/row-{row}.png')
  assert compare_menu(actual,reference)==0,('compact selected row',row)
 results.append({'compact_full_menu_states':10,'differing_pixels':0,'apply_cancel_persistence':True,'pointer_settings_row':True})
 shell.state.start_open=False;shell.area.queue_draw();w.present();flush_draws(Gtk)
 # Real XTest pointer input verifies that the visible inactive tab can be clicked.
 import ctypes
 xlib=ctypes.CDLL('libX11.so.6');xtst=ctypes.CDLL('libXtst.so.6')
 xlib.XOpenDisplay.argtypes=[ctypes.c_char_p];xlib.XOpenDisplay.restype=ctypes.c_void_p
 display=xlib.XOpenDisplay(os.environ['DISPLAY'].encode());xlib.XFlush.argtypes=[ctypes.c_void_p]
 xtst.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong]
 xtst.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 wx,wy=w.get_position();xtst.XTestFakeMotionEvent(display,-1,wx+140,wy+38,0)
 for down in (1,0):xtst.XTestFakeButtonEvent(display,1,down,0);xlib.XFlush(display);flush_draws(Gtk)
 assert w.tab==1 and w.focus_action==('tab',1)
 results.append({'physical_tab_click_and_focus':True})
 # Physical keyboard routing is separate evidence from direct handler checks.
 xlib.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];xlib.XKeysymToKeycode.restype=ctypes.c_uint
 xtst.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
 def key(name,modifiers=()):
  codes=[xlib.XKeysymToKeycode(display,Gdk.keyval_from_name(value))for value in modifiers]
  code=xlib.XKeysymToKeycode(display,Gdk.keyval_from_name(name));assert code and all(codes)
  for value in codes:xtst.XTestFakeKeyEvent(display,value,1,0)
  for down in (1,0):xtst.XTestFakeKeyEvent(display,code,down,0)
  for value in reversed(codes):xtst.XTestFakeKeyEvent(display,value,0,0)
  xlib.XFlush(display);flush_draws(Gtk)
 key('Left');assert w.tab==0 and w.focus_action==('tab',0)
 key('Right');assert w.tab==1 and w.focus_action==('tab',1)
 key('Right');assert w.tab==0 and w.focus_action==('tab',0)
 key('Left');assert w.tab==1 and w.focus_action==('tab',1)
 key('Left');assert w.tab==0 and w.focus_action==('tab',0)
 key('Tab');assert w.focus_action==('check','always_on_top')
 key('Tab',('Shift_L',));assert w.focus_action==('tab',0)
 key('Tab',('Shift_L',));assert w.focus_action==('cancel',)
 key('Tab');assert w.focus_action==('tab',0)
 key('Tab');assert w.focus_action==('check','always_on_top')
 key('space');assert not w.pending.always_on_top and shell.taskbar_preferences.always_on_top
 key('Tab',('Control_L',));assert w.tab==1 and w.focus_action==('advanced',)
 key('Tab',('Control_L','Shift_L'));assert w.tab==0 and w.focus_action==('check','always_on_top')
 key('Tab');assert w.focus_action==('check','auto_hide')
 key('Tab',('Shift_L',));assert w.focus_action==('check','always_on_top')
 key('Escape');assert shell.taskbar_preferences.always_on_top and shell.taskbar_preferences.small_icons
 w=TaskbarProperties(shell);w.show_all();w.present();flush_draws(Gtk)
 key('space');assert not w.pending.always_on_top
 key('Return');assert not shell.taskbar_preferences.always_on_top and not w.get_visible()
 assert not TaskbarPreferences.load(shell.taskbar_preferences_path).always_on_top
 w=TaskbarProperties(shell);w.show_all();w.present();flush_draws(Gtk)
 key('t',('Alt_L',));assert w.pending.always_on_top and w.focus_action==('check','always_on_top')
 key('a',('Alt_L',));assert shell.taskbar_preferences.always_on_top and w.get_visible()
 key('Return');assert not w.get_visible()
 results.append({'physical_keyboard':['Left/Right wrap','Tab/Shift+Tab wrap','Tab','Shift+Tab','Ctrl+Tab','Ctrl+Shift+Tab','Space','Enter/default','Escape/cancel','Alt+T mnemonic','Alt+A Apply'],'effects_and_persistence':True})

 (out/'report.json').write_text(json.dumps(results,indent=2))
 print(json.dumps(results));shell.destroy()

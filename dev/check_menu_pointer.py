#!/usr/bin/env python3
"""Physical menu tracking regression on an explicit isolated X11 display."""
import argparse,ctypes,json,os,sys,tempfile,time
from pathlib import Path
from unittest.mock import patch,Mock
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--dpi',type=int,choices=(96,120),default=96);a=p.parse_args()
if os.environ.get('GDK_BACKEND')!='x11'or os.environ.get('WAYLAND_DISPLAY')or os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Isolated X11 required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from check_menu_seams import flush_draws
x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;d=x.XOpenDisplay(os.environ['DISPLAY'].encode());x.XFlush.argtypes=[ctypes.c_void_p]
t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
def move(px,py):t.XTestFakeMotionEvent(d,-1,round(px*a.dpi/96),round(py*a.dpi/96),0);x.XFlush(d);flush_draws(Gtk)
def button(down,number=1):t.XTestFakeButtonEvent(d,number,down,0);x.XFlush(d);flush_draws(Gtk)
a.output.mkdir(parents=True,exist_ok=False)
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit)
 from dataclasses import replace
 shell.display_preferences=replace(shell.display_preferences,dpi=a.dpi)
 shell.show_all();shell.open('computer');flush_draws(Gtk);win=shell.state.active
 def heading(name):
  hit=next(h for h in shell.hits if h[4][0]=='window-menu'and h[4][1]is win and h[4][2]==name)
  return hit[0]+hit[2]//2,hit[1]+hit[3]//2
 move(*heading('File'));button(1);button(0);assert shell.popup[2][1]=='File'
 for label in ('Edit','View','Go','Favorites','Help','File'):
  move(*heading(label));assert shell.popup[2][1]==label,label
 # Closing on a second heading click, then press-drag into a different popup.
 move(*heading('File'));button(1);button(0);assert shell.popup is None
 move(*heading('File'));button(1);move(*heading('View'));assert shell.popup[2][1]=='View'
 target=next(h for h in shell.hits[shell.popup_hit_start:]if h[4][0]=='computer-view-toggle'and h[4][2]=='toolbar')
 before=win.toolbar;move(target[0]+8,target[1]+8);assert win.toolbar==before;button(0);assert win.toolbar!=before;assert shell.popup is None
 # Event queues can deliver a complete held gesture before the next frame.
 # Exercise handlers without pumping GTK to expose stale popup hit geometry.
 from types import SimpleNamespace
 def event(px,py):return SimpleNamespace(x=px*a.dpi/96,y=py*a.dpi/96,button=1,type=Gdk.EventType.BUTTON_PRESS,time=Gdk.CURRENT_TIME,state=Gdk.ModifierType.BUTTON1_MASK)
 shell.press(shell.area,event(*heading('File')))
 shell.motion(shell.area,event(*heading('View')))
 assert shell.popup[2][1]=='View'
 before=win.toolbar
 shell.release(shell.area,event(shell.popup[0]+8,shell.popup[1]+8))
 assert win.toolbar!=before,'Held release before redraw lost the selected command'
 assert shell.popup is None
 flush_draws(Gtk)
 # Disabled commands and separators remain inert; outside release cancels.
 move(*heading('File'));button(1);button(0);move(shell.popup[0]+8,shell.popup[1]+7);button(1);button(0);assert shell.popup is not None;move(700,450);button(1);button(0);assert shell.popup is None
 move(600,shell.height-15);button(1,3);button(0,3);assert shell.start_context is not None,'Taskbar right-click missing'
 Gdk.pixbuf_get_from_window(shell.get_window(),0,0,shell.width,shell.height).savev(str(a.output/'menus.png'),'png',[],[])
 report={'status':'pass','hover_switches':6,'held_drag_single_command_on_release':True,'release_before_redraw':True,'same_heading_click_closes':True,'outside_click_dismisses':True,'viewport':[shell.width,shell.height],'dpi':a.dpi,'scope':'Explorer/My Computer physical input, not all native menu pixels'}
 (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));shell.destroy()

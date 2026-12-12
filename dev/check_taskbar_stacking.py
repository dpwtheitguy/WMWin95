#!/usr/bin/env python3
"""Physical X11 stacking, focus and shaped taskbar input regression."""
import argparse,ctypes,json,os,sys,tempfile,time
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--dpi',type=int,default=96);args=p.parse_args()
if os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Owned X11 required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from check_menu_seams import flush_draws
args.output.mkdir(parents=True,exist_ok=False)
x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[ctypes.c_char_p];x.XOpenDisplay.restype=ctypes.c_void_p;display=x.XOpenDisplay(os.environ['DISPLAY'].encode());x.XFlush.argtypes=[ctypes.c_void_p]
t.XTestFakeMotionEvent.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_ulong];t.XTestFakeButtonEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
def pointer(px,py,click=False,button=1):
 t.XTestFakeMotionEvent(display,-1,px,py,0);x.XFlush(display);flush_draws(Gtk)
 if click:
  for down in (1,0):t.XTestFakeButtonEvent(display,button,down,0);x.XFlush(display);flush_draws(Gtk)
def capture(name):
 root=Gdk.get_default_root_window();image=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height());image.savev(str(args.output/(name+'.png')),'png',[],[]);return image

def pixel(image,px,py):
 offset=py*image.get_rowstride()+px*image.get_n_channels();return tuple(image.get_pixels()[offset:offset+3])
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.display_preferences=replace(shell.display_preferences,dpi=args.dpi);shell.show_all();flush_draws(Gtk)
 startup=capture('startup-desktop')
 assert sum(pixel(startup,px,py)!=(0,128,128) for py in range(5,70) for px in range(5,75))>100,'Dock map obscured initial desktop'
 width,height=shell.get_size();scale=args.dpi/96
 app=Gtk.Window();app.set_decorated(False);app.move(0,height-100);app.set_default_size(450,100)
 area=Gtk.DrawingArea();app.add(area);area.connect('draw',lambda _,cr:(cr.set_source_rgb(1,0,0),cr.paint(),False)[-1]);area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
 clicks=[];area.connect('button-press-event',lambda *_:clicks.append(True)or True)
 app.show_all();app.get_window().focus(Gdk.CURRENT_TIME);flush_draws(Gtk)
 image=capture('always-on-top');assert pixel(image,300,height-12)!=(255,0,0),'Native window covered enabled taskbar'
 assert app.is_active(),'Taskbar stole application keyboard focus'
 # A foreign X11 client does not emit GTK map/focus signals.
 x.XDefaultRootWindow.argtypes=[ctypes.c_void_p];x.XDefaultRootWindow.restype=ctypes.c_ulong
 x.XCreateSimpleWindow.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_int,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint,ctypes.c_ulong,ctypes.c_ulong];x.XCreateSimpleWindow.restype=ctypes.c_ulong
 x.XMapWindow.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XDestroyWindow.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
 foreign=x.XCreateSimpleWindow(display,x.XDefaultRootWindow(display),0,height-100,450,100,0,0,0x00ff00)
 x.XMapWindow(display,foreign);x.XFlush(display);flush_draws(Gtk)
 image=capture('foreign-client-on-top');assert pixel(image,300,height-12)!=(0,255,0),'Foreign client covered enabled taskbar'
 shell.apply_taskbar_preferences(replace(shell.taskbar_preferences,always_on_top=False));flush_draws(Gtk)
 image=capture('foreign-client-not-on-top');assert pixel(image,300,height-12)==(0,255,0),'Disabled taskbar covered foreign client'
 x.XDestroyWindow(display,foreign);x.XFlush(display)
 shell.apply_taskbar_preferences(replace(shell.taskbar_preferences,always_on_top=True));flush_draws(Gtk)
 popup=Gtk.Window(type=Gtk.WindowType.POPUP);popup.move(0,height-40);popup.set_default_size(450,40)
 popup_area=Gtk.DrawingArea();popup.add(popup_area)
 popup_area.connect('draw',lambda _,cr:(cr.set_source_rgb(0,0,1),cr.paint(),False)[-1])
 popup.show_all();flush_draws(Gtk);shell.taskbar_layer.sync(raise_window=True);flush_draws(Gtk)
 image=capture('native-popup-above-dock');assert pixel(image,300,height-12)==(0,0,255),'Dock covered native popup'
 popup.destroy();flush_draws(Gtk)
 pointer(300,height-70,True);assert len(clicks)==1,'Shaped area blocked application input'
 shell.apply_taskbar_preferences(replace(shell.taskbar_preferences,always_on_top=False));flush_draws(Gtk)
 image=capture('not-on-top');assert pixel(image,300,height-12)==(255,0,0),'Taskbar remained above application when disabled'
 pointer(300,height-12,True);assert len(clicks)==2,'Disabled topmost taskbar intercepted application click'
 shell.apply_taskbar_preferences(replace(shell.taskbar_preferences,always_on_top=True));flush_draws(Gtk)
 pointer(round(25*scale),height-round(14*scale),True);assert shell.state.start_open,'Topmost Start click not routed'
 capture('start-above-application')
 pointer(300,height-70,True);assert not shell.state.start_open,'Outside native click did not dismiss Start'
 assert len(clicks)==3,'Outside native click was swallowed or replayed twice'
 shell.area.queue_draw();flush_draws(Gtk)
 pointer(300,height-12,True,3)
 assert shell.start_context is not None,'Taskbar right-click failed'
 assert shell.start_context.y+shell.start_context.height==shell.height,'Taskbar menu must clamp to screen bottom, not taskbar top'

 from types import SimpleNamespace
 from gi.repository import GObject
 assert shell.taskbar_layer.stacking.has_input_focus()
 hint=SimpleNamespace(signal_id=GObject.signal_lookup('focus-in-event',Gtk.Widget))
 shell.taskbar_layer.window_event(hint,1,[shell])
 assert shell.start_context is not None,'Virtual FocusIn dismissed an actually focused menu'

 context_image=capture('taskbar-context-placement')
 if args.dpi==96:
  sys.path.insert(0,str(ROOT/'tools'));from pixels import read
  rw,rh,reference=read(ROOT/'private/taskbar-context-20261211/ie4-2/screen.png')
  context=shell.start_context
  difference=sum(pixel(context_image,context.x+dx,(context.y+context.height-20)+dy)!=reference[(580+dy)*rw+628+dx][:3] for dy in range(17) for dx in range(169))
  assert difference==0,('native taskbar Properties row',difference)

 pointer(300,height-70);assert shell.start_context is not None,'Pointer leaving taskbar incorrectly dismissed context'
 pointer(300,height-70,True);assert shell.start_context is None,'Outside click did not dismiss taskbar context'
 shell.apply_taskbar_preferences(replace(shell.taskbar_preferences,auto_hide=True));pointer(width-50,100)
 until=time.monotonic()+.8
 while time.monotonic()<until:flush_draws(Gtk)
 assert not shell.taskbar_auto.visible,'Auto-hide did not hide'
 image=capture('hidden');assert pixel(image,300,height-12)==(255,0,0),'Hidden taskbar still covered application'
 pointer(width-50,height-1);assert shell.taskbar_auto.visible,'Edge reveal did not work'
 capture('revealed')
 # Two desktop instances must not fight for immediate adjacency to a normal window.
 before=shell.taskbar_layer.stacking.restack_count
 peer=Shell(ROOT/'private/shell-assets');peer.disconnect_by_func(Gtk.main_quit);peer.show_all()
 deadline=time.monotonic()+.5
 while time.monotonic()<deadline:
  if Gtk.events_pending():Gtk.main_iteration_do(False)
  else:time.sleep(.003)
  total=shell.taskbar_layer.stacking.restack_count-before+peer.taskbar_layer.stacking.restack_count
  assert total<20,'Peer dock restack storm'
 peer.destroy();flush_draws(Gtk)
 report={'status':'pass','dpi':args.dpi,'viewport':[width,height],'native_overlap_on_off':True,'foreign_x11_client_on_off':True,'native_popup_above_dock':True,'peer_docks_no_restack_storm':True,'outside_native_click_once':True,'taskbar_context_screen_edge_anchor':True,'keyboard_focus_preserved':True,'shape_passes_application_click':True,'start_pointer_routes':True,'auto_hide_reveal':True,'scope':'Real native X11 overlap; original profile comparison and full desktop gestures remain separate'}
 app.destroy();flush_draws(Gtk)
 pointer(300,height-12,True,3);assert shell.start_context is not None
 shell.destroy();flush_draws(Gtk)
 report['open_menu_teardown']=True
 (args.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

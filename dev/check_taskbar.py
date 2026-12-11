#!/usr/bin/env python3
"""Taskbar first-slice effects: no acceptance for unfinished controls."""
import argparse,json,os,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch,Mock
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
if os.environ.get('GDK_BACKEND')!='x11'or os.environ.get('WAYLAND_DISPLAY')or os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Owned X11 required')
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk
from win95lx.shell.app import Shell
from check_menu_seams import flush_draws
from win95lx.control_panel.taskbar_preferences import TaskbarPreferences
from win95lx.recent_documents import RecentDocuments
a.output.mkdir(parents=True,exist_ok=False)
with tempfile.TemporaryDirectory()as home,patch('pathlib.Path.home',return_value=Path(home)):
 shell=Shell(ROOT/'private/shell-assets');shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
 shell.action(('taskbar-properties',));w=shell.accessory_windows['taskbar-properties'];flush_draws(Gtk)
 assert ('apply',)not in w.command_actions
 w.action(('check','show_clock'));flush_draws(Gtk);assert shell.taskbar_preferences.show_clock;assert ('apply',)in w.command_actions
 w.action(('apply',));flush_draws(Gtk);assert not shell.taskbar_preferences.show_clock
 assert not any(h[-1]==('clock',)for h in shell.hits)
 assert not TaskbarPreferences.load(shell.taskbar_preferences_path).show_clock
 w.action(('check','show_clock'));w.action(('cancel',));flush_draws(Gtk);assert not shell.taskbar_preferences.show_clock
 shell.action(('taskbar-properties',));w=shell.accessory_windows['taskbar-properties'];flush_draws(Gtk)
 w.action(('check','show_clock'));w.action(('check','auto_hide'));w.action(('apply',));flush_draws(Gtk)
 assert shell.taskbar_preferences.auto_hide and shell.taskbar_preferences.show_clock
 with patch.object(shell,'launch_accessory')as launch:
  shell.action(('clock',),SimpleNamespace(type=Gdk.EventType.BUTTON_PRESS));launch.assert_not_called()
  shell.action(('clock',),SimpleNamespace(type=Gdk.EventType._2BUTTON_PRESS));launch.assert_called_once_with('datetime')
 file=Path(home)/'document.txt';file.write_text('keep');RecentDocuments().add(file);w.action(('clear',));assert not RecentDocuments().entries();assert file.read_text()=='keep'
 w.action(('advanced',));assert shell.state.active.kind=='start-folder'and shell.state.active.folder==0;w.present();flush_draws(Gtk)
 w.action(('tab',1));flush_draws(Gtk)
 image=Gdk.pixbuf_get_from_window(w.get_window(),0,0,*w.get_size());data=image.get_pixels();stride=image.get_rowstride();channels=image.get_n_channels()
 for left,top,width,height in ((288,282,13,18),(286,168,15,18)):
  for y in range(top,top+height):
   for x in range(left,left+width):assert tuple(data[y*stride+x*channels:y*stride+x*channels+3])==(192,192,192),'Stale baked-in button edge'
 Gdk.pixbuf_get_from_window(w.get_window(),0,0,*w.get_size()).savev(str(a.output/'properties.png'),'png',[],[])
 report={'status':'pass','show_clock_effect_and_persistence':True,'apply_cancel':True,'auto_hide_preference':True,'clock_single_vs_double':True,'clear_history_preserves_files':True,'incomplete':['always on top','compact Start menu','full Start Menu Programs tab','edge/size dragging','complete context commands'],'scope':'First slice, no native full-sheet pixel acceptance'}
 (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));w.destroy();shell.destroy()

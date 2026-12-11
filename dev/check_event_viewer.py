#!/usr/bin/env python3
"""Owned-X11 fixture regression; no native Event Viewer pixel acceptance."""
import os,sys,time,json,tempfile
from pathlib import Path
from unittest.mock import patch
import argparse
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'dev')]
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
if os.environ.get('GDK_BACKEND')!='x11'or os.environ.get('WAYLAND_DISPLAY')or os.environ.get('DISPLAY','').split('.')[0]in ('',':0',':1'):raise RuntimeError('Explicit isolated X11 required.')
args.output.mkdir(parents=True,exist_ok=False)
import gi;gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
from gi.repository import Gtk,Gdk,GLib
from win95lx.shell.app import Shell
from win95lx.shell.accessories import build
from win95lx.logging.events import event,JsonlWriter
from check_menu_seams import flush_draws
with tempfile.TemporaryDirectory()as d,patch('pathlib.Path.home',return_value=Path(d)):
 p=Path(d)/'events.jsonl';w=JsonlWriter(p)
 for i in range(40):w.append(event('Fixture event '+str(i),source='Renderer fixture',channel='System'if i%2 else'Application',severity=4 if i%3==0 else 1,code=str(1000+i)))
 shell=Shell(Path('private/shell-assets'));shell.disconnect_by_func(Gtk.main_quit);shell.show_all();flush_draws(Gtk)
 window=build('eventvwr',shell);window.show_all()
 def wait(predicate):
  stop=time.monotonic()+8
  while not predicate():
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   if time.monotonic()>stop:raise TimeoutError('Viewer did not settle')
   time.sleep(.002)
  flush_draws(Gtk)
 wait(lambda:not window.reading);window.path=p;window.refresh();wait(lambda:not window.reading and len(window.store)==40)
 window.query.set_text('event 17');wait(lambda:len(window.store)==1);assert '17'in window.store[0][5]
 window.query.set_text('');wait(lambda:len(window.store)==40)
 window.severity.set_active(2);wait(lambda:len(window.store)==14)
 assert all(row[0]=='Error'for row in window.store)
 window.query.set_text('event 17');wait(lambda:len(window.store)==0)
 window.query.set_text('');window.severity.set_active(0);wait(lambda:len(window.store)==40)
 window.store.set_sort_column_id(1,Gtk.SortType.ASCENDING);flush_draws(Gtk)
 # Unavailable source nodes cannot replace the selected readable dataset.
 prior=window.source;window.tree.get_selection().select_path(Gtk.TreePath.new_from_string('0:2'));flush_draws(Gtk);assert window.source==prior
 # Adapter exceptions must not strand the reader or prevent a later refresh.
 with patch('win95lx.apps.event_viewer.read_events',side_effect=OSError('fixture failure')):
  window.refresh();wait(lambda:not window.reading and 'could not be read'in window.status.get_text())
 window.refresh();wait(lambda:not window.reading and len(window.store)==40)
 window.table.get_selection().select_path(Gtk.TreePath.new_from_string('0'));details=[]
 def close_details():
  for top in Gtk.Window.list_toplevels():
   if isinstance(top,Gtk.Dialog)and top.get_title()=='Event Properties':
    details.append(True);top.response(Gtk.ResponseType.CLOSE);return False
  return True
 timer=GLib.timeout_add(50,close_details);window.properties();assert details
 pix=Gdk.pixbuf_get_from_window(window.get_window(),0,0,*window.get_size());pix.savev(str(args.output/'viewer.png'),'png',[],[])
 result={'rows':len(window.store),'literal_search':True,'severity_combined_search':True,'adapter_failure_and_retry':True,'scrollable_event_properties':True,'source_catalogue_unavailable_handled':True,'size':list(window.get_size()),'scope':'Fixture UI; no native Windows 2000 pixel claim.'}
 (args.output/'report.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
 window.destroy();shell.destroy()

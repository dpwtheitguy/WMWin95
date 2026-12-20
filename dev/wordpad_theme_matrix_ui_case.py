"""Current WordPad 13-preset appearance and editing-state retention inventory.
Controller-driven Apply on an owned guest display; not native pixel acceptance.
"""
from pathlib import Path
import sys,json,time,os,traceback

def run(a):
 sys.path.insert(0,str(a.source))
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk
 from win95lx.shell.app import Shell
 from win95lx.apps.desktop_themes import controller_for
 from win95lx.control_panel.theme_appearance import appearance
 def pump(delay=.1):
  until=time.monotonic()+delay
  while time.monotonic()<until:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.003)
  Gdk.Display.get_default().sync()
 shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump()
 shell.launch_accessory('wordpad');pump();window=shell.accessory_windows['wordpad'];window.resize(600,411);window.move(80,65);window.present();pump()
 controller=controller_for(shell);names=json.loads(Path(os.environ['WIN95LX_PRESET_NAMES']).read_text());assert len(names)==13
 rows=[];errors=[]
 def save(tag,theme,kind):
  root=Gdk.get_default_root_window();pix=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height());assert pix
  pix.savev(str(a.output/(tag+'.png')),'png',[],[])
  meta=dict(theme=theme,kind=kind,window=[*window.get_position(),*window.get_size()],colors=appearance.values['colors'],fonts=appearance.values['fonts'],metrics=appearance.values['metrics'],screen=[root.get_width(),root.get_height()],depth=root.get_visual().get_depth(),source=str(a.source),assets=str(a.assets),active=window.is_active(),view_focus=window.view.has_focus(),combo_metrics_qualified=window.win95_combo_metrics_qualified,combo_birth_scroll_width=window._combo_scroll_width)
  (a.output/(tag+'.json')).write_text(json.dumps(meta,indent=2)+'\n');return meta
 try:
  for index,name in enumerate(names):
   try:
    window.buffer.set_text('Theme retention sample');window.buffer.select_range(window.buffer.get_iter_at_offset(2),window.buffer.get_iter_at_offset(9));before=window.buffer.get_text(window.buffer.get_start_iter(),window.buffer.get_end_iter(),True);selected=[i.get_offset()for i in window.buffer.get_selection_bounds()]
    controller.select(name,('colors','fonts','metrics'));controller.apply();window.present();pump()
    assert window.buffer.get_text(window.buffer.get_start_iter(),window.buffer.get_end_iter(),True)==before
    assert [i.get_offset()for i in window.buffer.get_selection_bounds()]==selected
    existing=save('%02d-existing'%index,name,'existing')
    window.buffer.set_modified(False);window.destroy();pump();shell.launch_accessory('wordpad');pump();window=shell.accessory_windows['wordpad'];window.resize(600,411);window.move(80,65);window.present();pump();fresh=save('%02d-fresh'%index,name,'fresh')
    assert existing['colors']==fresh['colors']and existing['fonts']==fresh['fonts']and existing['metrics']==fresh['metrics']
    rows.append(dict(theme=name,passed=True,existing=existing,fresh=fresh))
   except Exception as error:
    errors.append(dict(theme=name,error=repr(error),traceback=traceback.format_exc()))
   (a.output/'progress.json').write_text(json.dumps(dict(rows=rows,errors=errors),indent=2)+'\n')
  (a.output/'result.json').write_text(json.dumps(dict(passed=not errors,themes=len(rows),errors=errors,scope=__doc__),indent=2)+'\n');assert not errors,errors
 finally:
  window.destroy();shell.destroy();pump()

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
 rows=[];errors=[];expected_rects=json.loads(Path(os.environ['WIN95LX_MENU_RECTS']).read_text())
 def save(tag,theme,kind):
  root=Gdk.get_default_root_window();deadline=time.monotonic()+3
  while True:
   pix=Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height());assert pix
   raw=pix.get_pixels();stride=pix.get_rowstride();channels=pix.get_n_channels()
   left=200*stride+95*channels;right=200*stride+110*channels
   if raw[left:left+3]==raw[right:right+3]:break
   assert time.monotonic()<deadline,('natural caret phase',theme,kind)
   pump(.02)
  pix.savev(str(a.output/(tag+'.png')),'png',[],[])
  layout=getattr(window,'win95_caption_layout',None)
  meta=dict(caption_layout=repr(layout),caption_commands_qualified=getattr(window,'win95_caption_commands_qualified',None),theme=theme,kind=kind,window=[*window.get_position(),*window.get_size()],colors=appearance.values['colors'],fonts=appearance.values['fonts'],metrics=appearance.values['metrics'],screen=[root.get_width(),root.get_height()],depth=root.get_visual().get_depth(),source=str(a.source),assets=str(a.assets),active=window.is_active(),view_focus=window.view.has_focus(),combo_metrics_qualified=window.win95_combo_metrics_qualified,combo_birth_scroll_width=window._combo_scroll_width)
  meta['menu_headings']=[[*item.translate_coordinates(window,0,0),item.get_allocated_width(),item.get_allocated_height()]for item in window.menubar.get_children()]
  assert meta['menu_headings']==expected_rects[theme],(theme,kind,meta['menu_headings'],expected_rects[theme])
  (a.output/(tag+'.json')).write_text(json.dumps(meta,indent=2)+'\n');return meta
 try:
  for index,name in enumerate(names):
   try:
    window.buffer.set_text('Theme retention sample');window.buffer.select_range(window.buffer.get_iter_at_offset(2),window.buffer.get_iter_at_offset(9));before=window.buffer.get_text(window.buffer.get_start_iter(),window.buffer.get_end_iter(),True);selected=[i.get_offset()for i in window.buffer.get_selection_bounds()]
    controller.select(name,('colors','fonts','metrics'));controller.apply();window.present();pump()
    assert window.buffer.get_text(window.buffer.get_start_iter(),window.buffer.get_end_iter(),True)==before
    assert [i.get_offset()for i in window.buffer.get_selection_bounds()]==selected
    window.buffer.set_text('');window.view.grab_focus();window.present();pump()
    existing=save('%02d-existing'%index,name,'existing')
    window.buffer.set_modified(False);window.destroy();pump();shell.launch_accessory('wordpad');pump();window=shell.accessory_windows['wordpad'];window.resize(600,411);window.move(80,65);window.present();pump();fresh=save('%02d-fresh'%index,name,'fresh')
    assert existing['colors']==fresh['colors']and existing['fonts']==fresh['fonts']and existing['metrics']==fresh['metrics']
    rows.append(dict(theme=name,passed=True,existing=existing,fresh=fresh))
   except Exception as error:
    errors.append(dict(theme=name,error=repr(error),traceback=traceback.format_exc()))
   (a.output/'progress.json').write_text(json.dumps(dict(rows=rows,errors=errors),indent=2)+'\n')
  controller.select('Leonardo da Vinci (256 color)',('colors','fonts','metrics'));controller.apply();window.present();pump()
  import ctypes as C
  x=C.CDLL('libX11.so.6');xt=C.CDLL('libXtst.so.6');x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p;d=x.XOpenDisplay(None);assert d
  x.XDefaultRootWindow.argtypes=[C.c_void_p];x.XDefaultRootWindow.restype=C.c_ulong;x.XWarpPointer.argtypes=[C.c_void_p,C.c_ulong,C.c_ulong,C.c_int,C.c_int,C.c_uint,C.c_uint,C.c_int,C.c_int];x.XSync.argtypes=[C.c_void_p,C.c_int];xt.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];x.XCloseDisplay.argtypes=[C.c_void_p]
  x.XStringToKeysym.argtypes=[C.c_char_p];x.XStringToKeysym.restype=C.c_ulong;x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint;xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
  def point(xx,yy):x.XWarpPointer(d,0,x.XDefaultRootWindow(d),0,0,0,0,xx,yy);x.XSync(d,False);pump(.08)
  def click(xx,yy):
   point(xx,yy);assert xt.XTestFakeButtonEvent(d,1,True,0);assert xt.XTestFakeButtonEvent(d,1,False,0);x.XSync(d,False);pump(.15)
  def keys(*names):
   codes=[x.XKeysymToKeycode(d,x.XStringToKeysym(name.encode()))for name in names];assert all(codes)
   for code in codes:assert xt.XTestFakeKeyEvent(d,code,True,0)
   for code in reversed(codes):assert xt.XTestFakeKeyEvent(d,code,False,0)
   x.XSync(d,False);pump(.15)
  input_rows=[]
  try:
   for index,name in enumerate(names):
    controller.select(name,('colors','fonts','metrics'));controller.apply();window.present();pump()
    items=window.menubar.get_children();wx,wy=window.get_position();rects=expected_rects[name]
    xx,yy,ww,hh=rects[0];click(wx+xx+ww//2,wy+yy+hh//2)
    assert items[0].get_submenu().get_mapped(),('File did not open',name)
    root=Gdk.get_default_root_window();Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height()).savev(str(a.output/('%02d-file-open.png'%index)),'png',[],[])
    xx,yy,ww,hh=rects[1];point(wx+xx+ww//2,wy+yy+hh//2);pump(.15)
    assert not items[0].get_submenu().get_mapped()and items[1].get_submenu().get_mapped(),('File-to-Edit hover failed',name)
    root=Gdk.get_default_root_window();Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height()).savev(str(a.output/('%02d-edit-open.png'%index)),'png',[],[])
    keys('Escape');assert not any(item.get_submenu().get_mapped()for item in items)
    point(root.get_width()-2,root.get_height()-2);keys('Alt_L','e');assert items[1].get_submenu().get_mapped(),('Alt+E failed',name)
    keys('Escape');assert not any(item.get_submenu().get_mapped()for item in items)
    input_rows.append(dict(theme=name,file_click=True,edit_hover=True,escape=True,alt_e=True))
    (a.output/'menu-input.json').write_text(json.dumps(input_rows,indent=2)+'\n')
   controller.select('Leonardo da Vinci (256 color)',('colors','fonts','metrics'));controller.apply();window.present();pump()
   wx,wy=window.get_position();x.XWarpPointer(d,0,x.XDefaultRootWindow(d),0,0,0,0,wx+577,wy+21);x.XSync(d,False)
   assert xt.XTestFakeButtonEvent(d,1,True,0);assert xt.XTestFakeButtonEvent(d,1,False,0);x.XSync(d,False);pump(.3)
   realized=window.get_realized()
   if realized:
    root=Gdk.get_default_root_window();Gdk.pixbuf_get_from_window(root,0,0,root.get_width(),root.get_height()).savev(str(a.output/'close-edge-failed.png'),'png',[],[])
   (a.output/'close-edge.json').write_text(json.dumps(dict(point=[577,21],window_realized_after=realized,passed=not realized))+'\n')
   assert not realized,'caption20 close edge was not routed to Close'
  finally:x.XCloseDisplay(d)
  (a.output/'result.json').write_text(json.dumps(dict(passed=not errors,themes=len(rows),errors=errors,scope=__doc__),indent=2)+'\n');assert not errors,errors
 finally:
  window.destroy();shell.destroy();pump()

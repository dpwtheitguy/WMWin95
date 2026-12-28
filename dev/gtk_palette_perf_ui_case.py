"""Bounded actual GTK repaint comparison with/without only the new gap painter.

The disabled-painter baseline is a test patch, never a product palette bypass.
Both paths still run the normal full-frame palette conversion.
"""
import sys,time,json,statistics,os
from unittest.mock import patch

def run(a):
 sys.path.insert(0,str(a.source))
 import gi
 gi.require_version('Gtk','3.0');gi.require_foreign('cairo')
 from gi.repository import Gtk,Gdk,GdkPixbuf,GLib
 from win95lx.shell.app import Shell
 from win95lx.shell.accessories import build
 from win95lx.apps import event_viewer as viewer,gtk_background as background
 from win95lx.apps.desktop_themes import controller_for
 from win95lx.control_panel.theme_appearance import appearance
 from win95lx.logging.events import event,ReadResult
 from win95lx.logging.sources import SOURCES
 records=tuple(event('Synthetic performance record '+str(i),source='Network')for i in range(48))
 class Broker:
  def catalogue(self):return [dict(id=s.id,label=s.label,available=False,reason='Performance fixture')for s in SOURCES]
  def read(self,*_,**kw):return ReadResult(())
 patch.object(viewer,'LogClient',Broker).start();patch.object(viewer,'read_events',lambda _:ReadResult(records)).start()
 def pump(delay=.005):
  end=time.monotonic()+delay
  while time.monotonic()<end:
   while Gtk.events_pending():Gtk.main_iteration_do(False)
   time.sleep(.001)
 shell=Shell(a.assets);shell.disconnect_by_func(Gtk.main_quit);shell.show_all();pump(.2)
 win=build('eventvwr',shell);win.show_all();win.present()
 until=time.monotonic()+8
 while win.reading or len(win.store)!=48:
  assert time.monotonic()<until;pump()
 c=controller_for(shell);colors=c.themes['Dangerous Creatures (256 color)']['colors'];appearance.update('colors',colors);pump(.15)
 rgb=bytes(v for i in range(256)for v in(i,(i*17)%256,(i*37)%256))
 picture=GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(rgb),GdkPixbuf.Colorspace.RGB,False,8,16,16,48)
 win.store[0][7]=picture;pump(.1)
 from win95lx.control_panel import display_preferences as dp
 native_convert=dp.color_surface;counts=[]
 def count_colors(surface,palette):
  import struct
  counts.append(len(set(struct.unpack('='+str(surface.get_width()*surface.get_height())+'I',surface.get_data()))))
  return native_convert(surface,palette)
 with patch.object(dp,'color_surface',count_colors):win.queue_draw();pump(.1)
 assert counts and max(counts)>256,counts
 stats=[];operations=[];phase=['warm'];start=[None];original=background._paint
 def before(*_):start[0]=(time.perf_counter(),time.process_time())
 def after(*_):
  wall,cpu=start[0];stats.append(dict(phase=phase[0],wall_ms=(time.perf_counter()-wall)*1000,cpu_ms=(time.process_time()-cpu)*1000))
 win.connect('draw',before);win.connect_after('draw',after)
 def instrument(widget,cr,bounds,exclusions):
  regions=widget.get_toplevel().win95_register_qualified_region.__self__;n=len(regions);t=time.perf_counter()
  result=original(widget,cr,bounds,exclusions)
  operations.append(dict(phase=phase[0],ms=(time.perf_counter()-t)*1000,bytes=sum(r.mask.get_stride()*r.mask.get_height()for r in regions[n:]if hasattr(r,'mask'))))
  return result
 def frame():
  count=len(stats);win.queue_draw();until=time.monotonic()+3
  while len(stats)==count:
   assert time.monotonic()<until;pump()
 for width,height in ((740,440),)+(((1100,600),)if a.size=='1280x720'else()):
  win.resize(width,height);win.move(30,30);pump(.15)
  for lap in range(3):
   # Counterbalance to avoid attributing font/cache warming to the painter.
   for enabled in ((False,True)if lap%2==0 else(True,False)):
    phase[0]=f'{width}x{height}-'+('enabled'if enabled else'disabled')
    with patch.object(background,'_paint',instrument if enabled else lambda *args:False):
     for _ in range(12):frame()
 summary=[]
 for name in sorted(set(r['phase']for r in stats) - {'warm'}):
  values=[r for r in stats if r['phase']==name];ops=[r for r in operations if r['phase']==name];cpu=sorted(r['cpu_ms']for r in values)
  summary.append(dict(phase=name,frames=len(values),median_cpu_ms=statistics.median(cpu),p95_cpu_ms=cpu[int((len(cpu)-1)*.95)],max_cpu_ms=max(cpu),paint_operations=len(ops),mean_operation_ms=statistics.mean(r['ms']for r in ops)if ops else 0,max_operation_bytes=max((r['bytes']for r in ops),default=0)))
 (a.output/'measurements.json').write_text(json.dumps(dict(scope=__doc__,size=a.size,preflight_color_counts=counts,summary=summary,frames=stats,operations=operations),indent=2)+'\n')
 (a.output/'result.json').write_text(json.dumps(dict(passed=True,rows=summary,size=a.size,scope=__doc__),indent=2)+'\n');win.destroy();shell.destroy();pump()

import unittest,tempfile,json,zlib,hashlib,sys,os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from copy import deepcopy
import cairo
sys.path.insert(0,os.environ.get('WIN95LX_SOURCE_ROOT',str(Path(__file__).resolve().parents[1]/'src')))
from win95lx.control_panel import display_body as m
from win95lx.control_panel.theme_appearance import appearance,DEFAULTS,DEFAULT_COLORS
from win95lx.apps.theme_frame import SYSTEM_COLORS
from win95lx.shell.widgets import Painter

class BodyTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);m._CACHE.clear();self.values=appearance.values;self.state=appearance.color_state;appearance.values=deepcopy(DEFAULTS);appearance.color_state=None
  self.addCleanup(self.restore)
  self.base=[list(DEFAULT_COLORS[r])for r in SYSTEM_COLORS]
  self.original=cairo.ImageSurface(cairo.FORMAT_RGB24,4,4);c=cairo.Context(self.original);c.set_source_rgb(192/255,192/255,192/255);c.paint();c.set_source_rgb(0,128/255,128/255);c.rectangle(1,0,1,1);c.fill()
  self.cells=bytes([15]+[254]*15);self.preview=bytes([254,1]+[254]*14)
 def restore(self):appearance.values=self.values;appearance.color_state=self.state;m._CACHE.clear()
 def pixel(self,surface,x=0,y=0):surface.flush();d=surface.get_data();o=y*surface.get_stride()+x*4;return tuple(d[o+n]for n in(2,1,0))
 def manifest(self,cells=None):
  data=zlib.compress(cells or self.cells);(self.root/'mask.z').write_bytes(data)
  row=dict(path='mask.z',sha256=hashlib.sha256(data).hexdigest(),surface_sha256=m.surface_digest(self.original),source_mismatch=0)
  d=dict(schema=1,roles=list(SYSTEM_COLORS),validated_sources=True,baseline=self.base,items={'background':dict(dimensions=[4,4],sources=[row])});self.save(d);return d
 def save(self,d):(self.root/'display-role-planes.json').write_text(json.dumps(d))
 def shell(self):return SimpleNamespace(assets=self.root,_display_monitor_initial=(appearance.values['colors'],appearance.color_state))
 def colors(self):v=deepcopy(DEFAULT_COLORS);v['ButtonFace']=[216,192,160];v['Background']=[0,0,0];appearance.values['colors']=v;return v
 def test_coordinate_role_changes_only_owned_pixel(self):
  f=m.BodyFrame(self.original,self.cells,self.base);self.colors();s=f.surface();self.assertEqual(self.pixel(s),(216,192,160));self.assertEqual(self.pixel(s,2),(192,192,192));self.assertEqual(self.pixel(self.original),(192,192,192))
 def test_unknown_stays_original(self):
  f=m.BodyFrame(self.original,bytes([255]*16),self.base);self.colors();self.assertEqual(self.pixel(f.surface()),(192,192,192))
 def test_source_shape_mismatch_stays_original(self):
  f=m.BodyFrame(self.original,bytes([1]+[254]*15),self.base);self.colors();self.assertEqual(f.source_mismatch,1);self.assertEqual(self.pixel(f.surface()),(192,192,192))
 def test_bitmap_snapshot_survives_current_color_change_then_refreshes(self):
  f=m.BodyFrame(self.original,self.cells,self.base);f.preview=m.BodyFrame(self.original,self.preview,self.base);f.preview_snapshot=(appearance.values['colors'],None);v=self.colors();first=f.surface();self.assertEqual(self.pixel(first),(216,192,160));self.assertEqual(self.pixel(first,1),(0,128,128));f.preview_snapshot=(v,None);self.assertEqual(self.pixel(f.surface(),1),(0,0,0));self.assertEqual(self.pixel(self.original,1),(0,128,128))
 def test_cache_reuses_surface_until_palette_changes(self):
  f=m.BodyFrame(self.original,self.cells,self.base);first=f.surface();self.assertIs(f.surface(),first);self.colors();self.assertIsNot(f.surface(),first)
 def test_bad_role_and_length_rejected(self):
  for cells in[bytes([253]*16),bytes(15)]:
   with self.assertRaises(ValueError):m.BodyFrame(self.original,cells,self.base)
 def test_bad_baseline_bool_rejected(self):
  b=deepcopy(self.base);b[0][0]=True
  with self.assertRaises(ValueError):m.BodyFrame(self.original,self.cells,b)
 def test_validated_surface_binding_loads_once(self):
  self.manifest();first=m.prepare(self.shell(),'background',self.original)
  with patch.object(Path,'read_bytes',side_effect=AssertionError('Repeat I/O')):self.assertIs(m.prepare(self.shell(),'background',self.original),first)
 def test_schema_bool_rejected(self):
  d=self.manifest();d['schema']=True;self.save(d)
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
 def test_changed_source_rejected(self):
  self.manifest();c=cairo.Context(self.original);c.set_source_rgb(1,0,0);c.paint()
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
  self.assertFalse(m._CACHE)
 def test_changed_payload_rejected(self):
  self.manifest();(self.root/'mask.z').write_bytes(b'changed')
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
  self.assertFalse(m._CACHE)
 def test_trailing_zlib_rejected(self):
  d=self.manifest();p=self.root/'mask.z';p.write_bytes(p.read_bytes()+b'extra');d['items']['background']['sources'][0]['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();self.save(d)
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
 def test_excess_decompression_bounded(self):
  d=self.manifest(bytes([15])*100000);d['items']['background']['dimensions']=[4,4];self.save(d)
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
 def test_path_escape_rejected(self):
  d=self.manifest();d['items']['background']['sources'][0]['path']='../mask.z';self.save(d)
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
 def test_duplicate_source_binding_rejected(self):
  d=self.manifest();rows=d['items']['background']['sources'];rows.append(dict(rows[0]));self.save(d)
  with self.assertRaises(ValueError):m.prepare(self.shell(),'background',self.original)
 def test_paint_does_not_prepare_read_or_decompress(self):
  self.manifest();sh=self.shell();m.prepare(sh,'background',self.original);self.colors();out=cairo.ImageSurface(cairo.FORMAT_RGB24,4,4);p=Painter(cairo.Context(out),None)
  with patch.object(Path,'read_bytes',side_effect=AssertionError('Paint I/O')),patch.object(m,'prepare',side_effect=AssertionError('Paint prepare')),patch.object(zlib,'decompressobj',side_effect=AssertionError('Paint decode')):
   m.draw(p,self.original,0,0,sh,'background');m.draw(p,self.original,0,0,sh,'background')
  self.assertEqual(self.pixel(out),(216,192,160))
 def test_indexed_outline_vectors_and_nature(self):
  from win95lx.control_panel.system_colors import SystemColors
  vectors=[([0,0,128],(255,255,0)),([0,0,0],(255,255,255)),([0,128,0],(255,0,255)),([192,192,192],(128,128,128)),([128,128,128],(192,192,192))]
  for wanted,expected in vectors:
   colors=deepcopy(DEFAULT_COLORS);colors['Hilight']=wanted;state=SystemColors.prepare(colors,{})
   self.assertEqual(m.indexed_outline_color(state),expected)
 def test_indexed_outline_requires_qualified_solid_device_index(self):
  self.assertIsNone(m.indexed_outline_color(None))
  for tile in[bytes([0,1])*32,bytes(63)]:
   state=SimpleNamespace(indices={'Hilight':tile},unqualified=frozenset(),palette=())
   self.assertIsNone(m.indexed_outline_color(state))
 def test_initial_cpl_bitmap_snapshot_differs_from_page_entry(self):
  f=m.BodyFrame(self.original,self.cells,self.base);f.preview=m.BodyFrame(self.original,self.preview,self.base)
  sh=self.shell();self.colors();m._CACHE[(self.original,'settings')]=f
  out=cairo.ImageSurface(cairo.FORMAT_RGB24,4,4);p=Painter(cairo.Context(out),None)
  m.draw(p,self.original,0,0,sh,'settings');self.assertEqual(self.pixel(out,1),(0,128,128))
  m._CACHE.clear();m._CACHE[(self.original,'background')]=f;sh._display_body_page=None
  m.draw(p,self.original,0,0,sh,'background');self.assertEqual(self.pixel(out,1),(0,0,0))
 def test_cache_bounded(self):
  self.manifest();originals=[]
  for i in range(20):
   image=cairo.ImageSurface(cairo.FORMAT_RGB24,4,4);c=cairo.Context(image);c.set_source_surface(self.original);c.paint();originals.append(image);m.prepare(self.shell(),'background',image)
  self.assertEqual(len(m._CACHE),16)

class AtomicPreflightTests(unittest.TestCase):
 def test_partial_preparation_failure_preserves_cache_and_page_state(self):
  from collections import OrderedDict
  original=m._CACHE.copy();self.addCleanup(lambda:(m._CACHE.clear(),m._CACHE.update(original)))
  sentinel=object();m._CACHE.clear();m._CACHE[('old','background')]=sentinel
  sh=SimpleNamespace(background_frame=object(),background_enabled=object(),settings_frame=object(),_display_body_page='old',_display_monitor_initial='previous')
  def prepare(shell,kind,image):
   m._CACHE[(image,kind)]=object()
   if kind=='settings':raise OSError('owned test failure')
   return True
  with patch.object(m,'prepare',side_effect=prepare),patch('win95lx.control_panel.screen_saver.frame_for',return_value=object()):
   with self.assertRaises(ValueError):m.warm(sh)
  self.assertEqual(list(m._CACHE.items()),[(('old','background'),sentinel)])
  self.assertEqual(sh._display_body_page,'old');self.assertEqual(sh._display_monitor_initial,'previous')
 def test_missing_frame_cannot_publish_a_new_monitor_snapshot(self):
  sh=SimpleNamespace(background_frame=None,background_enabled=object(),settings_frame=object(),_display_body_page='old',_display_monitor_initial='previous')
  with patch('win95lx.control_panel.screen_saver.frame_for',return_value=object()):
   with self.assertRaises(ValueError):m.warm(sh)
  self.assertEqual(sh._display_monitor_initial,'previous');self.assertEqual(sh._display_body_page,'old')

if __name__=='__main__':unittest.main(verbosity=2)

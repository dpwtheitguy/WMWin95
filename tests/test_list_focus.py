import sys
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.list_focus import prepare, prepare_combo
from win95lx.control_panel.system_colors import SystemColors
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
from win95lx.apps.theme_frame import SYSTEM_COLORS

class ListFocusTests(unittest.TestCase):
 def state(self,vector=None):
  from win95lx.control_panel.display_preferences import VGA
  colors=dict(DEFAULT_COLORS)
  if vector is not None:
   colors={name:VGA[(i%16 if vector==0 else (i%16+1+i//16)%16)]for i,name in enumerate(SYSTEM_COLORS)}
  return SystemColors.prepare(colors,{})
 def rendered(self,state,origin=(0,0),glyph=False):
  model=prepare(state,dotted=True);self.assertIsNotNone(model)
  surface=cairo.ImageSurface(cairo.FORMAT_RGB24,16,20);cr=cairo.Context(surface)
  p=NS(cr=cr,font=NS(glyph=lambda char:(1,((0,0),))))
  with patch.object(Path,'read_bytes',side_effect=AssertionError('warm I/O')):
   model.draw(p,'a'if glyph else '',origin[0],origin[1],(*origin,10,13),origin)
  surface.flush()
  def pixel(x,y):
   import struct
   value=struct.unpack_from('=I',surface.get_data(),y*surface.get_stride()+4*x)[0]
   return ((value>>16)&255,(value>>8)&255,value&255)
  return pixel
 def test_stock_dotted_index_inversion(self):
  p=self.rendered(self.state());self.assertEqual(p(0,0),(0,0,128));self.assertEqual(p(1,0),(255,255,0));self.assertEqual(p(0,1),(255,255,0))
 def test_first_native_vector_uses_dc_colors(self):
  p=self.rendered(self.state(0));self.assertEqual(p(0,0),(128,0,128));self.assertEqual(p(1,0),(128,128,128))
 def test_second_native_vector_uses_dc_colors(self):
  p=self.rendered(self.state(1));self.assertEqual(p(0,0),(192,192,192));self.assertEqual(p(1,0),(128,128,128))
 def test_glyph_pixels_receive_their_own_xor(self):
  p=self.rendered(self.state(),glyph=True);self.assertEqual(p(0,0),(255,255,255));self.assertEqual(p(2,0),(0,0,128))
 def test_brush_origin_translates_with_list(self):
  p=self.rendered(self.state(),origin=(3,4));self.assertEqual(p(3,4),(0,0,128));self.assertEqual(p(4,4),(255,255,0))
 def test_unmodeled_middle_palette_is_not_qualified(self):
  state=self.state();effective=dict(state.effective,WindowText=state.palette[4]);indices=dict(state.indices,Hilight=bytes([8])*64)
  self.assertIsNone(prepare(NS(palette=state.palette,effective=effective,indices=indices),dotted=True))
 def test_unprepared_mode_is_not_qualified(self):self.assertIsNone(prepare(None))
 def test_repeated_preparation_reuses_patterns(self):
  state=self.state();self.assertIs(prepare(state),prepare(state))
 def test_solid_profile_border_uses_window_brush(self):
  surface=cairo.ImageSurface(cairo.FORMAT_RGB24,10,13);cr=cairo.Context(surface)
  model=prepare(self.state());p=NS(cr=cr,font=None)
  model.draw(p,'',0,0,(0,0,10,13),(0,0))
  surface.flush();import struct
  self.assertTrue(all(struct.unpack_from('=I',surface.get_data(),4*x)[0]&0xffffff==0xffff00 for x in range(10)))
 def test_empty_solid_list_focus_is_fixed_black(self):
  for state in (self.state(),self.state(0),self.state(1)):
   surface=cairo.ImageSurface(cairo.FORMAT_RGB24,10,13);cr=cairo.Context(surface);cr.set_source_rgb(1,1,1);cr.paint()
   prepare(state).draw(NS(cr=cr,font=None),'',0,0,(0,0,10,13),(0,0),empty=True)
   surface.flush();import struct
   self.assertTrue(all(struct.unpack_from('=I',surface.get_data(),4*x)[0]&0xffffff==0 for x in range(10)))
 def test_combo_dc_uses_selection_colors_in_each_native_vector(self):
  # Native timezone/month perimeter captures use HilightText/Hilight DC colors,
  # unlike the APPWIZ list's WindowText/Window pair. These expected VGA colors
  # are measured outputs, not RGB inversion of the input color.
  for vector,expected in ((None,(255,255,0)),(0,(128,128,0)),(1,(128,0,0))):
   surface=cairo.ImageSurface(cairo.FORMAT_RGB24,10,13);cr=cairo.Context(surface)
   model=prepare_combo(self.state(vector),dotted=True);self.assertIsNotNone(model)
   model.draw(NS(cr=cr,font=None),'',0,0,(0,0,10,13),(0,0))
   surface.flush();value=__import__('struct').unpack_from('=I',surface.get_data(),0)[0]
   self.assertEqual(((value>>16)&255,(value>>8)&255,value&255),expected)
 def test_combo_unprepared_or_patterned_selection_remains_unqualified(self):
  self.assertIsNone(prepare_combo(None));state=self.state()
  self.assertIsNone(prepare_combo(NS(palette=state.palette,effective=state.effective,
                                   indices=dict(state.indices,Hilight=bytes(range(64))))))
 def test_combo_preparation_is_cached_separately_from_list_dc(self):
  state=self.state(0)
  self.assertIs(prepare_combo(state,dotted=True),prepare_combo(state,dotted=True))
  self.assertIsNot(prepare_combo(state,dotted=True),prepare(state,dotted=True))

if __name__=='__main__':unittest.main()

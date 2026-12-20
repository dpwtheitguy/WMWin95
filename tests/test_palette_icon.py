"""Icon DDB lifetime contracts; original-VM pixels/API have separate gates."""
from copy import deepcopy
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch
import cairo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.palette_icon import PaletteIcon,nearest_index
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS
from win95lx.control_panel.system_colors import SystemColors


def source(color=(0,0,191),alpha=1):
 image=cairo.ImageSurface(cairo.FORMAT_ARGB32,16,16);cr=cairo.Context(image)
 cr.set_source_rgba(*(v/255 for v in color),alpha);cr.rectangle(0,0,1,1);cr.fill();return image


def pixel(sprite):
 sprite.surface.flush();value=struct.unpack_from('=I',sprite.surface.get_data())[0]
 return(value>>16&255,value>>8&255,value&255,value>>24)


class PaletteIconTests(unittest.TestCase):
 def test_default_blue_is_nearest_stock_palette_color(self):
  model=PaletteIcon(source());sprite=model.prepare(SystemColors.prepare(DEFAULT_COLORS,{}))
  self.assertTrue(model.qualified);self.assertEqual(pixel(sprite),(0,0,128,255))
 def test_live_change_preserves_birth_index_while_new_window_uses_new_slot(self):
  default=SystemColors.prepare(DEFAULT_COLORS,{});model=PaletteIcon(source());model.prepare(default)
  colors=deepcopy(DEFAULT_COLORS);colors['ButtonFace']=[0,0,180];blue=SystemColors.prepare(colors,{},default)
  self.assertEqual(pixel(model.prepare(blue)),(0,0,128,255))
  self.assertEqual(pixel(PaletteIcon(source()).prepare(blue)),(0,0,183,255))
 def test_cached_index_recolors_through_default_palette_after_custom_birth(self):
  colors=deepcopy(DEFAULT_COLORS);colors['ButtonFace']=[0,0,180];blue=SystemColors.prepare(colors,{})
  model=PaletteIcon(source());model.prepare(blue)
  self.assertEqual(pixel(model.prepare(SystemColors.prepare(DEFAULT_COLORS,{},blue))),(167,200,240,255))
 def test_transparency_is_not_qualified_as_opaque_art(self):
  sprite=PaletteIcon(source()).prepare(SystemColors.prepare(DEFAULT_COLORS,{}));sprite.coverage.flush()
  data=bytes(sprite.coverage.get_data());self.assertEqual(data[0],255);self.assertEqual(data[1],0)
  self.assertEqual(struct.unpack_from('=I',sprite.surface.get_data(),4)[0],0)
 def test_warm_recolor_never_reloads_or_recalculates_birth_mapping(self):
  default=SystemColors.prepare(DEFAULT_COLORS,{});model=PaletteIcon(source());sprite=model.prepare(default)
  colors=deepcopy(DEFAULT_COLORS);colors['ButtonFace']=[0,0,180]
  with patch.object(Path,'read_bytes',side_effect=AssertionError('warm I/O')),patch('win95lx.control_panel.palette_icon.nearest_index',side_effect=AssertionError('birth recalculation')):
   self.assertIs(model.prepare(default),sprite)
   self.assertEqual(pixel(model.prepare(SystemColors.prepare(colors,{},default))),(0,0,128,255))
 def test_unknown_sources_and_sizes_are_rejected(self):
  for image in(source((1,2,3)),source(alpha=.5),cairo.ImageSurface(cairo.FORMAT_ARGB32,32,32)):
   with self.assertRaises(ValueError):PaletteIcon(image)
 def test_truecolor_and_cross_depth_lifetime_are_not_silently_qualified(self):
  model=PaletteIcon(source());self.assertEqual(pixel(model.prepare(None)),(0,0,191,255));self.assertFalse(model.qualified)
  model.prepare(SystemColors.prepare(DEFAULT_COLORS,{}));self.assertFalse(model.qualified)
 def test_nearest_tie_retains_first_entry_as_native_api_does(self):
  palette=list(SystemColors.prepare(DEFAULT_COLORS,{}).palette);palette[9]=(0,0,254)
  self.assertEqual(nearest_index((0,0,191),palette),4)


if __name__=='__main__':unittest.main()

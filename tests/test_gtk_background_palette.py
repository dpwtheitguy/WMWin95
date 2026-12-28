"""Actual final conversion of role gaps, including ordinary identical-RGB holes."""
import sys,unittest
from types import SimpleNamespace
from unittest.mock import patch
import cairo
from win95lx.apps.gtk_background import _paint
from win95lx.control_panel.theme_appearance import appearance
from win95lx.control_panel.display_preferences import install_palette_filter

class Owner:
 def connect(self,name,callback):self.before=callback
 def connect_after(self,name,callback):self.after=callback
 def get_allocated_width(self):return 100
 def get_allocated_height(self):return 60
class BackgroundPaletteTests(unittest.TestCase):
 def setUp(self):
  old=appearance.color_state;self.addCleanup(lambda:setattr(appearance,'color_state',old))
  appearance.color_state=SimpleNamespace(dynamic=True,brushes={'Window':(184,184,184)},display={'Window':(184,184,184)},unqualified=frozenset())
  self.owner=Owner();self.regions=[];self.owner.win95_register_qualified_region=self.regions.append
  install_palette_filter(self.owner,lambda:1,qualified_regions=lambda:self.regions,begin_frame=self.regions.clear)
  self.child=SimpleNamespace(get_toplevel=lambda:self.owner,get_allocated_width=lambda:70,get_allocated_height=lambda:40)
  self.image=cairo.ImageSurface(cairo.FORMAT_RGB24,100,60);self.cr=cairo.Context(self.image)
 def start(self):
  self.owner.before(self.owner,self.cr)
  # More than256 colors forces the same whole-surface path as the failing GUI.
  for y in range(60):
   for x in range(100):
    self.cr.set_source_rgb(x/100,y/60,(x+y)%61/61);self.cr.rectangle(x,y,1,1);self.cr.fill()
  self.cr.set_source_rgb(184/255,184/255,184/255);self.cr.rectangle(0,0,80,45);self.cr.fill()
 def pixel(self,x,y):
  self.image.flush();data=self.image.get_data();i=y*self.image.get_stride()+x*4
  return tuple(data[i+n]for n in((2,1,0)if sys.byteorder=='little'else(1,2,3)))
 def finish(self):self.owner.after(self.owner,self.cr)
 def test_role_survives_and_identical_rgb_ordinary_hole_converts(self):
  self.start();self.cr.save();self.cr.translate(5,4)
  _paint(self.child,self.cr,(0,0,70,40),[(12,8,9,7)])
  self.cr.restore();self.finish()
  self.assertEqual(self.pixel(7,6),(184,184,184))
  self.assertEqual(self.pixel(18,14),(188,188,188))
  self.assertEqual(self.pixel(77,42),(188,188,188))
 def test_damage_bounds_limit_mask_memory_and_do_not_claim_unpainted_pixels(self):
  self.start();self.cr.save();self.cr.translate(5,4);self.cr.rectangle(3,2,5,4);self.cr.clip()
  _paint(self.child,self.cr,(0,0,70,40),[]);self.cr.restore();self.finish()
  self.assertEqual(sum(r.mask.get_width()*r.mask.get_height()for r in self.regions),20)
  self.assertEqual(self.pixel(9,7),(184,184,184));self.assertEqual(self.pixel(6,5),(188,188,188))
 def test_next_frame_ordinary_content_revokes_previous_role(self):
  self.start();_paint(self.child,self.cr,(0,0,70,40),[]);self.finish();self.assertEqual(self.pixel(7,6),(184,184,184))
  self.start();_paint(self.child,self.cr,(0,0,70,40),[(0,0,70,40)]);self.finish()
  self.assertEqual(self.pixel(7,6),(188,188,188));self.assertEqual(self.regions,[])
 def test_unknown_brush_never_gains_qualification(self):
  appearance.color_state.unqualified=frozenset(('Window',));self.start();_paint(self.child,self.cr,(0,0,70,40),[]);self.finish()
  self.assertEqual(self.pixel(7,6),(188,188,188))
 def test_stock_frame_has_no_extra_gap_mask(self):
  appearance.color_state.dynamic=False;self.start();_paint(self.child,self.cr,(0,0,70,40),[]);self.finish();self.assertEqual(self.regions,[])
 def test_python_fallback_keeps_role_and_quantizes_ordinary_twin(self):
  import os
  with patch.dict(os.environ,{'WIN95LX_PALETTE_DISABLE':'1'}):
   self.test_role_survives_and_identical_rgb_ordinary_hole_converts()
 def test_unrelated_dynamic_role_does_not_allocate_for_invariant_window_brush(self):
  appearance.color_state.brushes['Window']=(255,255,255)
  self.start();_paint(self.child,self.cr,(0,0,70,40),[]);self.finish();self.assertEqual(self.regions,[])

class BufferLifetimeTests(unittest.TestCase):
 def test_repeated_binding_is_idempotent_and_destroy_disconnects_buffer(self):
  from gi.repository import Gtk
  from win95lx.apps.gtk_background import bind_text_background
  buffer=Gtk.TextBuffer();buffer.set_text('plain text')
  class View:
   def __init__(self):self.handlers={}
   def get_buffer(self):return buffer
   def connect(self,name,callback):self.handlers[name]=callback
   def connect_after(self,name,callback):self.handlers[name]=callback
  view=View();bind_text_background(view);handlers=dict(view.handlers);bind_text_background(view)
  self.assertEqual(view.handlers,handlers)
  # Holding the buffer after view destruction must not retain its change hook.
  disconnect=[];original=buffer.disconnect
  with patch.object(buffer,'disconnect',lambda ident:(disconnect.append(ident),original(ident))[-1]):
   view.handlers['destroy'](view)
  self.assertEqual(len(disconnect),1);self.assertFalse(buffer.handler_is_connected(disconnect[0]))
 def test_warm_paint_does_not_read_buffer_content(self):
  from gi.repository import Gtk
  from win95lx.apps import gtk_background as bg
  buffer=Gtk.TextBuffer();buffer.set_text('plain text')
  old=appearance.color_state;self.addCleanup(lambda:setattr(appearance,'color_state',old))
  appearance.color_state=SimpleNamespace(dynamic=True,brushes={'Window':(184,184,184)},unqualified=frozenset())
  class View:
   def __init__(self):self.handlers={}
   def get_buffer(self):return buffer
   def get_toplevel(self):return SimpleNamespace(win95_register_qualified_region=lambda _:None)
   def connect(self,name,callback):self.handlers[name]=callback
   def connect_after(self,name,callback):self.handlers[name]=callback
   def get_editable(self):return False
   def get_visible_rect(self):return SimpleNamespace(x=0,y=0,width=100,height=40)
   def get_iter_at_location(self,*_):return True,buffer.get_start_iter()
   def get_iter_location(self,iterator):return SimpleNamespace(x=iterator.get_offset()*5,y=2,width=1,height=12)
   def buffer_to_window_coords(self,kind,x,y):return x,y
   def get_style_context(self):return SimpleNamespace(get_border=lambda _:SimpleNamespace(left=0,top=0,right=0,bottom=0))
   def get_state_flags(self):return 0
   def get_allocated_width(self):return 100
   def get_allocated_height(self):return 40
  view=View();bg.bind_text_background(view)
  try:
   with patch.object(buffer,'get_slice',side_effect=AssertionError('warm content read')),patch.object(bg,'_paint',return_value=False)as paint:
    view.handlers['draw'](view,None);paint.assert_called_once()
  finally:view.handlers['destroy'](view)

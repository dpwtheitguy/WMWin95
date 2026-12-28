import unittest
from win95lx.control_panel.paint_gaps import subtract
class BackgroundOwnershipTests(unittest.TestCase):
 def pixels(self,rects):
  return [(x,y)for l,t,w,h in rects for y in range(t,t+h)for x in range(l,l+w)]
 def test_ordinary_overlay_is_excluded_even_with_identical_rgb(self):
  # Ownership is geometric; both operations may use exactly the same RGB.
  result=self.pixels(subtract((0,0,10,8),[(2,2,4,3)]))
  self.assertEqual(len(result),68);self.assertFalse(set(result)&set(self.pixels([(2,2,4,3)])))
 def test_overlapping_exclusions_do_not_double_paint(self):
  values=self.pixels(subtract((0,0,9,7),[(1,1,5,4),(3,2,5,4)]))
  self.assertEqual(len(values),len(set(values)))
  self.assertEqual(set(values),set(self.pixels([(0,0,9,7)]))-set(self.pixels([(1,1,5,4),(3,2,5,4)])))
 def test_clipped_text_ink_never_creates_outside_regions(self):
  values=self.pixels(subtract((4,2,8,5),[(-10,-20,17,24)]))
  self.assertTrue(all(4<=x<12 and 2<=y<7 for x,y in values))
 def test_full_content_has_no_qualified_background(self):self.assertEqual(subtract((0,0,20,10),[(-2,-2,30,20)]),())
 def test_zero_damage_paints_nothing(self):self.assertEqual(subtract((0,0,0,10),[]),())

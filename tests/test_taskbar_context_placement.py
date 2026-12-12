"""Geometry copied from independently measured original taskbar popup states."""
import unittest
from win95lx.shell.start_context import StartContext,cursor_popup_origin

class TaskbarContextPlacementTests(unittest.TestCase):
    def test_ie4_blank_taskbar_clamps_to_screen_bottom(self):
        # Original OSR2.5 + IE4: point200,587, popup200,465,169,135.
        self.assertEqual(cursor_popup_origin(200,587,169,135,800,600),(200,465))
    def test_ie4_clock_overflow_flips_left_of_pointer(self):
        # Original clock popup ends at mouse X797, not at screen X800.
        self.assertEqual(cursor_popup_origin(797,587,169,152,800,600),(628,448))
    def test_classic_blank_taskbar_preserves_distinct_menu_height(self):
        self.assertEqual(cursor_popup_origin(400,599,149,109,800,600),(400,491))
    def test_short_properties_menu_keeps_native_last_row_position(self):
        menu=StartContext(200,587,[('P&roperties',('taskbar-properties',))],169,800,600,cursor_anchor=True,default_index=None,text_offset=24,mnemonics=True)
        self.assertEqual((menu.x,menu.y,menu.width,menu.height),(200,577,169,23))
        self.assertEqual(next(menu.entries())[0],580)
        self.assertIsNone(menu.default_index)
    def test_wide_screen_and_negative_coordinates(self):
        self.assertEqual(cursor_popup_origin(1275,710,169,135,1280,720),(1106,585))
        self.assertEqual(cursor_popup_origin(-10,-5,169,135,800,600),(0,0))
    def test_other_contexts_retain_existing_default_placement(self):
        menu=StartContext(797,587,[('Open',('open',))],169,800,600)
        self.assertEqual((menu.x,menu.y),(631,577))
        self.assertEqual(menu.default_index,0)

if __name__=='__main__':unittest.main()

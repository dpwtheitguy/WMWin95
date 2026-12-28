import unittest
from copy import deepcopy
from win95lx.control_panel.gtk_theme_css import system_css
from win95lx.control_panel.theme_appearance import DEFAULT_COLORS,DEFAULT_FONTS

class SemanticCssTests(unittest.TestCase):
 def setUp(self):
  self.colors=deepcopy(DEFAULT_COLORS)
  self.colors.update(Window=[17,31,47],ButtonFace=[61,79,97],Hilight=[113,127,149],GrayText=[163,179,193])
 def css(self,variant='console'):
  return system_css(self.colors,DEFAULT_FONTS['message'],variant).decode()
 def test_window_and_face_are_independent(self):
  css=self.css();self.assertIn('background:#111f2f',css);self.assertIn('background:#3d4f61',css)
 def test_selection_uses_highlight(self):self.assertIn('background:#717f95',self.css())
 def test_disabled_uses_graytext(self):self.assertIn('color:#a3b3c1',self.css())
 def test_console_keeps_existing_font_geometry(self):self.assertNotIn('font-size:',self.css())
 def test_standard_inherits_message_font(self):self.assertIn('font-size:11px',self.css('standard'))
 def test_standard_does_not_expand_console_scope(self):self.assertNotIn('.win95-console',self.css('standard'))
 def test_invalid_variant_fails(self):
  with self.assertRaises(ValueError):self.css('unknown')
 def test_input_not_mutated(self):
  before=deepcopy(self.colors);self.css();self.assertEqual(before,self.colors)
 def test_each_console_surface_has_selector(self):
  for name in ('system-bar','system-status','system-head','system-section','system-actions','system-inset','caret-color','treeview:selected:not(:focus)','textview text','notebook stack','combobox arrow','button.text-button:active'):
   with self.subTest(name=name):self.assertIn(name,self.css())
 def test_role_change_rebuilds_css(self):
  before=self.css();self.colors['Window']=[2,3,5];after=self.css();self.assertNotEqual(before,after);self.assertIn('background:#020305',after);self.assertNotIn('#111f2f',after)

from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace
import unittest
from win95lx.shell.file_drag_source import FileDragSource

class FileDragSourceTests(unittest.TestCase):
 def browser(self):return SimpleNamespace(view=object(),directory=Path('Unit/Inner'),selection={'Twin.txt','Extra.txt'})
 def test_capture_freezes_the_exact_sorted_relative_payload(self):
  browser=self.browser();source=FileDragSource.capture(browser)
  self.assertEqual(source.sources,(Path('Unit/Inner/Extra.txt'),Path('Unit/Inner/Twin.txt')));self.assertTrue(source.matches(browser))
 def test_original_mutable_selection_cannot_mutate_captured_payload(self):
  browser=self.browser();source=FileDragSource.capture(browser);browser.selection.add('Unrelated.txt')
  self.assertFalse(source.matches(browser));self.assertEqual(source.selection,frozenset(('Twin.txt','Extra.txt')))
 def test_replacing_browser_is_not_same_source(self):
  browser=self.browser();other=self.browser();other.view=browser.view;source=FileDragSource.capture(browser);self.assertFalse(source.matches(other))
 def test_replacing_view_is_not_same_source(self):
  browser=self.browser();source=FileDragSource.capture(browser);browser.view=object();self.assertFalse(source.matches(browser))
 def test_parent_folder_with_equal_names_does_not_match(self):
  browser=self.browser();source=FileDragSource.capture(browser);browser.directory=Path('Unit');self.assertFalse(source.matches(browser))
 def test_selection_clear_or_addition_invalidates(self):
  for names in (set(),{'Twin.txt'},{'Twin.txt','Extra.txt','Sibling.txt'}):
   browser=self.browser();source=FileDragSource.capture(browser);browser.selection=names;self.assertFalse(source.matches(browser))
 def test_equivalent_selection_iteration_order_is_not_a_change(self):
  browser=self.browser();source=FileDragSource.capture(browser);browser.selection={'Extra.txt','Twin.txt'};self.assertTrue(source.matches(browser))
 def test_payload_is_immutable(self):
  source=FileDragSource.capture(self.browser())
  with self.assertRaises(FrozenInstanceError):source.sources=()

if __name__=='__main__':unittest.main(verbosity=2)

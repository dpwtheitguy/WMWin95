import tempfile,unittest
from pathlib import Path
from win95lx.control_panel.taskbar_preferences import TaskbarPreferences,AutoHide
from win95lx.recent_documents import RecentDocuments
class TaskbarPreferencesTests(unittest.TestCase):
 def test_default_and_persistence(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'taskbar.json';self.assertTrue(TaskbarPreferences.load(p).show_clock)
   value=TaskbarPreferences(show_clock=False,auto_hide=True);value.save(p);self.assertEqual(TaskbarPreferences.load(p),value)
 def test_invalid_values_reset_to_defaults(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'taskbar.json'
   for text in ('{}','{"show_clock":1}','{"unknown":true}','invalid'):
    p.write_text(text);self.assertEqual(TaskbarPreferences.load(p),TaskbarPreferences())
 def test_delayed_hide_and_edge_reveal(self):
  state=AutoHide();self.assertFalse(state.update(True,False,False,False,0));self.assertTrue(state.visible)
  self.assertTrue(state.update(True,False,False,False,.6));self.assertFalse(state.visible)
  self.assertTrue(state.update(True,True,True,False,.7));self.assertTrue(state.visible)
 def test_menus_and_disabled_option_keep_taskbar_visible(self):
  state=AutoHide(False);state.update(True,False,False,True,1);self.assertTrue(state.visible)
  state.visible=False;state.update(False,False,False,False,2);self.assertTrue(state.visible)
 def test_clear_history_preserves_actual_files(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);file=root/'note.txt';file.write_text('keep me');history=RecentDocuments(root/'recent.json');history.add(file);history.clear()
   self.assertEqual(history.entries(),[]);self.assertEqual(file.read_text(),'keep me')
 def test_gdk_child_window_tuple_does_not_treat_y_as_modifiers(self):
  from win95lx.control_panel.taskbar_preferences import pointer_button_held
  self.assertFalse(pointer_button_held((None,700,300,0)))
  self.assertTrue(pointer_button_held((None,700,300,256)))
  self.assertFalse(pointer_button_held((700,300,0)))
 def test_settings_entry_is_in_native_order(self):
  from win95lx.shell.start_menu import SUBMENUS
  self.assertEqual([a[2]for a in SUBMENUS[3]],[('open','control'),('open','printers'),('taskbar-properties',)])

import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.catalog import entries,targets,implemented
from win95lx.shell.run_dialog import resolve_command
class RegistrationTests(unittest.TestCase):
 def test_control_panel_exposes_one_original_named_entry(self):
  self.assertEqual(sum(p.key=='addremove'for p in implemented()),1)
  self.assertIn(('cpl-addremove','Add/Remove Programs','addremove'),entries())
  self.assertEqual(targets()['Add/Remove Programs'],'addremove')
 def test_native_run_command_resolves_to_same_applet(self):
  target=resolve_command('control appwiz.cpl')
  self.assertIsNotNone(target)
  self.assertEqual(target,('open','addremove'))
if __name__=='__main__':unittest.main()

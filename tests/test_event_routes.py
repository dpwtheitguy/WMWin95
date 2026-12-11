import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.run_dialog import resolve_command
class RouteTests(unittest.TestCase):
 def test_original_executable_aliases(self):
  for name in ('eventvwr','eventvwr.exe','EVENTVWR.EXE'):self.assertEqual(resolve_command(name),('accessory','eventvwr'))
 def test_alias_is_not_a_command_execution_escape(self):
  for name in ('eventvwr.exe; x','eventvwr --run x','/tmp/eventvwr.exe'):self.assertIsNone(resolve_command(name))

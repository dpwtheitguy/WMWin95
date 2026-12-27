import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.shell.installed_applications import DesktopApplications
class App:
 def __init__(self,ident='sample.desktop',name='Sample',categories='Utility;',show=True):self.ident,self.name,self.categories,self.show=ident,name,categories,show;self.launched=[]
 def get_id(self):return self.ident
 def get_display_name(self):return self.name
 def get_categories(self):return self.categories
 def should_show(self):return self.show
 def get_icon(self):return 'icon'
 def launch(self,files,context):self.launched.append((files,context));return True
class InstalledApplicationsTests(unittest.TestCase):
 def test_standard_categories_and_no_calculator_in_games(self):
  c=DesktopApplications();c.refresh([App(),App('game.desktop','Game','Game;'),App('office.desktop','Office','Office;')]);self.assertEqual([r[0]for r in c.entries('accessories')],['Sample']);self.assertEqual([r[0]for r in c.entries('games')],['Game']);self.assertEqual([r[0]for r in c.entries(0)],['Office'])
 def test_hidden_and_native_package_providers_are_not_duplicated(self):
  c=DesktopApplications();c.refresh([App(show=False),App('retro-explorer-Development.desktop'),App('win95lx-calculator.desktop')]);self.assertFalse(c.applications)
 def test_upgrade_replaces_identity_and_remove_removes_it(self):
  c=DesktopApplications();c.refresh([App(name='Old')]);c.refresh([App(name='New')]);self.assertEqual(c.entries('accessories')[0][0],'New');c.refresh([]);self.assertFalse(c.entries('accessories'))
 def test_launch_uses_desktop_api_not_shell_parsing(self):
  app=App(name='Name; no shell');c=DesktopApplications();c.refresh([app]);self.assertTrue(c.launch(app.ident,'context'));self.assertEqual(app.launched,[([], 'context')])
 def test_removed_launcher_fails_without_execution(self):
  c=DesktopApplications()
  with self.assertRaises(FileNotFoundError):c.launch('missing.desktop')
 def test_cached_entries_do_not_rescan_launchers(self):
  app=App();c=DesktopApplications();c.refresh([app]);app.get_id=lambda:(_ for _ in()).throw(AssertionError('read during menu painting'))
  for i in range(50):self.assertEqual(c.entries('accessories')[0][0],'Sample')

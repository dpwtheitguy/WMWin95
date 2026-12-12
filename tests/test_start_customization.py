import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from win95lx.shell.start_customization import StartMenuEntries,command_arguments,builtin_document_command,validate_command_target,ShortcutTargetError

class StartCustomizationTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.path=Path(self.temp.name)/'placement.json';self.menu=StartMenuEntries(self.path)
 def test_default_calculator_accessories(self):self.assertIn('Calculator',[r[0]for r in self.menu.entries('accessories')])
 def test_quoted_command_arguments(self):self.assertEqual(command_arguments('"/a b/editor" "a b.txt"'),('/a b/editor','a b.txt'))
 def test_shell_operators_are_data(self):self.assertEqual(command_arguments('echo hi ; rm file'),('echo','hi',';','rm','file'))
 def test_invalid_command(self):
  for command in ('','   ','"unterminated','a\nb','a\0b'):
   with self.subTest(command=command),self.assertRaises(ValueError):command_arguments(command)
 def test_add_and_reopen(self):
  ident=self.menu.add('notepad','Note');self.assertIn(ident,StartMenuEntries(self.path).document['shortcuts']);self.assertEqual(self.menu.entries(0)[-1][2],('start-command','notepad'))
 def test_add_nested_folders(self):
  parent=self.menu.add_folder('Tools');child=self.menu.add_folder('Editors',parent);self.menu.add('notepad','Notes',child);self.assertEqual(self.menu.folders()[-1][2],2)
 def test_duplicate_case_insensitive(self):
  self.menu.add('notepad','Note')
  with self.assertRaises(FileExistsError):self.menu.add('calc','NOTE')
 def test_builtin_duplicate(self):
  with self.assertRaises(FileExistsError):self.menu.add('calc','Calculator','accessories')
 def test_same_name_different_folders(self):self.menu.add('calc','Example',0);self.menu.add('calc','Example','games')
 def test_invalid_name_and_folder(self):
  for name in ('','..','bad/name','bad\\name','bad\nname'):
   with self.subTest(name=name),self.assertRaises(ValueError):self.menu.add('calc',name)
  with self.assertRaises(ValueError):self.menu.add('calc','Calc','unknown')
 def test_remove_custom_preserves_program(self):
  target=Path(self.temp.name)/'program';target.write_text('program');ident=self.menu.add(str(target),'Program');self.menu.remove(ident);self.assertTrue(target.exists());self.assertFalse(self.menu.document['shortcuts'])
 def test_remove_builtin_hides_not_uninstalls(self):
  self.menu.remove('builtin:calc');self.assertNotIn('Calculator',[r[0]for r in self.menu.entries('accessories')]);self.assertNotIn('Calculator',[r[0]for r in StartMenuEntries(self.path).entries('accessories')])
 def test_remove_folder_recursive(self):
  parent=self.menu.add_folder('Tools');child=self.menu.add_folder('Editors',parent);self.menu.add('calc','Calc',child);self.menu.remove(parent);self.assertFalse(self.menu.document['folders']);self.assertFalse(self.menu.document['shortcuts'])
 def test_move_builtin_to_custom_folder_and_reopen(self):
  folder=self.menu.add_folder('Tools');self.assertTrue(self.menu.move('calc',folder));self.assertIn('Calculator',[r[0]for r in StartMenuEntries(self.path).entries(folder)])
 def test_write_failure_preserves_applied_document(self):
  before=self.menu._copy()
  with patch('win95lx.shell.start_customization.write_positions',side_effect=OSError('disk full')),self.assertRaises(OSError):self.menu.add('calc','Calc')
  self.assertEqual(self.menu.document,before)
 def test_cancel_can_leave_document_untouched(self):
  command_arguments('calc');self.assertFalse(self.menu.custom_path.exists())
 def test_missing_remove_reports_error(self):
  with self.assertRaises(ValueError):self.menu.remove('missing')
 def test_corrupt_document_explicit_failure(self):
  self.menu.custom_path.write_text('bad')
  self.assertIsNotNone(StartMenuEntries(self.path).read_error)
 def test_cycle_rejected(self):
  data=self.menu._copy();data['folders']={'custom-folder:a':{'name':'A','parent':'custom-folder:a'}}
  self.menu.custom_path.write_text(json.dumps(data))
  self.assertIsNotNone(StartMenuEntries(self.path).read_error)

 def test_malformed_rows_report_value_error(self):
  for bad in ({'version':1,'folders':{'custom-folder:a':{'name':'A','parent':[]}},'shortcuts':{},'hidden':[]},{'version':1,'folders':{},'shortcuts':{'custom-shortcut:a':{}},'hidden':[]},{'version':1,'folders':{},'shortcuts':{},'hidden':[[]]}):
   with self.subTest(bad=bad):
    self.menu.custom_path.write_text(json.dumps(bad))
    self.assertIsNotNone(StartMenuEntries(self.path).read_error)
 def test_command_inherits_builtin_icon(self):
  ident=self.menu.add('notepad.exe','Note');self.assertEqual(self.menu.document['shortcuts'][ident]['icon'],'notepad')
 def test_remove_custom_folder_hides_relocated_builtin(self):
  folder=self.menu.add_folder('Tools');self.menu.move('calc',folder);self.menu.remove(folder)
  self.assertIn('calc',self.menu.document['hidden'])

 def test_corrupt_document_readonly_retains_bytes(self):
  self.menu.custom_path.write_text('broken bytes');menu=StartMenuEntries(self.path)
  self.assertIsNotNone(menu.read_error);self.assertIn('Calculator',[row[0]for row in menu.entries('accessories')])
  with self.assertRaises(ValueError):menu.add('calc','Calc')
  self.assertEqual(self.menu.custom_path.read_text(),'broken bytes')
  self.menu.custom_path.unlink();menu=StartMenuEntries(self.path);self.assertIsNone(menu.read_error);menu.add('calc','Calc')

 def test_folder_parent(self):
  folder=self.menu.add_folder('Tools');child=self.menu.add_folder('Editors',folder)
  self.assertEqual(self.menu.folder_parent(child),folder);self.assertEqual(self.menu.folder_parent(folder),0)
  self.assertIsNone(self.menu.folder_parent(0));self.assertEqual(self.menu.folder_title(None),'Start Menu')
 def test_remove_builtin_folder(self):
  self.menu.remove('builtin-folder:accessories');self.assertNotIn('Accessories',[row[0]for row in self.menu.entries(0)])
  self.assertNotIn('Calculator',[row[0]for row in self.menu.entries('accessories')])

 def test_editor_arguments(self):
  self.assertEqual(builtin_document_command('notepad.exe "a b.txt"'),('notepad','a b.txt'))
  self.assertEqual(builtin_document_command('write "a b.rtf"'),('wordpad','a b.rtf'))
  self.assertIsNone(builtin_document_command('/usr/bin/printf "%s" hello'))
  with self.assertRaises(ValueError):builtin_document_command('calc.exe /unsupported')
 def test_new_folder_names_and_rename(self):
  first=self.menu.new_folder();second=self.menu.new_folder();self.assertEqual(self.menu.folder_title(first),'Program Group (1)');self.assertEqual(self.menu.folder_title(second),'Program Group (2)')
  self.menu.rename_folder(first,'Tools');self.assertEqual(StartMenuEntries(self.path).folder_title(first),'Tools')
  with self.assertRaises(FileExistsError):self.menu.rename_folder(second,'Tools')

 def test_validate_registered_routes(self):
  routes={'notepad.exe','control mouse','control.exe mouse','desk.cpl'}
  resolver=lambda command:('registered',)if command in routes else None
  for route in routes:self.assertEqual(validate_command_target(route,resolver),command_arguments(route))
  self.assertEqual(validate_command_target('notepad.exe "a b.txt"',resolver),('notepad.exe','a b.txt'))
 def test_validate_path_and_path_lookup_without_spawn(self):
  target=Path(self.temp.name)/'a program';target.write_text('test');target.chmod(0o700)
  self.assertEqual(validate_command_target('"'+str(target)+'" --flag',lambda _:None),(str(target),'--flag'))
  with patch('win95lx.shell.start_customization.shutil.which',return_value='/fixture/program')as lookup:
   self.assertEqual(validate_command_target('fixture-program --flag',lambda _:None),('fixture-program','--flag'));lookup.assert_called_once_with('fixture-program')
 def test_validate_missing_target(self):
  with patch('win95lx.shell.start_customization.shutil.which',return_value=None),self.assertRaisesRegex(ShortcutTargetError,'cannot be found'):
   validate_command_target('win95lx-not-installed.exe',lambda _:None)
 def test_validate_nonexecutable_document(self):
  target=Path(self.temp.name)/'document.txt';target.write_text('document')
  with self.assertRaisesRegex(ShortcutTargetError,'document shortcuts are not supported'):
   validate_command_target(str(target),lambda _:None)
 def test_validate_deleted_target_retry(self):
  target=Path(self.temp.name)/'program';target.write_text('test');target.chmod(0o700);validate_command_target(str(target),lambda _:None);target.unlink()
  with self.assertRaises(ShortcutTargetError):validate_command_target(str(target),lambda _:None)
  target.write_text('restored');target.chmod(0o700);self.assertEqual(validate_command_target(str(target),lambda _:None),(str(target),))

if __name__=='__main__':unittest.main()

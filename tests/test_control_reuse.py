import unittest
from check_control_reuse import check_change
INV={'shared_implementations':['shared.py'],'controls':[{'gtk':['Gtk.Button','Gtk.Entry'],'win95lx':['shared'],'kind':'control','system_dialog_adapter':True,'status':'partial'},{'gtk':['Gtk.Dialog'],'win95lx':['SystemDialog'],'kind':'control','system_dialog_adapter':False,'status':'partial'}]}
class ReuseTests(unittest.TestCase):
 def test_new_raw_button_fails(self):self.assertTrue(check_change('app.py','','from gi.repository import Gtk\nb=Gtk.Button()',INV))
 def test_aliased_factory_fails(self):self.assertTrue(check_change('app.py','','from gi.repository import Gtk as G\nb=G.Button.new_with_label("OK")',INV))
 def test_existing_unchanged_call_not_reclassified_as_accepted(self):
  s='from gi.repository import Gtk\nb=Gtk.Button()';self.assertEqual(check_change('app.py',s,s,INV),[])
 def test_shared_root_adapter_allows_entry(self):
  s='from gi.repository import Gtk\nfrom win95lx.apps.gtk_controls import SystemDialog\nclass App(SystemDialog):\n def make(self): return Gtk.Entry()'
  self.assertEqual(check_change('app.py','',s,INV),[])
 def test_raw_dialog_inside_shared_root_still_fails(self):
  s='from gi.repository import Gtk\nfrom win95lx.apps.gtk_controls import SystemDialog\nclass App(SystemDialog):\n def make(self): return Gtk.Dialog()'
  self.assertTrue(check_change('app.py','',s,INV))
 def test_local_name_does_not_impersonate_shared_adapter(self):
  self.assertTrue(check_change('app.py','','class App(SystemDialog):\n def make(self): return Gtk.Entry()',INV))
 def test_shared_implementation_can_build_primitive(self):self.assertEqual(check_change('shared.py','','class C(Gtk.Dialog): pass',INV),[])
 def test_unknown_control_is_explicit_gap(self):self.assertEqual(check_change('app.py','','x=Gtk.FutureControl()',INV)[0]['map_status'],'unmapped')

 def test_scoped_explained_exception_can_pass_reuse_gate(self):
  s='# win95lx-theme-allow[gtk]: because this test-owned root hosts a measured canvas and its pixels are painted by the shared role renderer.\nx=Gtk.Dialog()'
  self.assertEqual(check_change('app.py','',s,INV),[])
 def test_placeholder_exception_cannot_pass_reuse_gate(self):
  s='# win95lx-theme-allow[gtk]: because TODO use a shared wrapper when time permits later.\nx=Gtk.Dialog()'
  self.assertTrue(check_change('app.py','',s,INV))

class StagedIndexTests(unittest.TestCase):
 def test_unstaged_repair_cannot_mask_staged_raw_control(self):
  import tempfile,subprocess,json,io
  from pathlib import Path
  from unittest.mock import patch
  from contextlib import redirect_stdout
  import check_control_reuse as checker
  with tempfile.TemporaryDirectory()as tmp:
   root=Path(tmp);(root/'src').mkdir();(root/'config').mkdir();(root/'config/control-map.json').write_text(json.dumps(INV))
   def git(*args):subprocess.run(['git',*args],cwd=root,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   git('init');(root/'src/app.py').write_text('pass\n');git('add','.');git('-c','user.name=QA','-c','user.email=qa@example.invalid','commit','-m','baseline')
   p=root/'src/app.py';p.write_text('from gi.repository import Gtk\nx=Gtk.Entry()\n');git('add','src/app.py');p.write_text('pass\n')
   with patch.object(checker,'ROOT',root),patch('sys.argv',['check','--staged']),redirect_stdout(io.StringIO()):self.assertEqual(checker.main(),1)

class SystemWindowReuseTests(unittest.TestCase):
 def test_imported_shared_window_allows_mapped_children(self):
  s='from gi.repository import Gtk\nfrom win95lx.apps.gtk_controls import SystemWindow\nclass App(SystemWindow):\n def make(self): return Gtk.Entry()'
  self.assertEqual(check_change('app.py','',s,INV),[])
 def test_local_lookalike_window_is_not_an_adapter(self):
  s='from gi.repository import Gtk\nclass App(SystemWindow):\n def make(self): return Gtk.Entry()'
  self.assertTrue(check_change('app.py','',s,INV))
 def test_shared_window_does_not_allow_unbound_child_dialog(self):
  s='from gi.repository import Gtk\nfrom win95lx.apps.gtk_controls import SystemWindow\nclass App(SystemWindow):\n def make(self): return Gtk.Dialog()'
  self.assertTrue(check_change('app.py','',s,INV))

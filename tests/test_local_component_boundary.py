"""No resolver or APT command is executed; reuse staged local installer fixtures."""
from dataclasses import replace
from unittest.mock import Mock
import unittest
import test_local_installer as baseline
from win95lx.control_panel.deb_resolver import LocalDebPlan,PackageChange
from win95lx.control_panel.addremove_preferences import SetupError

class LocalComponentBoundaryTests(unittest.TestCase):
 setUp=baseline.LocalInstallerTests.setUp
 def reserved(self,name='win95lx-event-viewer'):
  self.staged=replace(self.staged,info=replace(self.staged.info,package=name));self.local.staging.stage.return_value=self.staged
 def test_component_install_and_reinstall_are_rejected_before_resolution(self):
  for name in ('win95lx-event-viewer','win95lx-event-viewer:amd64'):
   for reinstall in (False,True):
    self.file.write_bytes(b'package');self.reserved(name)
    with self.assertRaisesRegex(SetupError,'Use Windows Setup'):self.local.plan('/home/user/package.deb',reinstall)
    self.assertFalse(self.local.plans);self.assertFalse(self.file.exists())
  self.resolve.assert_not_called();self.engine.run.assert_not_called()
 def test_component_dependency_changes_are_rejected(self):
  for operation in ('install','remove','update'):
   self.file.write_bytes(b'package');self.resolve.return_value=LocalDebPlan('hello','1','sha',(PackageChange(operation,'win95lx-event-viewer:amd64','','1'),),False)
   with self.assertRaisesRegex(SetupError,'Use Windows Setup'):self.local.plan('/home/user/package.deb')
   self.assertFalse(self.local.plans);self.assertFalse(self.file.exists())
 def test_component_remove_cannot_register_or_mutate_catalogue(self):
  before=self.engine.catalogue;self.local.register=Mock()
  for name in ('win95lx-event-viewer','win95lx-event-viewer:i386'):
   self.file.write_bytes(b'package');self.reserved(name)
   with self.assertRaisesRegex(SetupError,'Use Windows Setup'):self.local.remove_plan('/home/user/package.deb')
   self.assertFalse(self.file.exists());self.assertEqual(self.engine.catalogue,before);self.assertFalse(self.engine.plans)
  self.local.register.assert_not_called();self.engine.run.assert_not_called()
 def test_direct_registration_cannot_claim_component(self):
  self.reserved();before=self.engine.catalogue
  with self.assertRaisesRegex(SetupError,'Use Windows Setup'):self.local.register(self.staged)
  self.assertEqual(self.engine.catalogue,before)
 def test_old_local_registry_component_is_skipped_only_with_canonical_policy(self):
  from win95lx.control_panel.addremove_preferences import Catalogue,Programme
  from win95lx.control_panel.local_installer import LocalInstaller
  from unittest.mock import patch
  self.engine.journal=self.root/'transactions.jsonl';registry=self.root/'local-programmes.json';registry.write_text('preserved bytes')
  entry={'id':'local.old','label':'Old registration','packages':['win95lx-event-viewer'],'builtin':False,'removable':True}
  # Match actual Programme fields rather than depend on unrelated schema defaults.
  from dataclasses import asdict
  entry=asdict(Programme('local.old','Old registration',('win95lx-event-viewer',)))
  with patch('win95lx.control_panel.package_service.protected_json',return_value={'programmes':[entry]}):
   with self.assertRaisesRegex(SetupError,'policy needs repair'):LocalInstaller(self.engine,self.root,1001,'amd64')
   self.engine.catalogue=Catalogue((),self.engine.catalogue.programmes+(Programme('diagnostics-event-viewer','Event Viewer',('win95lx-event-viewer',)),))
   LocalInstaller(self.engine,self.root,1001,'amd64')
  self.assertNotIn('local.old',{p.id for p in self.engine.catalogue.programmes});self.assertTrue(self.engine.registry_migration_notices);self.assertEqual(registry.read_text(),'preserved bytes')
 def test_local_terminal_record_holds_admission_and_masks_public_status(self):
  import threading
  entered=threading.Event();release=threading.Event();job={'state':'queued','message':'Preparing','cancel':False,'changed':False};ident='c'*48;self.engine.jobs[ident]=job
  self.plan=LocalDebPlan('hello','1','sha',(),False);self.resolve.return_value=self.plan
  original=self.engine.record
  def record(plan,value):
   if value['state']=='done':entered.set();self.assertTrue(release.wait(3))
   return original(plan,value)
  self.engine.record=record
  import time
  thread=threading.Thread(target=self.local.execute,args=('d'*48,(self.staged,self.plan,'inventory',time.monotonic()+300),job));thread.start()
  try:
   self.assertTrue(entered.wait(3));before=self.local.staging.stage.call_count;resolves=self.resolve.call_count
   self.assertEqual(self.engine.operation({'op':'poll','job':ident})['state'],'installing')
   self.assertEqual(self.engine.operation({'op':'status'})['active'][0]['state'],'installing')
   with self.assertRaisesRegex(SetupError,'in progress'):self.local.plan('/home/user/next.deb')
   self.assertEqual(self.local.staging.stage.call_count,before);self.assertEqual(self.resolve.call_count,resolves)
  finally:release.set();thread.join(3)
  self.assertFalse(thread.is_alive());self.assertEqual(self.engine.operation({'op':'poll','job':ident})['state'],'done');self.assertFalse(self.file.exists())
  self.file.write_bytes(b'package');self.assertTrue(self.local.plan('/home/user/next.deb')['token'])
 def test_local_final_record_failure_marks_recovery_before_readmission(self):
  self.plan=LocalDebPlan('hello','1','sha',(),False);self.resolve.return_value=self.plan
  def record(plan,value):
   if value['state']=='done':raise OSError('Controlled terminal record failure')
  self.engine.record=record;job={'state':'queued','message':'Preparing','cancel':False,'changed':False}
  import time
  self.local.execute('d'*48,(self.staged,self.plan,'inventory',time.monotonic()+300),job)
  self.assertTrue(self.engine.recovery);self.assertEqual(job['state'],'failed');self.assertFalse(self.file.exists());before=self.local.staging.stage.call_count
  with self.assertRaisesRegex(SetupError,'repair'):self.local.plan('/home/user/next.deb')
  self.assertEqual(self.local.staging.stage.call_count,before)

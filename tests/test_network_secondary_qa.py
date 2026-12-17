"""Mock-only cleanup contracts; never invokes networking, service manager or guest."""
import importlib.util,json,tempfile,unittest,hashlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('secondary',ROOT/'dev/guest_network_secondary_qa.py');qa=importlib.util.module_from_spec(spec);spec.loader.exec_module(qa)
class DryCleanup(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.calls=[];self.exists_profile=True
  self.state={'uuid':'11111111-2222-4333-8444-555555555555','device':'w95uat1216','created_profile':False,'unit_sha256':hashlib.sha256(b'ownedunit').hexdigest(),'policy_sha256':hashlib.sha256(b'ownedpolicy').hexdigest()}
  self.patches=[patch.object(qa,k,self.root/k)for k in('UNIT','POLICY','SOCKET','JOURNAL')]+[patch.object(qa,'primary',return_value={'stable':'yes'}),patch.object(qa,'run',side_effect=self.fake_run),patch.object(qa,'nm',side_effect=self.nm)]
  for p in self.patches:p.start()
 def tearDown(self):
  for p in reversed(self.patches):p.stop()
  self.temp.cleanup()
 def fake_run(self,*args,**kw):
  self.calls.append(args)
  return SimpleNamespace(returncode=1 if args[:3]==('ip','link','show')else 0,stdout='')
 def nm(self,*args,**kw):
  self.calls.append(args)
  if args[:2]==('-g','connection.type,connection.interface-name'):return SimpleNamespace(returncode=0 if self.exists_profile else 10,stdout='dummy\nw95uat1216\n')
  if args[:2]==('connection','delete'):self.exists_profile=False
  return SimpleNamespace(returncode=0,stdout='')
 def cleanup(self):return qa.cleanup(self.state,self.root,{'stable':'yes'})
 def test_partial_installer_owned_unit_and_policy_recovered(self):
  qa.UNIT.write_bytes(b'ownedunit');qa.POLICY.write_bytes(b'ownedpolicy');result=self.cleanup();self.assertTrue(result['primary_unchanged']);self.assertFalse(qa.UNIT.exists());self.assertIn(('systemctl','disable','--now','win95lx-network.service'),self.calls)
 def test_timeout_after_profile_creation_before_receipt_still_removes_owned_uuid(self):
  self.assertFalse(self.state['created_profile']);self.cleanup();self.assertIn(('connection','delete','uuid',self.state['uuid']),self.calls)
 def test_foreign_unit_refused_before_commands(self):
  qa.UNIT.write_text('foreign')
  with self.assertRaisesRegex(RuntimeError,'Service changed'):self.cleanup()
  self.assertEqual(self.calls,[])
 def test_foreign_policy_refused_before_commands(self):
  qa.POLICY.write_text('foreign')
  with self.assertRaisesRegex(RuntimeError,'Policy changed'):self.cleanup()
  self.assertEqual(self.calls,[])
 def test_recovery_journal_preserved(self):
  qa.JOURNAL.write_text('owned rollback state')
  with self.assertRaisesRegex(RuntimeError,'Recovery journal'):self.cleanup()
  self.assertTrue(qa.JOURNAL.exists());self.assertEqual(self.calls,[])
 def test_policy_symlink_refused(self):
  foreign=self.root/'foreign';foreign.write_text('preserve');qa.POLICY.symlink_to(foreign)
  with self.assertRaisesRegex(RuntimeError,'symlink'):self.cleanup()
  self.assertEqual(foreign.read_text(),'preserve')
 def test_cleanup_idempotent_no_primary_commands(self):
  self.exists_profile=False;self.cleanup();self.cleanup();self.assertTrue(all('ens2'not in row for row in self.calls))
 def test_wrong_profile_kind_refused(self):
  with patch.object(qa,'nm',return_value=SimpleNamespace(returncode=0,stdout='802-3-ethernet\nens2\n')):
   with self.assertRaisesRegex(RuntimeError,'identity changed'):self.cleanup()
 def test_expected_unit_matches_reviewed_installer(self):
  raw=qa.expected_unit(ROOT/'dev/guest_install_network_service.sh');self.assertIn(b'ExecStart=/usr/bin/python3 -m win95lx.control_panel.network_service',raw);self.assertTrue(raw.endswith(b'\n'))
 def test_unknown_installer_rejected(self):
  p=self.root/'installer';p.write_text('exit0')
  with self.assertRaisesRegex(RuntimeError,'not recognized'):qa.expected_unit(p)
if __name__=='__main__':unittest.main()

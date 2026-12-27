import sys,unittest,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'dev'))
from guest_repair_local_apt import verify,ERROR
class RepairTests(unittest.TestCase):
 def setUp(self):self.inventory='same';self.j=dict(state='failed',recovery_required=True,plan=dict(inventory=hashlib.sha256(b'same').hexdigest()));self.op=dict(phase='local-install',returncode=100,stderr=ERROR,stdout='Reading package lists...')
 def test_known_unchanged_pre_dpkg_failure_can_be_reviewed(self):self.assertTrue(verify(self.j,self.op,'same','',0)['dpkg_audit_empty'])
 def test_other_failures_are_not_force_cleared(self):
  with self.assertRaises(ValueError):verify(self.j,dict(self.op,stderr='unrelated failure'),'same','',0)
 def test_mutation_output_blocks_auto_review(self):
  with self.assertRaises(ValueError):verify(self.j,dict(self.op,stdout='Unpacking package'),'same','',0)
 def test_changed_inventory_blocks_auto_review(self):
  with self.assertRaises(ValueError):verify(self.j,self.op,'changed','',0)
 def test_audit_or_dependencies_block_review(self):
  for audit,code in [('needs configuration',0),('',100)]:
   with self.assertRaises(ValueError):verify(self.j,self.op,'same',audit,code)

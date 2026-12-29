import unittest
from dev.guest_bootstrap_qa_identity import validate_target
UUID='974a247f-60c2-49d7-bd1f-e7b76df9cdc9'
class IdentityFenceTests(unittest.TestCase):
 def values(self):return dict(uid=0,vendor='QEMU',virtualization='kvm',actual_uuid=UUID,hostname='win95lx-clockqa',machine_id='a'*32)
 def test_exact_target_accepts_marker_content_only(self):self.assertEqual(validate_target(UUID,'win95lx-clockqa',**self.values()),'a'*32+'\n')
 def test_wrong_environment_refused(self):
  for field,value in (('uid',1001),('vendor','LENOVO'),('virtualization','none'),('actual_uuid','11111111-1111-1111-1111-111111111111'),('hostname','win95lx-dev'),('machine_id','bad')):
   with self.subTest(field=field),self.assertRaises(ValueError):validate_target(UUID,'win95lx-clockqa',**{**self.values(),field:value})
 def test_uuid_must_be_canonical(self):
  with self.assertRaises(ValueError):validate_target('bad','win95lx-clockqa',**self.values())
 def test_foreign_hostname_not_accepted_even_when_matching(self):
  with self.assertRaises(ValueError):validate_target(UUID,'other',**{**self.values(),'hostname':'other'})

import unittest
from dataclasses import replace
from win95lx.control_panel.network_policy import prepare_policy
from win95lx.control_panel.network_preferences import Connection,IPv4Config,NetworkState
from win95lx.control_panel.network_service import validate_policy
UUID='15f427dd-57f1-4a02-9c2f-3764d6230565';OTHER='25f427dd-57f1-4a02-9c2f-3764d6230565'
HARDWARE={'device_path':'/sys/devices/pci0000:00/0000:00:03.0','mac':'52:54:00:95:20:97'}
class PolicyPreparationTests(unittest.TestCase):
 def setUp(self):self.c=Connection(UUID,'Ethernet Adapter','ens9','802-3-ethernet',IPv4Config(),True,True);self.state=NetworkState('test',(self.c,))
 def prepare(self,identifiers=(UUID,),uid=1001,state=None):return prepare_policy(state or self.state,identifiers,uid,lambda device:dict(HARDWARE))
 def test_explicit_existing_profile_becomes_hardware_bound(self):
  p=self.prepare();uid,rows=validate_policy(p);self.assertEqual(uid,1001);self.assertEqual(rows[UUID]['hardware'],HARDWARE);self.assertFalse(rows[UUID]['qa_only'])
 def test_unselected_profiles_are_not_granted(self):
  state=replace(self.state,connections=(self.c,replace(self.c,uuid=OTHER,device='ens10')));self.assertEqual([r['uuid']for r in self.prepare(state=state)['profiles']],[UUID])
 def test_no_mutation_of_input(self):self.prepare();self.assertEqual(self.state.connections[0],self.c)
 def test_unknown_profile_refused(self):
  with self.assertRaises(ValueError):self.prepare((OTHER,))
 def test_empty_or_duplicate_selection_refused(self):
  for values in ((),(UUID,UUID)):
   with self.assertRaises(ValueError):self.prepare(values)
 def test_root_or_malformed_peer_refused(self):
  for uid in (0,-1,True,'1001'):
   with self.subTest(uid=uid),self.assertRaises(ValueError):self.prepare(uid=uid)
 def test_dummy_adapter_cannot_be_provisioned_as_hardware(self):
  with self.assertRaises(ValueError):self.prepare(state=replace(self.state,connections=(replace(self.c,kind='dummy'),)))
 def test_missing_bound_device_refused(self):
  with self.assertRaises(ValueError):self.prepare(state=replace(self.state,connections=(replace(self.c,device=''),)))
 def test_unavailable_hardware_fails_closed(self):
  with self.assertRaises(ValueError):prepare_policy(self.state,(UUID,),1001,lambda device:(_ for _ in()).throw(ValueError('No hardware')))
 def test_wireless_uses_same_explicit_binding(self):
  p=self.prepare(state=replace(self.state,connections=(replace(self.c,kind='802-11-wireless'),)));self.assertEqual(p['profiles'][0]['kind'],'802-11-wireless')

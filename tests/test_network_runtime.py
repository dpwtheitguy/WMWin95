"""Actual-device verification is independent of saved-profile persistence."""
import unittest
from dataclasses import replace
from unittest.mock import patch
from types import SimpleNamespace
from win95lx.control_panel.network_runtime import IPv4Runtime,RuntimeMismatch,parse_runtime,read_runtime,verify_runtime
from win95lx.control_panel.network_preferences import NetworkError,Connection,IPv4Config,NetworkController,NetworkState
from win95lx.control_panel.network_service import GuestNetworkManager
UUID='15f427dd-57f1-4a02-9c2f-3764d6230565'
OTHER='25f427dd-57f1-4a02-9c2f-3764d6230565'
RAW=f'''GENERAL.DEVICE:ens9
GENERAL.TYPE:ethernet
GENERAL.STATE:100 (connected)
GENERAL.CON-UUID:{UUID}
WIRED-PROPERTIES.CARRIER:on
IP4.ADDRESS[1]:192.0.2.10/24
IP4.GATEWAY:192.0.2.1
IP4.DNS[1]:192.0.2.53
IP4.DOMAIN[1]:example.invalid
'''
def profile(**changes):
 c=Connection(UUID,'Test','ens9','802-3-ethernet',IPv4Config(method='manual',address='192.0.2.10',netmask='255.255.255.0',gateway='192.0.2.1',dns=('192.0.2.53',),manual_dns=True,search=('example.invalid',)),True,True)
 return replace(c,**changes)
class RuntimeTests(unittest.TestCase):
 def setUp(self):self.status=parse_runtime(RAW,'ens9');self.c=profile()
 def test_realistic_snapshot(self):self.assertEqual(self.status.addresses,('192.0.2.10/24',));verify_runtime(self.c,self.status)
 def test_dhcp_empty_stored_address_can_have_real_address(self):verify_runtime(profile(ipv4=IPv4Config()),self.status)
 def test_disconnected_snapshot_can_be_read(self):
  s=parse_runtime(RAW.split('WIRED-')[0].replace('100 (connected)','30 (disconnected)').replace(UUID,'--'),'ens9');self.assertEqual(s.addresses,());self.assertEqual(s.profile_uuid,'')
 def test_missing_identity_rejected(self):
  with self.assertRaises(ValueError):parse_runtime('GENERAL.DEVICE:ens9','ens9')
 def test_wrong_adapter_rejected(self):
  with self.assertRaises(ValueError):parse_runtime(RAW,'ens2')
 def test_duplicate_fields_rejected(self):
  for field in ('GENERAL.STATE:100 (connected)','IP4.DNS[1]:192.0.2.54'):
   with self.subTest(field=field),self.assertRaises(ValueError):parse_runtime(RAW+field,'ens9')
 def test_malformed_typed_values_rejected(self):
  for before,after in ((UUID,'bad'),('100 (connected)','bad'),('192.0.2.10/24','bad'),('192.0.2.53','bad'),('CARRIER:on','CARRIER:maybe')):
   with self.subTest(after=after),self.assertRaises(ValueError):parse_runtime(RAW.replace(before,after),'ens9')
 def test_escaped_device_name(self):self.assertEqual(parse_runtime(RAW.replace('DEVICE:ens9',r'DEVICE:eth\:test'),'eth:test').device,'eth:test')
 def test_read_command_cannot_be_option_injected(self):
  calls=[]
  for value in ('--help','a;touch /tmp/a','a\nfoo','../ens9'):
   with self.subTest(value=value),self.assertRaises(ValueError):read_runtime(lambda *a:calls.append(a),value)
  self.assertEqual(calls,[])
 def test_one_readonly_query(self):
  calls=[]
  def run(*args):calls.append(args);return RAW
  self.assertEqual(read_runtime(run,'ens9'),self.status);self.assertEqual(len(calls),1);self.assertEqual(calls[0][-3:],('device','show','ens9'))
 def test_no_secret_fields_requested(self):
  calls=[];read_runtime(lambda *a:(calls.append(a),RAW)[1],'ens9');self.assertNotIn('--show-secrets',calls[0])
 def test_invalid_response_has_native_error(self):
  with self.assertRaisesRegex(NetworkError,'could not be read'):read_runtime(lambda *a:'bad','ens9')
 def test_wrong_active_uuid(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,profile_uuid=OTHER))
 def test_wrong_device_type(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,kind='wifi'))
 def test_missing_profile_after_connected_is_not_success(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,profile_uuid=''))
 def test_activation_can_be_pending_without_uuid(self):
  with self.assertRaises(RuntimeMismatch)as e:verify_runtime(self.c,replace(self.status,state=70,profile_uuid=''))
  self.assertTrue(e.exception.pending)
 def test_cable_loss_is_final(self):
  with self.assertRaises(RuntimeMismatch)as e:verify_runtime(self.c,replace(self.status,carrier=False))
  self.assertFalse(e.exception.pending)
 def test_inactive_profile_is_not_activated_or_queried(self):verify_runtime(replace(self.c,active=False),None)
 def test_dhcp_without_address_is_pending(self):
  with self.assertRaises(RuntimeMismatch)as e:verify_runtime(profile(ipv4=IPv4Config()),replace(self.status,addresses=()))
  self.assertTrue(e.exception.pending)
 def test_dhcp_link_local_is_not_accepted(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(profile(ipv4=IPv4Config()),replace(self.status,addresses=('169.254.1.2/16',)))
 def test_wrong_static_prefix(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,addresses=('192.0.2.10/25',)))
 def test_additional_addresses_preserved(self):
  c=replace(self.c,ipv4=replace(self.c.ipv4,extra_addresses=('192.0.2.11/24',)))
  with self.assertRaises(RuntimeMismatch):verify_runtime(c,self.status)
  verify_runtime(c,replace(self.status,addresses=self.status.addresses+('192.0.2.11/24',)))
 def test_gateway_missing(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,gateway=''))
 def test_neverdefault_does_not_demand_default_gateway(self):verify_runtime(replace(self.c,ipv4=replace(self.c.ipv4,never_default=True)),replace(self.status,gateway=''))
 def test_manual_dns_mismatch(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,dns=('192.0.2.54',)))
 def test_automatic_dns_allows_dhcp_servers(self):verify_runtime(replace(self.c,ipv4=replace(self.c.ipv4,manual_dns=False)),replace(self.status,dns=self.status.dns+('192.0.2.54',)))
 def test_search_case_and_trailing_dot(self):verify_runtime(self.c,replace(self.status,domains=('EXAMPLE.INVALID.',)))
 def test_search_missing(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(self.c,replace(self.status,domains=()))
 def test_ipv4_disabled_has_no_addresses(self):
  c=profile(ipv4=IPv4Config(method='disabled'))
  with self.assertRaises(RuntimeMismatch):verify_runtime(c,self.status)
  verify_runtime(c,replace(self.status,addresses=(),gateway='',dns=(),domains=()))

 def test_cleared_manual_gateway_must_not_remain_active(self):
  c=replace(self.c,ipv4=replace(self.c.ipv4,gateway=''))
  with self.assertRaises(RuntimeMismatch):verify_runtime(c,self.status)
  verify_runtime(c,replace(self.status,gateway=''))
 def test_cleared_manual_search_must_not_remain_active(self):
  c=replace(self.c,ipv4=replace(self.c.ipv4,search=()))
  with self.assertRaises(RuntimeMismatch):verify_runtime(c,self.status)
  verify_runtime(c,replace(self.status,domains=()))
 def test_disabled_ipv4_cannot_retain_dns(self):
  with self.assertRaises(RuntimeMismatch):verify_runtime(profile(ipv4=IPv4Config(method='disabled')),replace(self.status,addresses=(),gateway=''))
 def test_existing_link_local_can_be_verified_for_rollback(self):
  verify_runtime(profile(ipv4=IPv4Config(method='link-local')),replace(self.status,addresses=('169.254.1.2/16',),gateway='',dns=(),domains=()))

class ControllerEffectsTests(unittest.TestCase):
 def test_saved_success_with_wrong_live_effect_restores(self):
  before=NetworkState('test',(profile(),));pending=before.change_connection(UUID,ipv4=replace(before.connections[0].ipv4,address='192.0.2.20'));restored=[]
  class Backend:
   def apply(self,*_):pass
   def preferences(self):return pending
   def verify_runtime(self,c):
    if c.ipv4.address=='192.0.2.20':raise RuntimeMismatch('Wrong live address')
   def restore(self,state):restored.append(state)
  controller=NetworkController(Backend(),before);controller.pending=pending
  with self.assertRaisesRegex(NetworkError,'Wrong live address.*previous connection settings were restored'):controller.apply()
  self.assertEqual(restored,[before]);self.assertEqual(controller.applied,before);self.assertEqual(controller.pending,pending)
 def test_unchanged_ok_does_not_query_live_effect(self):
  state=NetworkState('test',(profile(),));calls=[]
  backend=SimpleNamespace(apply=lambda *a:None,preferences=lambda:state,verify_runtime=lambda c:calls.append(c))
  NetworkController(backend,state).apply();self.assertEqual(calls,[])
 def test_service_wait_is_bounded_and_restores_deadline(self):
  manager=GuestNetworkManager.__new__(GuestNetworkManager);manager.deadline=45;manager.run=lambda *a:RAW.replace('IP4.ADDRESS[1]:192.0.2.10/24','')
  clock=[0.]
  with patch('win95lx.control_panel.network_service.time.monotonic',side_effect=lambda:clock[0]),patch('win95lx.control_panel.network_service.time.sleep',side_effect=lambda t:clock.__setitem__(0,clock[0]+t)):
   with self.assertRaises(RuntimeMismatch):manager.verify_runtime(profile(ipv4=IPv4Config()))
  self.assertLessEqual(clock[0],10);self.assertEqual(manager.deadline,45)

 def test_connected_saved_profile_can_precede_live_address(self):
  manager=GuestNetworkManager.__new__(GuestNetworkManager);manager.deadline=None
  replies=iter((RAW.replace('IP4.ADDRESS[1]:192.0.2.10/24',''),RAW.replace('192.0.2.10/24','192.0.2.9/24'),RAW));manager.run=lambda *a:next(replies)
  with patch('win95lx.control_panel.network_service.time.sleep')as sleep:manager.verify_runtime(profile())
  self.assertEqual(sleep.call_count,2);self.assertIsNone(manager.deadline)

 def test_runtime_recovery_failure_is_not_reported_as_restored(self):
  before=NetworkState('test',(profile(),));pending=before.change_connection(UUID,ipv4=replace(before.connections[0].ipv4,address='192.0.2.20'))
  backend=SimpleNamespace(apply=lambda *a:None,preferences=lambda:pending,restore=lambda state:None,verify_runtime=lambda c:(_ for _ in()).throw(RuntimeMismatch('Runtime wrong')))
  controller=NetworkController(backend,before);controller.pending=pending
  with self.assertRaisesRegex(NetworkError,'fully restored'):controller.apply()
  self.assertEqual(controller.applied,before)
 def test_failed_runtime_recovery_retains_service_journal(self):
  import tempfile
  from pathlib import Path
  from win95lx.control_panel.network_service import NetworkService,encode_state
  before=NetworkState('test',(profile(),));pending=before.change_connection(UUID,ipv4=replace(before.connections[0].ipv4,address='192.0.2.20'))
  class Backend:
   def __init__(self):self.state=before
   def preferences(self):return self.state
   def apply(self,requested,*_):self.state=requested
   def restore(self,state):self.state=state
   def verify_runtime(self,c):raise RuntimeMismatch('NIC did not recover')
  policy={'schema':1,'peer_uid':1001,'profiles':[{'uuid':UUID,'device':'ens9','kind':'802-3-ethernet','qa_only':False}]}
  with tempfile.TemporaryDirectory()as folder:
   journal=Path(folder)/'pending.json';service=NetworkService(Backend(),policy,guard=lambda:True,journal=journal)
   request={'operation':'apply','request_id':'a'*32,'baseline':encode_state(before),'pending':encode_state(pending)}
   with self.assertRaises(NetworkError):service.operation(request)
   self.assertTrue(journal.exists())
   with self.assertRaisesRegex(NetworkError,'interrupted'):service.operation(request)

class CollectorTests(unittest.TestCase):
 def run_case(self,kernel_address,live=None):
  import json,tempfile,sys,io
  from contextlib import redirect_stdout
  from pathlib import Path
  from dev import check_network_runtime as checker
  from win95lx.control_panel import network_runtime,network_preferences
  state=NetworkState('test',(profile(),));status=live or parse_runtime(RAW,'ens9')
  class Reader:
   run=None
   def preferences(self):return state
  def invoke(command,**kwargs):
   if command[:3]==['ip','-j','-4']:
    result=[{'addr_info':[{'family':'inet','local':kernel_address,'prefixlen':24}]}]if command[3]=='address'else[]
    return SimpleNamespace(stdout=json.dumps(result))
   return SimpleNamespace(stdout='Link 2 (ens9): 192.0.2.53\n')
  with tempfile.TemporaryDirectory()as tmp:
   output=Path(tmp)/'readback'
   with patch.object(sys,'argv',['check','--source',str(Path(network_runtime.__file__).resolve().parents[2]),'--device','ens9','--output',str(output)]),patch.object(network_preferences,'NetworkManager',Reader),patch.object(network_runtime,'read_runtime',return_value=status),patch.object(checker.subprocess,'run',side_effect=invoke),redirect_stdout(io.StringIO()):
    code=checker.main()
   result=json.loads((output/'result.json').read_text());self.assertEqual(output.stat().st_mode&0o777,0o700)
   return code,result
 def test_independent_kernel_mismatch_cannot_pass(self):
  code,result=self.run_case('192.0.2.99');self.assertEqual(code,1);self.assertTrue(result['profile_verified']);self.assertFalse(result['kernel_address_match'])
 def test_failed_runtime_verification_keeps_diagnostic_receipt(self):
  code,result=self.run_case('192.0.2.10',replace(parse_runtime(RAW,'ens9'),gateway=''))
  self.assertEqual(code,1);self.assertFalse(result['profile_verified']);self.assertIn('gateway',result['error']);self.assertTrue(result['kernel_address_match'])
 def test_profile_and_kernel_match(self):
  code,result=self.run_case('192.0.2.10');self.assertEqual(code,0);self.assertTrue(result['passed'])

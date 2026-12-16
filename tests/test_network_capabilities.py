"""Production profile admission and read-only capability contracts."""
import copy,json,sys,unittest
from unittest.mock import patch
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_network_service import Manager,UUID,OTHER
from win95lx.control_panel.network_service import NetworkService,validate_policy,validate_hardware,approve_hardware_profile
from win95lx.control_panel.network_preferences import ProfileCapability,NetworkError,NETWORK_EDITABLE_FIELDS
HARDWARE={'device_path':'/sys/devices/pci0000:00/0000:00:06.0','mac':'52:54:00:95:00:02'}

class CapabilityTests(unittest.TestCase):
    def setUp(self):
        self.manager=Manager();self.manager.state=self.manager.state.change_connection(UUID,device='ens9',kind='802-3-ethernet')
        self.hardware=dict(HARDWARE)
        self.policy={'schema':2,'peer_uid':1001,'profiles':[{'uuid':UUID,'device':'ens9','kind':'802-3-ethernet','qa_only':False,'hardware':dict(HARDWARE)}]}
        self.service=NetworkService(self.manager,self.policy,guard=lambda:True,hardware_reader=lambda device:dict(self.hardware))
    def request(self,pending=None):
        from win95lx.control_panel.network_service import encode_state
        baseline=self.manager.state
        pending=pending or baseline.change_connection(UUID,ipv4=replace(baseline.connections[0].ipv4,address='198.18.255.2'))
        return {'operation':'apply','request_id':'b'*32,'baseline':encode_state(baseline),'pending':encode_state(pending)}
    def test_schema2_hardware_profile_valid(self):self.assertEqual(validate_policy(self.policy)[1][UUID]['hardware'],HARDWARE)
    def test_schema1_compatibility_unchanged(self):
        policy={'schema':1,'peer_uid':1001,'profiles':[{'uuid':UUID,'device':'w95uat0','kind':'dummy','qa_only':True}]};self.assertEqual(validate_policy(policy)[0],1001)
    def test_schema2_requires_hardware_key(self):
        del self.policy['profiles'][0]['hardware']
        with self.assertRaises(ValueError):validate_policy(self.policy)
    def test_schema2_hardware_mac_must_be_real_format(self):
        for mac in ('bad','00:00:00:00:00:00','ff:ff:ff:ff:ff:ff','52:54:00:95:00:02\n'):
            with self.subTest(mac=mac),self.assertRaises(ValueError):validate_hardware({**HARDWARE,'mac':mac})
    def test_hardware_path_must_be_sysfs_device(self):
        for path in ('/tmp/fake','../sys/devices/nic','/sys/devices/../outside','/sys/class/net/ens9'):
            with self.subTest(path=path),self.assertRaises(ValueError):validate_hardware({**HARDWARE,'device_path':path})
    def test_approved_existing_hardware_profile(self):
        value=approve_hardware_profile(self.manager.state.connections[0],lambda device:dict(HARDWARE));self.assertEqual(value,self.policy['profiles'][0])
    def test_approval_rejects_dummy(self):
        with self.assertRaises(ValueError):approve_hardware_profile(replace(self.manager.state.connections[0],kind='dummy'),lambda device:HARDWARE)
    def test_approval_rejects_unbound_profile(self):
        with self.assertRaises(ValueError):approve_hardware_profile(replace(self.manager.state.connections[0],device=''),lambda device:HARDWARE)
    def test_capability_query_has_no_mutation(self):
        result=self.service.operation({'operation':'capabilities'});self.assertTrue(result['ok']);self.assertEqual(self.manager.writes,0)
    def test_capability_query_is_typed_and_no_hardware_details(self):
        row=self.service.operation({'operation':'capabilities'})['value']['profiles'][0];self.assertEqual(set(row),{'uuid','fields','reason'});self.assertEqual(set(row['fields']),set(NETWORK_EDITABLE_FIELDS))
    def test_capability_query_obeys_guest_guard(self):
        self.service.guard=lambda:False
        with self.assertRaises(NetworkError):self.service.operation({'operation':'capabilities'})
    def test_unknown_profile_readonly(self):
        self.manager.state=replace(self.manager.state,connections=self.manager.state.connections+(replace(self.manager.state.connections[0],uuid=OTHER),))
        rows=self.service.operation({'operation':'capabilities'})['value']['profiles'];self.assertEqual(rows[1]['fields'],())
    def test_profile_interface_mismatch_readonly(self):
        self.manager.state=self.manager.state.change_connection(UUID,device='ens10');cap=self.service.capability(self.manager.state.connections[0]);self.assertFalse(cap.editable)
    def test_profile_type_mismatch_readonly(self):
        self.manager.state=self.manager.state.change_connection(UUID,kind='dummy');self.assertFalse(self.service.capability(self.manager.state.connections[0]).editable)
    def test_replaced_hardware_readonly(self):
        self.hardware['mac']='52:54:00:95:00:03';self.assertFalse(self.service.capability(self.manager.state.connections[0]).editable)
    def test_moved_hardware_readonly(self):
        self.hardware['device_path']='/sys/devices/pci0000:00/0000:00:07.0';self.assertFalse(self.service.capability(self.manager.state.connections[0]).editable)
    def test_missing_hardware_readonly(self):
        self.service.hardware_reader=lambda device:(_ for _ in ()).throw(ValueError('missing'));self.assertFalse(self.service.capability(self.manager.state.connections[0]).editable)
    def test_capability_recheck_refuses_changed_hardware(self):
        self.assertTrue(self.service.capability(self.manager.state.connections[0]).editable);self.hardware['mac']='52:54:00:95:00:03'
        with self.assertRaises(NetworkError):self.service.operation(self.request())
        self.assertEqual(self.manager.writes,0)
    def test_prewrite_guard_refuses_changed_hardware(self):
        self.hardware['mac']='52:54:00:95:00:03'
        with self.assertRaises(NetworkError):self.service._guard_profile(self.manager.state.connections[0])
    def test_scoped_hardware_update(self):
        self.assertTrue(self.service.operation(self.request())['ok']);self.assertEqual(self.manager.state.connections[0].ipv4.address,'198.18.255.2')
    def test_unrelated_profile_prewrite_rejected(self):
        with self.assertRaises(NetworkError):self.service._guard_profile(replace(self.manager.state.connections[0],uuid=OTHER))
    def test_multiple_addresses_disable_method_switch_only(self):
        row=self.manager.state.connections[0];row=replace(row,ipv4=replace(row.ipv4,extra_addresses=('198.18.255.3/30',)));cap=self.service.capability(row);self.assertNotIn('method',cap.fields);self.assertIn('dns',cap.fields)
    def test_qa_capability_disallows_global_fields(self):
        manager=Manager();policy={'schema':1,'peer_uid':1001,'profiles':[{'uuid':UUID,'device':'w95uat0','kind':'dummy','qa_only':True}]};service=NetworkService(manager,policy,guard=lambda:True);fields=service.capability(manager.state.connections[0]).fields
        for name in ('gateway','search','autoconnect'):self.assertNotIn(name,fields)
    def test_capability_value_rejects_unknown_field(self):
        with self.assertRaises(ValueError):ProfileCapability(UUID,('shell',)).validate()
    def test_capability_value_rejects_duplicate_fields(self):
        with self.assertRaises(ValueError):ProfileCapability(UUID,('dns','dns')).validate()
    def test_capability_value_rejects_newline_reason(self):
        with self.assertRaises(ValueError):ProfileCapability(UUID,(),'unsafe\nreason').validate()
    def test_capability_field_lookup(self):
        cap=ProfileCapability(UUID,('dns',)).validate();self.assertTrue(cap.allows('dns'));self.assertFalse(cap.allows('gateway'))

    def test_capability_request_cannot_supply_peer_uid(self):
        with self.assertRaises(ValueError):self.service.operation({'operation':'capabilities','peer_uid':1001})
    def test_capability_refresh_resets_expired_command_budget(self):
        self.manager.deadline=0
        self.service.operation({'operation':'capabilities'})
        import time
        self.assertGreater(self.manager.deadline,time.monotonic())
    def test_missing_identity_is_not_reported_as_hardware_replacement(self):
        self.service.hardware_reader=lambda device:(_ for _ in ()).throw(ValueError('query unavailable'))
        reason=self.service.capability(self.manager.state.connections[0]).reason
        self.assertIn('could not be confirmed',reason);self.assertNotIn('changed',reason)
    def test_permanent_mac_uses_readonly_wired_property(self):
        from win95lx.control_panel.network_service import permanent_address
        with patch('subprocess.check_output',side_effect=['/org/freedesktop/NetworkManager/Devices/7\n','{"type":"s","data":"52:54:00:95:00:02"}'])as invoke:
            self.assertEqual(permanent_address('ens9'),HARDWARE['mac'])
            self.assertIn('org.freedesktop.NetworkManager.Device.Wired',invoke.call_args.args[0]);self.assertIn('PermHwAddress',invoke.call_args.args[0])
    def test_wireless_permanent_mac_property(self):
        from win95lx.control_panel.network_service import permanent_address
        with patch('subprocess.check_output',side_effect=['/org/freedesktop/NetworkManager/Devices/8','{"type":"s","data":"52:54:00:95:00:02"}'])as invoke:
            permanent_address('wlan0',True);self.assertIn('org.freedesktop.NetworkManager.Device.Wireless',invoke.call_args.args[0])
    def test_invalid_dbus_device_path_not_executed(self):
        from win95lx.control_panel.network_service import permanent_address
        with patch('subprocess.check_output',return_value='/some/other/path')as invoke:
            with self.assertRaises(ValueError):permanent_address('ens9')
            self.assertEqual(invoke.call_count,1)
    def test_permanent_property_must_be_string(self):
        from win95lx.control_panel.network_service import permanent_address
        with patch('subprocess.check_output',side_effect=['/org/freedesktop/NetworkManager/Devices/7','{"type":"i","data":7}']):
            with self.assertRaises(ValueError):permanent_address('ens9')

    def test_virtual_child_instance_uses_stable_pci_anchor(self):
        from win95lx.control_panel.network_service import hardware_identity
        with patch('win95lx.control_panel.network_service.permanent_address',return_value=HARDWARE['mac']),patch.object(Path,'resolve',return_value=Path('/sys/devices/pci0000:00/0000:00:06.0/virtio42')),patch.object(Path,'is_dir',return_value=True):
            self.assertEqual(hardware_identity('ens9'),HARDWARE)
    def test_platform_adapter_keeps_nonpci_anchor(self):
        from win95lx.control_panel.network_service import hardware_identity
        path='/sys/devices/platform/soc/fe0000.ethernet'
        with patch('win95lx.control_panel.network_service.permanent_address',return_value=HARDWARE['mac']),patch.object(Path,'resolve',return_value=Path(path)),patch.object(Path,'is_dir',return_value=True):
            self.assertEqual(hardware_identity('end0')['device_path'],path)

    def test_pending_recovery_disables_capability_fields_with_reason(self):
        import tempfile
        with tempfile.TemporaryDirectory()as directory:
            journal=Path(directory)/'pending.json';journal.write_text('{}');self.service.journal=journal
            rows=self.service.operation({'operation':'capabilities'})['value']['profiles'];self.assertTrue(rows)
            self.assertTrue(all(not row['fields']for row in rows));self.assertIn('Recovery',rows[0]['reason']);self.assertEqual(self.manager.writes,0)
    def test_pending_recovery_query_avoids_hardware_approval_probe(self):
        import tempfile
        with tempfile.TemporaryDirectory()as directory:
            journal=Path(directory)/'pending.json';journal.write_text('{}');self.service.journal=journal
            self.service.hardware_reader=lambda device:(_ for _ in ()).throw(AssertionError('No approval probe during recovery'))
            self.assertTrue(self.service.operation({'operation':'capabilities'})['ok'])

if __name__=='__main__':unittest.main()

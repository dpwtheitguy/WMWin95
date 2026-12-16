"""Public Network routes and non-mutating capability defaults."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.catalog import BY_KEY,entries,targets,implemented
from win95lx.shell.run_dialog import resolve_command
from win95lx.control_panel.network_preferences import NetworkManager,NetworkState,Connection
UUID='15f427dd-57f1-4a02-9c2f-3764d6230565'

class NetworkRegistrationTests(unittest.TestCase):
    def test_network_is_public_control_panel_entry(self):
        self.assertTrue(BY_KEY['network'].implemented);self.assertEqual(targets()['Network'],'network');self.assertIn(('cpl-network','Network','network'),entries())
    def test_original_network_command_and_short_alias(self):
        for command in ('control netcpl.cpl','netcpl.cpl','CONTROL.EXE NETCPL.CPL'):
            with self.subTest(command=command):self.assertEqual(resolve_command(command),('open','network'))
    def test_network_alias_stays_allowlisted(self):
        for command in ('control netcpl.cpl --run x','netcpl.cpl; echo wrong','control /tmp/netcpl.cpl','netcpl.cpl @1'):
            with self.subTest(command=command):self.assertIsNone(resolve_command(command))
    def test_registration_does_not_duplicate_network(self):self.assertEqual(sum(applet.key=='network'for applet in implemented()),1)
    def test_no_helper_means_explicit_readonly_profile(self):
        backend=NetworkManager(run=lambda *args:(_ for _ in ()).throw(AssertionError('Capability defaults must not invoke a command.')))
        state=NetworkState('win95lx-dev',(Connection(UUID,'Ethernet','ens2','802-3-ethernet'),))
        capability=backend.capabilities(state)[UUID];self.assertFalse(capability.editable);self.assertIn('service',capability.reason.lower())
    def test_unregistered_unsupported_applets_stay_unregistered(self):
        for key in ('modems','passwords','users'):self.assertFalse(BY_KEY[key].implemented)

    def test_generated_profile_uses_actual_adapter_product(self):
        state=NetworkState('win95lx-dev',(Connection(UUID,'netplan-ens2','ens2','802-3-ethernet'),))
        backend=NetworkManager(run=lambda *args:'GENERAL.DEVICE:ens2\nGENERAL.PRODUCT:Virtio network device')
        self.assertEqual(backend.display_names(state)[UUID],'Virtio network device')
    def test_generated_profile_falls_back_without_linux_profile_id(self):
        from win95lx.control_panel.network_preferences import NetworkError
        state=NetworkState('win95lx-dev',(Connection(UUID,'netplan-ens2','ens2','802-3-ethernet'),))
        backend=NetworkManager(run=lambda *args:(_ for _ in ()).throw(NetworkError('unavailable')))
        self.assertEqual(backend.display_names(state)[UUID],'Ethernet Adapter')
    def test_user_chosen_profile_name_preserved(self):
        state=NetworkState('win95lx-dev',(Connection(UUID,'Home office','ens2','802-3-ethernet'),))
        backend=NetworkManager(run=lambda *args:'GENERAL.DEVICE:ens2\nGENERAL.PRODUCT:Virtio network device')
        self.assertEqual(backend.display_names(state)[UUID],'Home office')
    def test_adapter_product_escaped_colon_parsed(self):
        state=NetworkState('win95lx-dev',(Connection(UUID,'netplan-ens2','ens2','802-3-ethernet'),))
        backend=NetworkManager(run=lambda *args:'GENERAL.DEVICE:ens2\nGENERAL.PRODUCT:Vendor\\: Ethernet adapter')
        self.assertEqual(backend.display_names(state)[UUID],'Vendor: Ethernet adapter')
    def test_name_discovery_is_readonly(self):
        calls=[]
        def query(*args):calls.append(args);return ''
        backend=NetworkManager(run=query);backend.display_names(NetworkState('win95lx-dev',(Connection(UUID,'netplan-ens2','ens2','802-3-ethernet'),)))
        self.assertEqual(calls,[('-t','--escape','yes','-f','GENERAL.DEVICE,GENERAL.PRODUCT','device','show')])

    def test_custom_netplan_prefix_is_not_mistaken_for_generated_interface_id(self):
        connection=Connection(UUID,'netplan-corporate office','ens2','802-3-ethernet')
        self.assertEqual(NetworkManager.display_label(connection,'Virtio network device'),'netplan-corporate office')


if __name__=='__main__':unittest.main()

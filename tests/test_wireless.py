import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch
from win95lx.control_panel.wireless import AccessPoint,SavedWireless,WirelessState,ConnectRequest,DBusWireless,visible_points,security,NM,ROOT,CONTROL,MODIFY_OWN,MODIFY_SYSTEM,RADIO
from win95lx.control_panel.network_preferences import NetworkError
D=ROOT+'/Devices/3';A=ROOT+'/AccessPoint/8';P=ROOT+'/Settings/4'

class Backend(DBusWireless):
    def __init__(self):
        self.calls=[];self.allowed={CONTROL:'yes',MODIFY_OWN:'yes',MODIFY_SYSTEM:'yes',RADIO:'yes'}
        self.state=WirelessState((D,),saved=(SavedWireless(P,'test-uuid','Office',b'Office','wpa-psk',True,('user:tester:',)),))
        self.dbus=SimpleNamespace(Boolean=bool,UInt32=int,ObjectPath=str,ByteArray=bytes,Array=lambda x,**kw:list(x),Dictionary=lambda x,**kw:dict(x))
    def permissions(self):return self.allowed
    def devices(self):return self.state.devices
    def snapshot(self,scan=False):return self.state
    def call(self,*args):self.calls.append(args);return (P,ROOT+'/ActiveConnection/5',{})if args[2]=='AddAndActivateConnection2'else ROOT+'/ActiveConnection/5'

class WirelessTests(unittest.TestCase):
    def test_security_classification(self):
        for values,expected in [((0,0,0),'open'),((1,0,0),'legacy'),((1,256,0),'wpa-psk'),((1,0,1024),'sae'),((1,0,512),'enterprise')]:self.assertEqual(security(*values),expected)
    def test_hidden_ssid_utf8_byte_limit(self):
        with self.assertRaises(ValueError):ConnectRequest(D,('é'*17).encode(),password='12345678').validate()
    def test_empty_name_rejected(self):
        with self.assertRaises(ValueError):ConnectRequest(D,b'',password='12345678').validate()
    def test_injection_device_rejected(self):
        with self.assertRaises(ValueError):ConnectRequest(D+';touch /tmp/x',b'Office',password='12345678').validate()
    def test_invalid_security_no_downgrade(self):
        with self.assertRaises(ValueError):ConnectRequest(D,b'Office','enterprise').validate()
    def test_wpa_short_key_rejected(self):
        with self.assertRaises(ValueError):ConnectRequest(D,b'Office',password='1234567').validate()
    def test_wpa_hex_key(self):self.assertIsNotNone(ConnectRequest(D,b'Office',password='a'*64).validate())
    def test_wpa_nonhex_64_rejected(self):
        with self.assertRaises(ValueError):ConnectRequest(D,b'Office',password='z'*64).validate()
    def test_sae_short_supported(self):ConnectRequest(D,b'Office','sae','a').validate()
    def test_open_needs_no_key(self):ConnectRequest(D,b'Office','open').validate()
    def test_secret_not_in_repr(self):self.assertNotIn('supersecret',repr(ConnectRequest(D,b'Office',password='supersecret')))
    def test_strongest_duplicate_with_security_identity(self):
        a=AccessPoint(A,D,b'Office',20,'wpa-psk');b=replace(a,path=A+'1',strength=90)
        c=replace(a,path=A+'2',security='open')
        self.assertEqual(set(visible_points([a,b,c])),{b,c})
    def test_active_point_not_lost_to_stronger_duplicate(self):
        a=AccessPoint(A,D,b'Office',20,'wpa-psk',True);self.assertEqual(visible_points([a,replace(a,path=A+'1',strength=90,active=False)]),(a,))
    def test_different_adapters_not_deduplicated(self):
        a=AccessPoint(A,D,b'Office',20,'open');self.assertEqual(len(visible_points([a,replace(a,device=D+'1')])),2)
    def test_unknown_ssid_decodes(self):self.assertIn('�',AccessPoint(A,D,b'\xff',20,'open').name)
    def test_no_elevation_for_auth_permission(self):
        b=Backend();b.allowed[CONTROL]='auth'
        with self.assertRaises(NetworkError):b.connect(ConnectRequest(D,b'Office',password='12345678'))
        self.assertEqual(b.calls,[])
    def test_removed_adapter_rejected_before_mutation(self):
        b=Backend();b.state=replace(b.state,devices=())
        with self.assertRaises(NetworkError):b.disconnect(D)
        self.assertEqual(b.calls,[])
    def test_connect_is_new_user_restricted_profile(self):
        b=Backend()
        with patch('getpass.getuser',return_value='tester'):b.connect(ConnectRequest(D,b'Office',password='12345678'))
        settings=b.calls[0][3];self.assertEqual(settings['connection']['permissions'],['user:tester:']);self.assertEqual(settings['802-11-wireless-security']['psk'],'12345678');self.assertEqual(b.calls[0][2],'AddAndActivateConnection2')
    def test_do_not_remember_volatile(self):
        b=Backend();b.connect(ConnectRequest(D,b'Guest','open',remember=False,autoconnect=False));self.assertEqual(b.calls[0][-1],{'persist':'volatile'})
    def test_sae_requires_pmf(self):
        b=Backend();b.connect(ConnectRequest(D,b'Office','sae','12345678'));self.assertEqual(b.calls[0][3]['802-11-wireless-security']['pmf'],3)
    def test_missing_saved_connection_no_delete(self):
        b=Backend()
        with self.assertRaises(NetworkError):b.forget(P+'9')
        self.assertEqual(b.calls,[])
    def test_forget_own_needs_own_permission(self):
        b=Backend();b.allowed[MODIFY_SYSTEM]='no'
        with patch('getpass.getuser',return_value='tester'):b.forget(P)
        self.assertEqual(b.calls[0],(P,NM+'.Settings.Connection','Delete'))
    def test_foreign_profile_requires_system_permission(self):
        b=Backend();b.allowed[MODIFY_SYSTEM]='auth'
        with patch('getpass.getuser',return_value='other'),self.assertRaises(NetworkError):b.forget(P)
        self.assertEqual(b.calls,[])
    def test_radio_authorization_and_boolean(self):
        b=Backend();b.allowed[RADIO]='no'
        with self.assertRaises(NetworkError):b.set_radio(True)
        with self.assertRaises(ValueError):b.set_radio('yes')
        self.assertEqual(b.calls,[])
    def test_saved_activation_does_not_modify_profile(self):
        b=Backend();b.activate_saved(P,D);self.assertEqual(b.calls,[(ROOT,NM,'ActivateConnection',P,D,'/')])
    def test_autoconnect_edits_only_uuid_property(self):
        b=Backend()
        with patch('getpass.getuser',return_value='tester'),patch('subprocess.run')as run:b.autoconnect(P,False)
        self.assertEqual(run.call_args.args[0],['nmcli','--wait','12','connection','modify','uuid','test-uuid','connection.autoconnect','no'])

class NetworkTrayTests(unittest.TestCase):
    def test_default_off_and_roundtrip(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from win95lx.control_panel.network_ui import load_tray,save_tray
        with TemporaryDirectory()as tmp:
            p=Path(tmp)/'pref.json';self.assertFalse(load_tray(p));save_tray(True,p);self.assertTrue(load_tray(p));self.assertEqual(p.stat().st_mode&0o777,0o600);save_tray(False,p);self.assertFalse(load_tray(p))
    def test_malformed_preference_stays_off(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from win95lx.control_panel.network_ui import load_tray
        with TemporaryDirectory()as tmp:
            p=Path(tmp)/'pref.json'
            for value in ('bad','[]','{"tray":"yes"}'):
                p.write_text(value);self.assertFalse(load_tray(p))
    def test_bad_toggle_rejected(self):
        from win95lx.control_panel.network_ui import save_tray
        with self.assertRaises(ValueError):save_tray(1)

class SelectionTests(unittest.TestCase):
    def test_refresh_keeps_ssid_after_signal_reorder(self):
        from win95lx.control_panel.wireless import row_identity,retain_selection
        a=AccessPoint(A,D,b'Office',20,'wpa-psk');b=replace(a,ssid=b'Guest')
        self.assertEqual(retain_selection([b,a],row_identity(a)),1)
    def test_removed_selection_returns_first_without_invalid_index(self):
        from win95lx.control_panel.wireless import retain_selection
        self.assertEqual(retain_selection([],('missing',)),0)

import json,os,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.desktop_enhancements import Enhancements
from win95lx.control_panel.boot_branding import BootBranding,profile,grub_config,protected,SettingsChanged


class BootTests(unittest.TestCase):
    def test_all_four_component_combinations_choose_original_profile(self):
        for ie4,plus,name in ((False,False,'classic'),(True,False,'ie4'),(False,True,'plus'),(True,True,'plus')):
            self.assertEqual(profile(Enhancements(ie4,plus)),name)
    def test_grub_dropin_only_accepts_curated_identifiers(self):
        for name in('classic','ie4','plus'):self.assertIn(('win95lx.boot='+name).encode(),grub_config(name))
        for name in('../other','x;reboot','plus\nanything','',None):
            with self.assertRaises(ValueError):grub_config(name)
    def test_protected_read_rejects_foreign_owner_symlink_and_writable_file(self):
        with TemporaryDirectory()as tmp:
            p=Path(tmp)/'settings';p.write_bytes(b'{}');p.chmod(0o600)
            self.assertEqual(protected(p,os.getuid(),20),b'{}')
            with self.assertRaises(ValueError):protected(p,os.getuid()+1,20)
            p.chmod(0o666)
            with self.assertRaises(ValueError):protected(p,os.getuid(),20)
            p.unlink();p.symlink_to(Path(tmp)/'target')
            with self.assertRaises(ValueError):protected(p,os.getuid(),20)
    def fixture(self,root,run):
        root=Path(root);settings=root/'desktop.json';settings.write_text('{"schema":1,"ie4":false,"plus":false}')
        settings.chmod(0o600);theme=root/'theme';theme.mkdir()
        for name in('classic','ie4','plus'):
            script=theme/(name+'.script');script.write_text('# Fixture\n');script.chmod(0o644)
        engine=BootBranding(settings,os.getuid(),root/'grub.cfg',root/'status.json',theme,run=run)
        actual=protected
        # Only curated-script fixture ownership substitutes for root ownership.
        def local(path,uid,limit):return actual(path,os.getuid()if Path(path).parent==theme else uid,limit)
        return engine,local
    def test_sync_writes_typed_profile_and_avoids_unchanged_regeneration(self):
        with TemporaryDirectory()as tmp:
            calls=[]
            def run(args,**kw):calls.append((args,kw));return SimpleNamespace(returncode=0,stdout='updated',stderr='')
            e,local=self.fixture(tmp,run)
            with patch('win95lx.control_panel.boot_branding.protected',side_effect=local):
                self.assertTrue(e.sync()['passed']);self.assertFalse(e.sync()['changed'])
            self.assertEqual(len(calls),1);self.assertEqual(calls[0][0],['/usr/sbin/update-grub'])
            self.assertEqual(e.grub.read_bytes(),grub_config('classic'))
    def test_regeneration_failure_restores_previous_dropin_and_records_failure(self):
        with TemporaryDirectory()as tmp:
            calls=[]
            def run(*_,**kw):calls.append(1);return SimpleNamespace(returncode=1 if len(calls)==1 else 0,stdout='',stderr='Fixture failure')
            e,local=self.fixture(tmp,run);e.grub.write_bytes(b'original\n')
            with patch('win95lx.control_panel.boot_branding.protected',side_effect=local):
                with self.assertRaises(RuntimeError):e.sync()
            self.assertEqual(e.grub.read_bytes(),b'original\n');status=json.loads(e.status.read_text())
            self.assertFalse(status['passed']);self.assertFalse(status['recovery_required']);self.assertEqual(len(calls),2)
    def test_new_choice_during_regeneration_requires_fresh_retry(self):
        with TemporaryDirectory()as tmp:
            def run(*_,**kw):e.settings.write_text('{"schema":1,"ie4":true,"plus":true}');return SimpleNamespace(returncode=0,stdout='',stderr='')
            e,local=self.fixture(tmp,run)
            with patch('win95lx.control_panel.boot_branding.protected',side_effect=local):
                with self.assertRaises(SettingsChanged):e.sync()
            self.assertFalse(e.status.exists())

if __name__=='__main__':unittest.main()

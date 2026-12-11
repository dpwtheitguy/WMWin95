import subprocess,unittest
from pathlib import Path
from unittest.mock import Mock
from win95lx.control_panel.deb_package import DebInfo,DebError
from win95lx.control_panel.deb_staging import StagedDeb
from win95lx.control_panel.deb_resolver import parse_plan,resolve

class ResolverTests(unittest.TestCase):
    def test_install_and_upgrade_summary(self):
        rows=parse_plan('Inst libapp [1.0] (2.0 Ubuntu:24.04/noble [amd64])\nInst app (1.0 local-deb [amd64])\nConf app (1.0 local-deb [amd64])')
        self.assertEqual([r.operation for r in rows],['update','install'])
        self.assertEqual(rows[0].old_version,'1.0')
    def test_removals_and_unknown_inst_format_rejected(self):
        for line in ('Remv core [1]','Purg core [1]','Inst ???'):
            with self.assertRaises(DebError):parse_plan(line)
    def test_duplicate_changes_rejected(self):
        with self.assertRaises(DebError):parse_plan('Inst app (1 local [all])\nInst app (2 local [all])')
    def fixture(self,arch='all'):
        staged=StagedDeb(Path('/private/service/package.deb'),DebInfo('app','1',arch,'','','sha',20));engine=Mock();engine.verify.return_value=staged.path
        return engine,staged
    def test_read_only_command_and_verification(self):
        engine,staged=self.fixture()
        def run(args,**kwargs):
            self.assertIn('-s',args);self.assertNotIn('-y',args);self.assertEqual(args[-1],str(staged.path))
            return subprocess.CompletedProcess(args,0,'Inst app (1 local [all])','')
        plan=resolve(engine,staged,architecture='amd64',run=run)
        self.assertEqual(engine.verify.call_count,2);self.assertFalse(plan.requires_download)
    def test_architecture_rejected_before_apt(self):
        engine,staged=self.fixture('arm64');run=Mock()
        with self.assertRaises(DebError):resolve(engine,staged,architecture='amd64',run=run)
        run.assert_not_called()
    def test_resolver_failure(self):
        engine,staged=self.fixture()
        with self.assertRaises(DebError):resolve(engine,staged,architecture='amd64',run=lambda *a,**k:subprocess.CompletedProcess([],100,'',''))
    def test_dependency_download_disclosure(self):
        engine,staged=self.fixture()
        plan=resolve(engine,staged,architecture='amd64',run=lambda *a,**k:subprocess.CompletedProcess([],0,'Inst dependency (1 Ubuntu [amd64])\nInst app (1 local [all])',''))
        self.assertTrue(plan.requires_download)
    def test_reinstall_is_explicit_and_distinct_from_upgrade(self):
        engine,staged=self.fixture()
        def run(args,**kwargs):
            self.assertIn('--reinstall',args)
            return subprocess.CompletedProcess(args,0,'Inst app [1] (1 local [all])','')
        plan=resolve(engine,staged,architecture='amd64',run=run,reinstall=True)
        self.assertTrue(plan.reinstall);self.assertEqual(plan.changes[0].operation,'reinstall')
    def test_arbitrary_option_rejected(self):
        engine,staged=self.fixture()
        with self.assertRaises(DebError):resolve(engine,staged,architecture='amd64',reinstall='--force-yes')

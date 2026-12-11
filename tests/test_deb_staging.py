import hashlib,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from win95lx.control_panel.deb_package import DebError,DebInfo
from win95lx.control_panel.deb_staging import DebStaging

class StagingTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.directory=self.root/'service';self.directory.mkdir(mode=0o700)
        self.source=self.root/'my package.deb';self.source.write_bytes(b'fixture bytes')
        self.engine=DebStaging(self.directory,owner_uid=os.getuid())
        self.info=DebInfo('app','1','all','','',hashlib.sha256(self.source.read_bytes()).hexdigest(),self.source.stat().st_size)
        self.mock=patch('win95lx.control_panel.deb_staging.inspect_deb',return_value=self.info);self.mock.start();self.addCleanup(self.mock.stop)
    def stage(self):return self.engine.stage(self.source,os.getuid())
    def test_copy_is_private_and_independent(self):
        staged=self.stage();self.assertEqual(staged.path.stat().st_mode & 0o777,0o600)
        self.source.write_bytes(b'replaced original');self.assertEqual(self.engine.verify(staged),staged.path)
    def test_wrong_owner_rejected(self):
        with self.assertRaises(DebError):self.engine.stage(self.source,os.getuid()+1)
        self.assertEqual(list(self.directory.iterdir()),[])
    def test_symlink_source_rejected(self):
        link=self.root/'link.deb';link.symlink_to(self.source)
        with self.assertRaises(DebError):self.engine.stage(link,os.getuid())
    def test_unprotected_directory_rejected(self):
        self.directory.chmod(0o755)
        with self.assertRaises(DebError):self.stage()
    def test_parser_failure_cleans_copy(self):
        with patch('win95lx.control_panel.deb_staging.inspect_deb',side_effect=DebError('bad package')):
            with self.assertRaises(DebError):self.stage()
        self.assertEqual(list(self.directory.iterdir()),[]);self.assertTrue(self.source.exists())
    def test_changed_staged_bytes_rejected(self):
        staged=self.stage();staged.path.write_bytes(b'x'*self.info.size)
        with self.assertRaises(DebError):self.engine.verify(staged)
    def test_symlink_staged_copy_rejected(self):
        staged=self.stage();staged.path.unlink();staged.path.symlink_to(self.source)
        with self.assertRaises(OSError):self.engine.verify(staged)

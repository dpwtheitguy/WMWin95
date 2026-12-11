import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from win95lx.control_panel.deb_package import inspect_deb, DebError

class DebInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.path = self.root / 'package with spaces;$.DEB'
        self.path.write_bytes(b'archive fixture')
    def run_fields(self, args, **kwargs):
        self.assertEqual(args[:2], ['/usr/bin/dpkg-deb', '--field'])
        self.assertEqual(Path(args[2]).read_bytes(), self.path.read_bytes())
        self.assertNotIn('shell', kwargs)
        kwargs['stdout'].write(b'Package: example-app\nVersion: 1.2-3\nArchitecture: all\nMaintainer: Example\nDescription: Example app\n second line\n')
        return subprocess.CompletedProcess(args, 0)
    def test_metadata_digest_and_literal_filename(self):
        info = inspect_deb(self.path, run=self.run_fields)
        self.assertEqual(info.package, 'example-app'); self.assertEqual(info.description, 'Example app\nsecond line')
        self.assertEqual(info.sha256, hashlib.sha256(self.path.read_bytes()).hexdigest())
    def test_symlink_rejected(self):
        link = self.root / 'link.deb'; link.symlink_to(self.path)
        with self.assertRaises(DebError): inspect_deb(link, run=self.run_fields)
    def test_directory_rejected(self):
        with self.assertRaises(DebError): inspect_deb(self.root, run=self.run_fields)
    def test_empty_and_oversize_rejected(self):
        with self.assertRaises(DebError): inspect_deb(self.path, max_bytes=1)
        self.path.write_bytes(b'')
        with self.assertRaises(DebError): inspect_deb(self.path)
    def test_corrupt_package(self):
        with self.assertRaises(DebError): inspect_deb(self.path, run=lambda *a, **kw: subprocess.CompletedProcess(a, 2))
    def test_timeout(self):
        def timeout(*args, **kwargs): raise subprocess.TimeoutExpired(args[0], 10)
        with self.assertRaises(DebError): inspect_deb(self.path, run=timeout)
    def test_invalid_or_large_metadata(self):
        for raw in (b'Package: INVALID\n', b'x' * 65537):
            def run(args, **kwargs):
                kwargs['stdout'].write(raw); return subprocess.CompletedProcess(args, 0)
            with self.assertRaises(DebError): inspect_deb(self.path, run=run)
    def test_installed_version_detects_installed_and_missing(self):
        from win95lx.control_panel.deb_package import installed_version
        self.assertEqual(installed_version('hello',run=lambda *a,**kw:subprocess.CompletedProcess([],0,'1\tinstalled','')),'1')
        self.assertIsNone(installed_version('hello',run=lambda *a,**kw:subprocess.CompletedProcess([],1,'','')))
        with self.assertRaises(DebError):installed_version('--anything')

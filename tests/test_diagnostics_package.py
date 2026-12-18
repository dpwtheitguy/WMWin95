"""The optional viewer package must never own core logging or event data."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('build_diagnostics_deb',ROOT/'dev/build_diagnostics_deb.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)

@unittest.skipUnless(shutil.which('dpkg-deb'),'Existing development dpkg-deb tool required')
class DiagnosticsPackage(unittest.TestCase):
    def source(self,root):
        source=root/'src/win95lx/apps/event_viewer.py';source.parent.mkdir(parents=True)
        source.write_text('class EventViewer:\n    pass\n');return root/'src'

    def test_payload_and_capability_exclude_services_logs_and_scripts(self):
        with TemporaryDirectory() as folder:
            root=Path(folder);source=self.source(root);result=builder.build(source,root/'build')
            subprocess.run(['dpkg-deb','-x',result['path'],str(root/'extract')],check=True)
            subprocess.run(['dpkg-deb','-e',result['path'],str(root/'control')],check=True)
            self.assertEqual(sorted(p.name for p in (root/'control').iterdir()),['control'])
            payload=root/'extract/usr/lib/python3/dist-packages/win95lx_optional/diagnostics.py'
            self.assertEqual(payload.read_bytes(),(source/'win95lx/apps/event_viewer.py').read_bytes())
            self.assertEqual(json.loads((root/'extract/usr/share/win95lx/components/diagnostics.json').read_text()),builder.CAPABILITY)
            self.assertFalse((root/'extract/var').exists());self.assertFalse((root/'extract/etc').exists())
            self.assertFalse(list((root/'extract').rglob('*.service')))
            self.assertFalse(result['host_install_performed'])

    def test_two_builds_with_same_source_are_byte_identical(self):
        with TemporaryDirectory() as folder:
            root=Path(folder);source=self.source(root)
            one=builder.build(source,root/'one');two=builder.build(source,root/'two')
            self.assertEqual(one['deb_sha256'],two['deb_sha256'])

    def test_invalid_source_is_rejected_before_output_creation(self):
        with TemporaryDirectory() as folder:
            root=Path(folder);source=self.source(root)
            (source/'win95lx/apps/event_viewer.py').write_text('class WrongName: pass\n')
            with self.assertRaises(ValueError):builder.build(source,root/'bad')
            self.assertFalse((root/'bad').exists())

    def test_explicit_payload_revision_changes_package_version(self):
        with TemporaryDirectory() as folder:
            root=Path(folder);source=self.source(root)
            result=builder.build(source,root/'revision',version='2026.12.17.2')
            version=subprocess.check_output(['dpkg-deb','-f',result['path'],'Version'],text=True).strip()
            self.assertEqual(version,'2026.12.17.2')
            with self.assertRaises(ValueError):builder.build(source,root/'bad',version='../bad')
            self.assertFalse((root/'bad').exists())

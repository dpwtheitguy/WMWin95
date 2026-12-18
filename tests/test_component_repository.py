"""Reviewed component content, package identity and APT index must agree."""
import gzip
import importlib.util
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
ROOT=Path(__file__).resolve().parents[1]
def load(name):
 spec=importlib.util.spec_from_file_location(name,ROOT/'dev'/(name+'.py'))
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
builder=load('build_diagnostics_deb');repository=load('build_component_repository')
@unittest.skipUnless(shutil.which('dpkg-deb'),'Existing development dpkg-deb tool required')
class Repository(unittest.TestCase):
 def fixture(self,root):
  source=root/'src/win95lx/apps/event_viewer.py';source.parent.mkdir(parents=True);source.write_text('class EventViewer: pass\n')
  result=builder.build(root/'src',root/'build');result['path']=str(Path(result['path']).resolve())
  manifest=root/'review.json';manifest.write_text(json.dumps(result));return manifest,result
 def test_generated_index_is_bound_to_reviewed_bytes(self):
  with TemporaryDirectory()as directory:
   root=Path(directory);manifest,record=self.fixture(root);result=repository.build(manifest,root/'repo')
   index=(root/'repo/Packages').read_bytes()
   self.assertEqual(gzip.decompress((root/'repo/Packages.gz').read_bytes()),index)
   self.assertIn(('SHA256: '+record['deb_sha256']).encode(),index)
   self.assertEqual((root/'repo/pool'/Path(record['path']).name).read_bytes(),Path(record['path']).read_bytes())
   self.assertFalse(result['host_install_performed']);self.assertFalse(result['source_registered'])
 def test_local_source_caches_archives_for_offline_commit(self):
  with TemporaryDirectory()as directory:
   root=Path(directory);manifest,record=self.fixture(root);result=repository.build(manifest,root/'repo')
   self.assertEqual(result['setup_source'],f"deb [trusted=yes] copy:/opt/win95lx/components/repository-{record['version']} ./")
   self.assertIn(b'Filename: pool/',(root/'repo/Packages').read_bytes())
   self.assertNotIn('file:',result['setup_source'])
   self.assertFalse(result['source_registered'])
 def test_changed_package_is_rejected_before_output_creation(self):
  with TemporaryDirectory()as directory:
   root=Path(directory);manifest,record=self.fixture(root)
   with Path(record['path']).open('ab')as stream:stream.write(b'changed')
   with self.assertRaises(ValueError):repository.build(manifest,root/'bad')
   self.assertFalse((root/'bad').exists())
 def test_renamed_package_cannot_inject_an_index_field(self):
  with TemporaryDirectory()as directory:
   root=Path(directory);manifest,record=self.fixture(root)
   original=Path(record['path']);renamed=original.with_name('wrong\nFilename.deb');original.rename(renamed)
   record['path']=str(renamed);manifest.write_text(json.dumps(record))
   with self.assertRaises(ValueError):repository.build(manifest,root/'bad')
   self.assertFalse((root/'bad').exists())

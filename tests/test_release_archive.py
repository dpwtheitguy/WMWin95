import io,json,sys,tarfile,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from candidate_scope import inventory
from release_archive import build_source_archive

class ReleaseArchiveTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.source=self.root/'src';self.source.mkdir();self.file=self.source/'app.py';self.file.write_text('print(1)\n');self.file.chmod(0o644);self.manifest=self.root/'manifest.json';self.write_manifest();self.output=self.root/'release.tar'
 def write_manifest(self):self.manifest.write_text(json.dumps(inventory(self.source),indent=2)+'\n')
 def build(self):return build_source_archive(self.source,self.manifest,self.output)
 def test_stale_bytecode_cannot_enter_verified_release(self):
  cache=self.source/'__pycache__';cache.mkdir();(cache/'app.cpython-312.pyc').write_bytes(b'stale');(self.source/'app.pyc').write_bytes(b'flat stale')
  result=self.build();self.assertEqual(result['source_files'],1)
  with tarfile.open(self.output)as t:self.assertEqual(set(t.getnames()),{'src/app.py','source-manifest.json'});self.assertEqual(t.extractfile('src/app.py').read(),b'print(1)\n')
 def test_new_unreviewed_source_is_rejected(self):
  (self.source/'other.py').write_text('pass');self.assertRaises(ValueError,self.build);self.assertFalse(self.output.exists())
 def test_changed_source_is_rejected(self):
  self.file.write_text('print(2)\n');self.assertRaises(ValueError,self.build);self.assertFalse(self.output.exists())
 def test_symlink_source_is_rejected(self):
  (self.source/'link.py').symlink_to(self.file);self.assertRaises(ValueError,self.build)
 def test_existing_archive_is_never_overwritten(self):
  self.output.write_bytes(b'preserve');self.assertRaises(FileExistsError,self.build);self.assertEqual(self.output.read_bytes(),b'preserve')
 def test_mode_and_exact_manifest_bytes_are_preserved(self):
  self.file.chmod(0o755);self.write_manifest();self.build()
  with tarfile.open(self.output)as t:self.assertEqual(t.getmember('src/app.py').mode,0o755);self.assertEqual(t.extractfile('source-manifest.json').read(),self.manifest.read_bytes())
 def test_publish_race_preserves_other_writer(self):
  import release_archive
  link=release_archive.os.link
  def race(a,b):Path(b).write_bytes(b'other publisher');return link(a,b)
  with patch.object(release_archive.os,'link',side_effect=race):self.assertRaises(FileExistsError,self.build)
  self.assertEqual(self.output.read_bytes(),b'other publisher');self.assertFalse(list(self.root.glob('.release-archive-*')))
 def test_dangling_output_symlink_is_rejected(self):
  target=self.root/'other.tar';self.output.symlink_to(target)
  self.assertRaises(ValueError,self.build);self.assertFalse(target.exists());self.assertTrue(self.output.is_symlink())
 def test_mid_package_source_change_cleans_owned_temporary(self):
  original=Path.read_bytes;reads=[0]
  def changed(path):
   data=original(path)
   if path==self.file:
    reads[0]+=1
    if reads[0]==2:self.file.write_text('print(3)\n')
   return data
  with patch.object(Path,'read_bytes',changed):self.assertRaises(ValueError,self.build)
  self.assertFalse(self.output.exists());self.assertFalse(list(self.root.glob('.release-archive-*')))
 def test_archive_cannot_modify_source_tree(self):
  self.assertRaises(ValueError,build_source_archive,self.source,self.manifest,self.source/'release.tar')

if __name__=='__main__':unittest.main()

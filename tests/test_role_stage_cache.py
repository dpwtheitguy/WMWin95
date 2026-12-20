"""An unproduced seed change must not reuse previously qualified role maps."""
import sys,tempfile,unittest,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_assets import source_upstream
from asset_cache import StageCache

class RoleStageCache(unittest.TestCase):
 def test_changed_seed_reaches_source_validation_instead_of_cache_hit(self):
  with tempfile.TemporaryDirectory()as temporary:
   root=Path(temporary);out=root/'assets';out.mkdir();seed=out/'wordpad-ruler.png';seed.write_bytes(b'qualified source');calls=[]
   upstream=source_upstream('stage_wordpad_roles',{'upstream_outputs':[seed.name]},out)
   def builder():
    calls.append(1)
    if seed.read_bytes()!=b'qualified source':raise ValueError('Changed source identity')
    (out/'ruler.roles').write_bytes(b'qualified roles');return [{'output':'ruler.roles'}]
   for unused in range(2):StageCache(out,root/'cache').run('roles',builder,upstream=upstream)
   self.assertEqual(len(calls),1)
   stamp=seed.stat();seed.write_bytes(b'unqualified replacement');os.utime(seed,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
   with self.assertRaisesRegex(ValueError,'source identity'):StageCache(out,root/'cache').run('roles',builder,upstream=upstream)
   self.assertEqual(len(calls),2)
 def test_source_paths_cannot_escape_bundle(self):
  with self.assertRaises(ValueError):source_upstream('stage_wordpad_roles',{'upstream_outputs':['../other.png']},Path('/tmp/assets'))

if __name__=='__main__':unittest.main()

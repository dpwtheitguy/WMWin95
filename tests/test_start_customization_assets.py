"""The wizard stage must integrate with the installer's iterable manifest/cache."""
import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from stage_start_customization_assets import stage
from asset_cache import StageCache
class StageTests(unittest.TestCase):
 @unittest.skipUnless((ROOT/'private/taskbar-followup-20261211/native-shortcut-folder.png').is_file(),'Private native input absent')
 def test_manifest_and_cache_round_trip(self):
  with tempfile.TemporaryDirectory(dir=ROOT/'private')as temporary:
   base=Path(temporary);output=base/'output';output.mkdir();cache=StageCache(output,base/'cache');calls=[]
   def build():calls.append(True);return stage(output)
   config=json.loads((ROOT/'config/asset-stage-dependencies.json').read_text())['stages']['stage_start_customization_assets']
   dependencies=[ROOT/path for path in config['private_inputs']+config['conservative_code_closure']]
   first=cache.run('wizard',build,dependencies=dependencies)
   self.assertIsInstance(first,list);self.assertEqual(len(first),9)
   images={row['output']:(output/row['output']).read_bytes()for row in first}
   self.assertEqual(len(images),9)
   second=cache.run('wizard',build,dependencies=dependencies)
   self.assertEqual(first,second);self.assertEqual(len(calls),1)
   self.assertEqual(images,{name:(output/name).read_bytes()for name in images})

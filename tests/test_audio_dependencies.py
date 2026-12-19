import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_dependency_checks',ROOT/'tools/check_dependencies.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class AudioDependencyContract(unittest.TestCase):
 def setUp(self):self.document=json.loads((ROOT/'config/installer-dependencies.json').read_text())
 def test_shipped_profiles_supply_sound_playback_and_session_routing(self):
  required={'pipewire','pipewire-bin','pipewire-pulse','wireplumber','pulseaudio-utils','libsndfile1'}
  for profile in ('base','windows95','development','audio'):
   with self.subTest(profile=profile):self.assertTrue(required<=set(module.packages(self.document,profile)))
 def test_audio_adds_no_foreign_architecture(self):
  self.assertTrue(all(':'not in package for package in self.document['groups']['audio']['packages']))
 def test_user_service_scope_and_functional_checks_are_declared(self):
  group=self.document['groups']['audio'];self.assertTrue(all('(user)'in service for service in group['services']));self.assertTrue(any('nonadmin'in check for check in group['checks']));self.assertTrue(any('ADPCM'in check for check in group['checks']))
if __name__=='__main__':unittest.main()

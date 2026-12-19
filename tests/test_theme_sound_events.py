from copy import deepcopy
import json,unittest,tempfile,configparser,importlib.util,sys
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from win95lx.control_panel.sound_preferences import SoundPreferences,KEYS,LEGACY_KEYS,canonical_event_name
class Events(unittest.TestCase):
 def test_native_twenty_aliases(self):
  self.assertEqual(len(KEYS),20);self.assertEqual(KEYS-LEGACY_KEYS,{'SystemDefault','RingIn','RingOut'})
 def test_case_insensitive_native_names(self):
  for value in ('Ringout','RINGOUT','ringOUT'):self.assertEqual(canonical_event_name(value),'RingOut')
  self.assertIsNone(canonical_event_name('Unknown'));self.assertIsNone(canonical_event_name(None))
 def test_legacy_assignments_preserved_without_mutating_inputs(self):
  old={k:'sound-custom.wav' for k in LEGACY_KEYS};saved=deepcopy(old)
  value=SoundPreferences(scheme='Custom',events=old,schemes={'Saved':old}).validate()
  self.assertEqual(old,saved)
  for k in LEGACY_KEYS:self.assertEqual(value.events[k],old[k]);self.assertEqual(value.schemes['Saved'][k],old[k])
  self.assertTrue(all(value.events[k]==value.schemes['Saved'][k]=='' for k in KEYS-LEGACY_KEYS))
 def test_malformed_partial_is_not_migrated(self):
  value={k:''for k in LEGACY_KEYS};value.pop('SystemStart')
  with self.assertRaises(ValueError):SoundPreferences(events=value).validate()
 def test_new_assignments_roundtrip_without_resetting_old(self):
  value=SoundPreferences().assign('SystemDefault','sound-beep.wav').assign('RingOut','sound-ring.wav').save_scheme('Telephone')
  restored=SoundPreferences(**json.loads(json.dumps(value.__dict__))).validate()
  self.assertEqual(restored,value);self.assertEqual(restored.events['SystemStart'],'sound-mssound.wav')
 def test_no_sounds_includes_new_aliases(self):self.assertTrue(all(not v for v in SoundPreferences().select('No Sounds').events.values()))
 def test_event_dispatch_resolves_case_without_playing_host_audio(self):
  from win95lx.sound import play_event
  with patch('win95lx.sound.preferences',return_value=SimpleNamespace(events={'RingOut':'sound-ring.wav'})),patch('win95lx.sound._player.play') as play:
   self.assertTrue(play_event(Path('/fake/assets'),'ringout'))
   play.assert_called_once_with(Path('/fake/assets/sound-ring.wav'))
 def test_unknown_alias_does_not_read_or_play(self):
  from win95lx.sound import play_event
  with patch('win95lx.sound.preferences')as prefs,patch('win95lx.sound._player.play')as play:
   self.assertFalse(play_event(Path('/fake/assets'),'not-a-system-event'));prefs.assert_not_called();play.assert_not_called()

class NativeSoundStageTests(unittest.TestCase):
 def test_lowercase_legacy_ring_alias_is_retained_by_real_stager(self):
  import importlib.util,wave
  spec=importlib.util.spec_from_file_location('stage_sound_events_under_test',ROOT/'tools/stage_sound_library.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  with tempfile.TemporaryDirectory()as temp:
   root=Path(temp);plus=root/'private/cabsets/plus95';plus.mkdir(parents=True);media=root/'private/reference/media/plus';media.mkdir(parents=True)
   (media/'PLUS.INF').write_text('TEST.THM<Test.Theme>\nTEST.WAV<Tone.wav>\n')
   with wave.open(str(plus/'TEST.WAV'),'wb')as out:out.setnchannels(1);out.setsampwidth(2);out.setframerate(8000);out.writeframes(bytes(160))
   (plus/'TEST.THM').write_text('[AppEvents\\Schemes\\Apps\\.Default\\Ringout\\.Current]\nDefaultValue=%ThemeDir%Tone.wav\n[AppEvents\\Schemes\\Apps\\.Default\\SystemDefault\\.Current]\nDefaultValue=%ThemeDir%Tone.wav\n')
   output=root/'output';output.mkdir()
   with patch.object(module,'ROOT',root),patch.object(module,'SOURCES',(('plus','Plus! 95','plus95'),)):module.stage(output)
   events=json.loads((output/'sound-library.json').read_text())['schemes']['Plus! / Test']
   self.assertEqual(set(events),KEYS);self.assertEqual(events['RingOut'],events['SystemDefault']);self.assertTrue((output/events['RingOut']).is_file());self.assertEqual(events['RingIn'],'')
 def test_legacy_controller_load_cancel_does_not_rewrite_original_file(self):
  from win95lx.control_panel.preferences import PreferenceController
  from win95lx.control_panel.sound_preferences import SoundBackend
  old={'scheme':'Custom','events':{key:'' for key in LEGACY_KEYS},'schemes':{'Saved':{key:'' for key in LEGACY_KEYS}}}
  with tempfile.TemporaryDirectory()as temp:
   path=Path(temp)/'sounds.json';before=json.dumps(old,indent=3).encode();path.write_bytes(before)
   controller=PreferenceController(path,SoundBackend(Path(temp)),SoundPreferences);controller.cancel()
   self.assertEqual(path.read_bytes(),before);self.assertEqual(set(controller.pending.events),KEYS);self.assertEqual(set(controller.pending.schemes['Saved']),KEYS)

if __name__=='__main__':unittest.main()

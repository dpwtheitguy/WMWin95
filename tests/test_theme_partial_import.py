import unittest,tempfile,re
from pathlib import Path
from copy import deepcopy
from win95lx.control_panel.theme_import import import_theme,CURSORS
from win95lx.control_panel.sound_preferences import KEYS

def full():
 return '[Control Panel\\Desktop]\nWallpaper=\nTileWallpaper=0\nPattern=(None)\n[Control Panel\\Cursors]\n'+''.join(k+'=\n'for k in CURSORS)+'[AppEvents\\Schemes\\Apps\\.Default\\SystemStart\\.Current]\nDefaultValue=\n'
def omitted(text,section):
 return ''.join(p for p in re.split(r'(?m)(?=^\[)',text)if not p.startswith('[')or not section(p[1:p.index(']')]))
class PartialImport(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name)
  self.baseline={'wallpaper':{'file':'/prior.bmp','mode':'tile','pattern':'Custom','pattern_rows':[3]*8},'pointers':{'scheme':'3D','overrides':{'arrow':'/unavailable-current.cur'}},'sounds':{'scheme':'Prior','events':dict.fromkeys(KEYS,'/unavailable-current.wav')}}
 def load(self,text,base=None):return import_theme(text.encode(),self.root/'Partial.theme',base or self.baseline,self.root/'cache')[1]
 def test_missing_cursor_section_resets_instead_of_merging_current(self):
  before=deepcopy(self.baseline);value=self.load(omitted(full(),lambda s:s=='Control Panel\\Cursors'))
  self.assertEqual(value['pointers'],{'scheme':'(None)','overrides':{}});self.assertEqual(self.baseline,before);self.assertFalse((self.root/'cache').exists())
 def test_missing_sound_sections_clear_all_known_slots_instead_of_merging(self):
  before=deepcopy(self.baseline);value=self.load(omitted(full(),lambda s:s.startswith('AppEvents\\')))
  self.assertEqual(value['sounds'],{'scheme':'','events':dict.fromkeys(KEYS,'')});self.assertEqual(self.baseline,before);self.assertFalse((self.root/'cache').exists())
 @unittest.expectedFailure
 def test_native_omitted_sound_event_is_cleared_not_merged(self):
  value=self.load(full());self.assertEqual(value['sounds']['events']['SystemStart'],'');self.assertEqual(value['sounds']['events']['SystemAsterisk'],'')
 @unittest.expectedFailure
 def test_native_missing_arrow_is_defaulted_without_rejecting_the_file(self):
  value=self.load(full().replace(next(iter(CURSORS))+'=\n','',1))
  self.assertEqual(value['pointers'],{'scheme':'(None)','overrides':{}})
 @unittest.expectedFailure
 def test_native_present_empty_cursor_section_defaults_roles(self):
  value=self.load(full().replace(''.join(k+'=\n'for k in CURSORS),''))
  self.assertEqual(value['pointers'],{'scheme':'(None)','overrides':{}})
 def test_unknown_foreign_sound_sections_retain_existing_import_semantics(self):
  text=omitted(full(),lambda s:s.startswith('AppEvents\\'))+'[AppEvents\\Schemes\\Apps\\Foreign\\Unknown\\.Current]\nDefaultValue=\n'
  self.assertEqual(self.load(text)['sounds'],self.baseline['sounds'])
 @unittest.expectedFailure
 def test_native_missing_desktop_wallpaper_clear_remains_a_compatibility_gap(self):
  # Native accepts this file and clears wallpaper; pattern/mode qualification
  # is still pending. Do not count the current rejection as passing parity.
  value=self.load(omitted(full(),lambda s:s=='Control Panel\\Desktop'))
  self.assertEqual(value['wallpaper']['file'],'')
  self.assertEqual(value['wallpaper']['pattern'],'(None)')
  self.assertEqual(value['wallpaper']['pattern_rows'],[0]*8)
 def test_unknown_baseline_sound_aliases_are_not_silently_removed_or_accepted(self):
  base=deepcopy(self.baseline);base['sounds']['events']['LinuxOnly']='custom.wav'
  with self.assertRaises(ValueError):self.load(omitted(full(),lambda s:s.startswith('AppEvents\\')),base)
  self.assertEqual(base['sounds']['events']['LinuxOnly'],'custom.wav')

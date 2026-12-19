import unittest,tempfile
from pathlib import Path
from win95lx.control_panel.theme_store import ThemeStore,decode_theme,encode_theme
from win95lx.control_panel.sound_preferences import KEYS
class CatalogRecovery(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
  self.media=self.root/'original.bmp';self.media.write_bytes(b'original media')
  self.value={'wallpaper':{'file':str(self.media),'mode':'center','pattern':'(None)','pattern_rows':[0]*8},'pointers':{'scheme':'(None)','overrides':{}},'sounds':{'scheme':'No Sounds','events':{k:''for k in KEYS}}}
  self.bad=b'[Win95LX.Theme]\nSchema=1\nName=Broken\nSettings='+b'['*20000+b'0'+b']'*20000+b'\n'
 def test_import_rejects_deep_definition_as_a_regular_read_error(self):
  with self.assertRaisesRegex(ValueError,'cannot be read'):decode_theme(self.bad)
 def test_invalid_entry_does_not_block_valid_and_factory_themes(self):
  (self.root/'Broken.theme').write_bytes(self.bad);good=encode_theme('Good',self.value);(self.root/'Good.theme').write_bytes(good)
  store=ThemeStore(self.root,{'Factory':self.value});self.assertEqual(set(store.catalog()),{'Good','Factory'})
  self.assertEqual(store.errors,{'Broken.theme':'The theme definition cannot be read.'})
  self.assertEqual((self.root/'Broken.theme').read_bytes(),self.bad);self.assertEqual((self.root/'Good.theme').read_bytes(),good);self.assertEqual(self.media.read_bytes(),b'original media')
 def test_replacing_bad_file_allows_retry_without_resetting_other_definitions(self):
  (self.root/'Broken.theme').write_bytes(self.bad);store=ThemeStore(self.root,{'Factory':self.value});self.assertEqual(set(store.catalog()),{'Factory'})
  (self.root/'Broken.theme').write_bytes(encode_theme('Broken',self.value));self.assertEqual(set(store.catalog()),{'Factory','Broken'});self.assertEqual(store.errors,{})

 def test_deep_hidden_catalog_is_rejected_without_resetting_tombstones(self):
  data=b'['*20000+b'0'+b']'*20000
  path=self.root/'.hidden.json';path.write_bytes(data);store=ThemeStore(self.root,{'Factory':self.value})
  with self.assertRaisesRegex(ValueError,'catalog cannot be read'):store.catalog()
  self.assertEqual(path.read_bytes(),data);self.assertEqual(self.media.read_bytes(),b'original media')
  path.write_bytes(b'[]');self.assertEqual(set(store.catalog()),{'Factory'})
 def test_existing_size_limit_still_rejects_before_json_decode(self):
  from unittest.mock import patch
  from win95lx.control_panel.theme_store import MAX_DEFINITION
  with patch('win95lx.control_panel.theme_store.json.loads',side_effect=AssertionError('must not parse')):
   with self.assertRaisesRegex(ValueError,'too large'):decode_theme(b' '* (MAX_DEFINITION+1))

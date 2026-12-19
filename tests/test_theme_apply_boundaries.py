"""Theme-controller rollback boundaries. Five non-appearance providers are file doubles.
These tests establish controller/file recovery, not device effects.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from copy import deepcopy
import errno,json,os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from win95lx.control_panel.theme_preferences import ThemeController,COMPONENTS
from win95lx.control_panel.theme_appearance import Appearance,AppearanceProvider,DEFAULTS
class FileProvider:
 def __init__(self,path):self.path=path;self.value={'old':True};self.path.write_bytes(b'original bytes')
 def snapshot(self):return deepcopy(self.value),self.path.read_bytes()
 def apply(self,value):self.value=deepcopy(value);self.path.write_text(json.dumps(value))
 def restore(self,snapshot):self.value=deepcopy(snapshot[0]);self.path.write_bytes(snapshot[1])
class ThemeBoundaries(unittest.TestCase):
 def setUp(self):
  self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.runtime=Appearance();self.runtime.font_resolver=lambda *_:object();self.providers={name:FileProvider(self.root/(name+'.json'))for name in COMPONENTS if name not in DEFAULTS}
  for name in DEFAULTS:
   p=AppearanceProvider(name,self.root/(name+'.json'),self.runtime);p.path.write_text(json.dumps(DEFAULTS[name],indent=3));self.providers[name]=p
  self.theme={name:({'new':True} if name not in DEFAULTS else deepcopy(DEFAULTS[name]))for name in COMPONENTS};self.theme['colors']['ButtonFace']=[12,34,56];self.theme['fonts']['menu']['weight']=700;self.theme['metrics']['caption_height']=24
  self.controller=ThemeController({'Eight':self.theme},self.providers,self.root/'selection.json');self.before={name:p.snapshot()for name,p in self.providers.items()}
 def assert_original(self):
  self.assertEqual({name:p.snapshot()for name,p in self.providers.items()},self.before);self.assertFalse((self.root/'selection.json').exists());self.assertFalse(any(p.name.startswith('.') or p.name.endswith('.tmp') for p in self.root.iterdir()))
 def test_eight_apply_reopen_then_cancel_keeps_applied(self):
  self.controller.select('Eight',COMPONENTS);self.controller.apply();self.assertEqual(self.runtime.color('ButtonFace'),(12,34,56));self.assertEqual(set(json.loads(self.controller.path.read_text())['components']),set(COMPONENTS));self.controller.cancel();self.assertEqual(self.controller.pending,self.controller.applied)
  again=ThemeController({'Eight':self.theme},self.providers,self.controller.path);self.assertEqual(again.applied,self.controller.applied)
 def test_cancel_pending_has_no_effect_on_eight_providers(self):
  self.controller.select('Eight',COMPONENTS);self.controller.cancel();self.assert_original()
 def test_late_saver_failure_restores_exact_appearance_file_bytes(self):
  self.controller.select('Eight',COMPONENTS);original=self.providers['screensaver'].apply
  def fail(value):original(value);raise RuntimeError('late saver failure')
  with patch.object(self.providers['screensaver'],'apply',fail),self.assertRaises(RuntimeError):self.controller.apply()
  self.assert_original()
 def test_selection_metadata_failure_restores_all_eight(self):
  self.controller.select('Eight',COMPONENTS)
  with patch.object(self.controller,'_save_selection',side_effect=PermissionError('selection denied')),self.assertRaises(PermissionError):self.controller.apply()
  self.assert_original()
 def test_color_unique_replace_failure_leaves_no_temp(self):
  self.controller.select('Eight',COMPONENTS);real=Path.replace
  def replace(path,target):
   if target==self.providers['colors'].path:raise PermissionError('replace denied')
   return real(path,target)
  with patch.object(Path,'replace',replace),self.assertRaises(PermissionError):self.controller.apply()
  self.assert_original()
 def test_color_fdopen_failure_leaves_no_fd_or_temp(self):
  self.controller.select('Eight',COMPONENTS);before=set(os.listdir('/proc/self/fd'))
  with patch('win95lx.control_panel.theme_appearance.os.fdopen',side_effect=OSError(errno.EMFILE,'fdopen failed')),self.assertRaises(OSError):self.controller.apply()
  self.assertEqual(set(os.listdir('/proc/self/fd')),before);self.assert_original()
 def test_predictable_tmp_symlink_never_followed(self):
  victim=self.root/'unrelated';victim.write_bytes(b'preserve');(self.root/'colors.json.tmp').symlink_to(victim);self.controller.select('Eight',COMPONENTS);self.controller.apply();self.assertEqual(victim.read_bytes(),b'preserve');self.assertTrue((self.root/'colors.json.tmp').is_symlink())
if __name__=='__main__':unittest.main(verbosity=2)

"""Failed recovery must not conceal the apply error or skip session recovery."""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from win95lx.control_panel.preferences import PreferenceController

@dataclass(frozen=True)
class Value:
    enabled: bool=False
    def validate(self): return self

class Backend:
    def __init__(self): self.failure=OSError('apply failed'); self.restore_calls=[]
    def preferences(self): return Value()
    def snapshot(self): return 'before'
    def apply(self,value): raise self.failure
    def restore(self,state): self.restore_calls.append(state); raise RuntimeError('backend restore failed')

class Recovery(unittest.TestCase):
    def test_failed_backend_restore_still_attempts_session_restore(self):
        with TemporaryDirectory() as d:
            backend=Backend(); calls=[]
            controller=PreferenceController(Path(d)/'prefs.json',backend,Value,calls.append)
            controller.pending=Value(True)
            with self.assertRaises(Exception): controller.apply()
            self.assertEqual(calls,[Value()])
            self.assertEqual(backend.restore_calls,['before'])
            self.assertEqual(controller.applied,Value())
            self.assertFalse(controller.path.exists())

    def test_recovery_errors_do_not_replace_original_apply_failure(self):
        with TemporaryDirectory() as d:
            backend=Backend()
            def restore_session(_value): raise ValueError('session restore failed')
            controller=PreferenceController(Path(d)/'prefs.json',backend,Value,restore_session)
            with self.assertRaises(OSError) as error: controller.apply()
            self.assertIs(error.exception,backend.failure)
            self.assertIsInstance(error.exception.__cause__,ExceptionGroup)
            self.assertEqual(len(error.exception.__cause__.exceptions),2)

class SaveIsolation(unittest.TestCase):
    def test_save_does_not_follow_a_stale_temp_symlink(self):
        from win95lx.control_panel.preferences import save_preferences
        with TemporaryDirectory() as d:
            root=Path(d);path=root/'prefs.json';document=root/'document.txt'
            document.write_text('keep this document')
            stale=path.with_suffix('.tmp');stale.symlink_to(document)
            save_preferences(Value(True),path)
            self.assertEqual(document.read_text(),'keep this document')
            self.assertTrue(stale.is_symlink())
            self.assertFalse(path.is_symlink())
            self.assertIn('true',path.read_text())

    def test_failed_replace_cleans_only_its_owned_temp_file(self):
        from unittest.mock import patch
        from win95lx.control_panel.preferences import save_preferences
        with TemporaryDirectory() as d:
            root=Path(d);path=root/'prefs.json';path.write_text('previous')
            stale=path.with_suffix('.tmp');stale.write_text('unrelated pending save')
            with patch.object(Path,'replace',side_effect=OSError('disk unavailable')):
                with self.assertRaises(OSError):save_preferences(Value(True),path)
            self.assertEqual(path.read_text(),'previous')
            self.assertEqual(stale.read_text(),'unrelated pending save')
            self.assertFalse(list(root.glob('prefs.json.*.tmp')))

    def test_overlapping_saves_use_separate_temporary_files(self):
        import json
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from unittest.mock import patch
        from win95lx.control_panel.preferences import save_preferences
        with TemporaryDirectory() as d:
            path=Path(d)/'prefs.json';ready=Barrier(2);original=Path.replace
            def replace(temporary,target):
                ready.wait(timeout=3)
                return original(temporary,target)
            with patch.object(Path,'replace',replace),ThreadPoolExecutor(max_workers=2) as pool:
                futures=[pool.submit(save_preferences,Value(flag),path) for flag in (True,False)]
                for future in futures:future.result(timeout=5)
            self.assertIn(json.loads(path.read_text())['enabled'],(True,False))
            self.assertFalse(list(Path(d).glob('*.tmp')))

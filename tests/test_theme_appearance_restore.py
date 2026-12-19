"""Theme rollback must restore values and bytes even if a consumer cannot redraw."""
import json,sys,tempfile,unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.theme_appearance import Appearance,AppearanceProvider,DEFAULTS

class RestoreTests(unittest.TestCase):
    def exercise(self,component,existing):
        with tempfile.TemporaryDirectory()as directory:
            runtime=Appearance();runtime.font_resolver=lambda *_:object()
            path=Path(directory)/('theme-'+component+'.json')
            original=(json.dumps(DEFAULTS[component],indent=2)+'\n\n').encode()
            if existing:path.write_bytes(original)
            provider=AppearanceProvider(component,path,runtime);before=provider.snapshot()
            candidate=deepcopy(DEFAULTS[component])
            if component=='fonts':candidate['caption']['family']='Test face'
            else:candidate['caption_height']=24
            provider.apply(candidate)
            observed=[]
            def broken():
                observed.append(('broken',deepcopy(runtime.values[component])))
                raise RuntimeError('fixture redraw failure')
            def healthy():observed.append(('healthy',deepcopy(runtime.values[component])))
            runtime.listeners[:]=[broken,healthy]
            with self.assertRaises(RuntimeError):provider.restore(before)
            self.assertEqual(runtime.values[component],before[0])
            self.assertEqual(path.read_bytes()if path.exists()else None,original if existing else None)
            self.assertEqual(observed,[('broken',before[0]),('healthy',before[0])])
            # Failure is recoverable: a subsequent edit and clean restore works.
            runtime.listeners.remove(broken);provider.apply(candidate);provider.restore(before)
            self.assertEqual(runtime.values[component],before[0])
            self.assertEqual(path.read_bytes()if path.exists()else None,original if existing else None)
    def test_fonts_existing_file(self):self.exercise('fonts',True)
    def test_fonts_initially_absent_file(self):self.exercise('fonts',False)
    def test_metrics_existing_file(self):self.exercise('metrics',True)
    def test_metrics_initially_absent_file(self):self.exercise('metrics',False)

    def test_restoration_does_not_require_resolving_old_fonts_again(self):
        with tempfile.TemporaryDirectory()as directory:
            runtime=Appearance();runtime.font_resolver=lambda *_:object()
            path=Path(directory)/'fonts.json';provider=AppearanceProvider('fonts',path,runtime)
            old=deepcopy(DEFAULTS['fonts']);old['caption']['family']='Old installed face'
            provider.apply(old);snapshot=provider.snapshot();provider.apply(DEFAULTS['fonts'])
            runtime.font_resolver=lambda *_:(_ for _ in()).throw(ValueError('font service unavailable'))
            provider.restore(snapshot)
            self.assertEqual(runtime.values['fonts'],old)
            self.assertEqual(path.read_bytes(),snapshot[1])

    def test_persistence_recovery_failure_still_restores_live_values_and_notifies(self):
        with tempfile.TemporaryDirectory()as directory:
            runtime=Appearance();path=Path(directory)/'metrics.json';provider=AppearanceProvider('metrics',path,runtime)
            path.write_text(json.dumps(DEFAULTS['metrics']));snapshot=provider.snapshot()
            provider.apply(dict(DEFAULTS['metrics'],caption_height=24));seen=[]
            runtime.listeners.append(lambda:seen.append(runtime.values['metrics']['caption_height']))
            with patch('win95lx.control_panel.theme_appearance._replace_appearance_bytes',side_effect=OSError('disk unavailable')):
                with self.assertRaisesRegex(OSError,'disk unavailable'):provider.restore(snapshot)
            self.assertEqual(runtime.values['metrics'],snapshot[0]);self.assertEqual(seen,[18])
            provider.restore(snapshot);self.assertEqual(path.read_bytes(),snapshot[1])

    def test_unchanged_live_state_restores_bytes_without_redraw(self):
        with tempfile.TemporaryDirectory()as directory:
            runtime=Appearance();path=Path(directory)/'metrics.json';provider=AppearanceProvider('metrics',path,runtime)
            snapshot=provider.snapshot();path.write_text('stale bytes')
            runtime.listeners.append(lambda:self.fail('unchanged live values require no redraw'))
            provider.restore(snapshot);self.assertFalse(path.exists())

if __name__=='__main__':unittest.main()

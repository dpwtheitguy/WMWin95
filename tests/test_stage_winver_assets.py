import importlib.util
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('stage_winver_assets', ROOT/'tools/stage_winver_assets.py')
stage = importlib.util.module_from_spec(spec); spec.loader.exec_module(stage)


class WinverAssetTests(unittest.TestCase):
    def test_changed_source_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'identity changed'): stage.decode(b'not the qualified source')

    def test_setup_cache_declares_original_input_and_consumer(self):
        row = json.loads((ROOT/'config/asset-stage-dependencies.json').read_text())['stages']['stage_winver_assets']
        self.assertEqual(row['private_inputs'], ['private/cabsets/windows95/winver.exe'])
        self.assertIn('src/win95lx/apps/winver.py', row['conservative_code_closure'])
        self.assertIn("jobs.append(('stage_winver_assets','stage'))", (ROOT/'tools/prepare_assets.py').read_text())

    def test_original_planes_and_reproducible_outputs(self):
        private = Path(os.environ.get('WIN95LX_PRIVATE_ROOT', str(ROOT/'private')))
        source = private/'cabsets/windows95/winver.exe'
        if not source.is_file(): self.skipTest('Authorized local original WINVER.EXE is not available')
        with TemporaryDirectory() as folder:
            root = Path(folder); target = root/'private/cabsets/windows95/winver.exe'
            target.parent.mkdir(parents=True); target.write_bytes(source.read_bytes())
            a = root/'private/a'; b = root/'private/b'
            records_a = stage.stage(a, project_root=root); records_b = stage.stage(b, project_root=root)
            self.assertEqual(records_a, records_b)
            self.assertEqual({p.name:p.read_bytes()for p in a.iterdir()}, {p.name:p.read_bytes()for p in b.iterdir()})
            dib, pixels = stage.decode(source.read_bytes())
            self.assertEqual((a/'winver-icon-32.dib').read_bytes(), dib)
            self.assertEqual(len(pixels), 1024)
            self.assertTrue(all(pixel[:3] == (0,0,0) for pixel in pixels if not pixel[3]))
            self.assertEqual({row['output'] for row in records_a}, {'winver-icon-32.png','winver-icon-32.dib','winver-icon-provenance.json'})

    def test_public_output_is_rejected(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            with self.assertRaisesRegex(ValueError, 'private'):
                stage.stage(root/'public', project_root=root)


if __name__ == '__main__': unittest.main()

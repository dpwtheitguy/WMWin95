from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import stage_start_flag_mask as flag
from asset_cache import StageCache


class FlagCoverage(unittest.TestCase):
    def test_fixed_ink_and_system_face(self):
        frames = [[1, i] * 128 for i in (1, 2, 3)]
        self.assertEqual(flag.coverage([1] * 256, frames, [1, 2, 3]), [True, False] * 128)

    def test_mixed_ink_rejected(self):
        with self.assertRaises(ValueError):
            flag.coverage([1] * 256, [[i] * 256 for i in (1, 7, 3)], [1, 2, 3])

    def test_duplicate_observations_rejected(self):
        with self.assertRaises(ValueError):
            flag.coverage([1] * 256, [[1] * 256] * 3, [1, 2, 2])

    def test_dependencies(self):
        self.assertEqual(self.spec()['upstream_outputs'], ['start-flag.png'])
        self.assertEqual(len(self.spec()['private_inputs']), 4)
        recipe = (ROOT / 'tools/prepare_assets.py').read_text()
        self.assertIn("('prepare_base_assets','stage'),('stage_start_flag_mask','stage')", recipe)

    def spec(self):
        return json.loads((ROOT / 'config/asset-stage-dependencies.json').read_bytes())['stages']['stage_start_flag_mask']

    def test_rejects_wrong_art(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / 'source'
            p.write_bytes(b'bad')
            with self.assertRaises(ValueError):
                flag.verified(p, flag.MASK)

    @unittest.skipUnless((ROOT / flag.EVIDENCE / 'mask-provenance.json').exists(), 'Private Windows calibration required')
    def test_rebuild_and_cache(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / 'output'
            out.mkdir()
            source = out / 'start-flag.png'
            shutil.copyfile(ROOT / 'private/shell-assets/start-flag.png', source)
            cache = StageCache(out, Path(tmp) / 'cache')
            deps = [ROOT / p for p in self.spec()['private_inputs'] + self.spec()['conservative_code_closure']]
            def run():
                return cache.run('stage_start_flag_mask', lambda: flag.stage(out), dependencies=deps, upstream=[source])
            records = run()
            self.assertEqual(len(records), 2)
            for r in records:
                flag.verified(out / r['output'], r['sha256'])
                (out / r['output']).unlink()
            self.assertEqual(run(), records)
            self.assertEqual(cache.report[-1]['status'], 'hit')
            for r in records:
                flag.verified(out / r['output'], r['sha256'])
            source.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                run()


if __name__ == '__main__':
    unittest.main()

"""Private cursor recipe identity, independent cache recovery and failure boundaries."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import os
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tools')]
import prepare_assets
import stage_header_cursor as stage
from asset_cache import StageCache


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class HeaderCursorStageTests(unittest.TestCase):
    def test_declared_producer_and_consumer(self):
        spec = json.loads((ROOT / 'config/asset-stage-dependencies.json').read_text())
        job = spec['stages']['stage_header_cursor']
        self.assertEqual(job['private_inputs'], [str(stage.SOURCE)])
        self.assertEqual(job['upstream_outputs'], [])
        self.assertEqual({ROOT / n for n in job['conservative_code_closure']},
                         set(prepare_assets.code_dependencies('stage_header_cursor')))
        setup = (ROOT / 'tools/prepare_assets.py').read_text()
        self.assertEqual(setup.count("('stage_header_cursor','stage')"), 1)
        installer = json.loads((ROOT / 'config/installer-dependencies.json').read_text())
        entry, = [e for e in installer['private_assets'] if e['kind'] == 'theme-header-divider-cursors']
        self.assertEqual(entry['source_sha256'], stage.DLL)
        self.assertEqual(entry['producer_sha256'], digest(Path(stage.__file__)))
        self.assertEqual(entry['outputs'], {r[0]: r[-1] for r in stage.CURSORS})
        self.assertEqual(entry['private_inputs'], job['private_inputs'])

    def test_wrong_library_preserves_destination(self):
        with TemporaryDirectory() as tmp, patch.object(stage, 'ROOT', Path(tmp)):
            source = stage.ROOT / stage.SOURCE
            source.parent.mkdir(parents=True)
            source.write_bytes(b'wrong original')
            out = stage.ROOT / 'private/test'
            out.mkdir()
            (out / 'existing').write_bytes(b'keep')
            with self.assertRaisesRegex(ValueError, 'common controls library'):
                stage.stage(out)
            self.assertEqual(list(out.iterdir()), [out / 'existing'])
            with self.assertRaisesRegex(ValueError, 'private/'):
                stage.stage(stage.ROOT / 'public')

    def test_resource_identity_language_and_uniqueness(self):
        record = (1, 4, 1033, b'synthetic', 'PE')
        valid = sha256(record[3]).hexdigest()
        self.assertEqual(stage.resource([record], 1, 4, valid), record[3])
        for rows, code in [([], valid), ([record, record], valid), ([record], 'wrong'),
                           ([(1, 4, 1031, b'synthetic', 'PE')], valid)]:
            with self.assertRaises(ValueError):
                stage.resource(rows, 1, 4, code)

    @unittest.skipUnless((ROOT / stage.SOURCE).is_file(), 'Original private COMCTL32 required')
    def test_originals_and_cache_recovery(self):
        with TemporaryDirectory() as tmp, patch.object(stage, 'ROOT', Path(tmp)):
            source = stage.ROOT / stage.SOURCE
            source.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / stage.SOURCE, source)
            out = stage.ROOT / 'private/assets'
            cache = StageCache(out, stage.ROOT / 'private/cache')
            deps = [source, *prepare_assets.code_dependencies('stage_header_cursor')]

            def run():
                return cache.run('stage_header_cursor', lambda: stage.stage(out), dependencies=deps)

            records = run()
            self.assertEqual([(x['group_id'], x['member']) for x in records], [(106, 4), (107, 5)])
            self.assertEqual(cache.report[-1]['status'], 'miss')
            self.assertEqual(run(), records)
            self.assertEqual(cache.report[-1]['status'], 'hit')
            (out / records[0]['output']).unlink()
            (out / records[1]['output']).write_bytes(b'corrupt')
            self.assertEqual(run(), records)
            self.assertEqual(cache.report[-1]['restored'], 2)
            for row in records:
                file = out / row['output']
                self.assertEqual(digest(file), row['sha256'])
                self.assertEqual(file.stat().st_mode & 0o777, 0o644)
                self.assertEqual(row['hotspot'], [9, 9])
            previous = source.stat()
            data = source.read_bytes()
            source.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            os.utime(source, ns=(previous.st_atime_ns, previous.st_mtime_ns))
            with self.assertRaisesRegex(ValueError, 'common controls library'):
                run()
            self.assertTrue(all(digest(out / r['output']) == r['sha256'] for r in records))

    @unittest.skipUnless((ROOT / stage.SOURCE).is_file(), 'Original private COMCTL32 required')
    def test_bad_second_conversion_leaves_both_prior_files(self):
        with TemporaryDirectory() as tmp, patch.object(stage, 'ROOT', Path(tmp)):
            source = stage.ROOT / stage.SOURCE
            source.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / stage.SOURCE, source)
            out = stage.ROOT / 'private/assets'
            out.mkdir()
            for name, *_ in stage.CURSORS:
                (out / name).write_bytes(b'prior')
            regular, reopen = stage.CURSORS
            invalid = (*reopen[:-1], regular[-1])
            with patch.object(stage, 'CURSORS', (regular, invalid)):
                with self.assertRaisesRegex(ValueError, 'conversion differs'):
                    stage.stage(out)
            self.assertEqual({f.name: f.read_bytes() for f in out.iterdir()},
                             {r[0]: b'prior' for r in stage.CURSORS})

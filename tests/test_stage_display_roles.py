"""Display setup contract and synthetic corruption tests, without licensed art."""
from hashlib import sha256
import json
import os
import shutil
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import prepare_assets
import stage_display_roles as stage
from asset_cache import StageCache


def digest(data):
    return sha256(data).hexdigest()


def document(path):
    return json.loads(path.read_bytes())


class SetupContract(unittest.TestCase):
    def test_one_producer_all_dependencies_declared(self):
        deps = document(ROOT / 'config/asset-stage-dependencies.json')['stages']['stage_display_roles']
        deps_code = {ROOT / p for p in deps['conservative_code_closure']}
        self.assertEqual(deps_code, set(prepare_assets.code_dependencies('stage_display_roles')))
        job = (ROOT / 'tools/prepare_assets.py').read_text()
        self.assertEqual(job.count("('stage_display_roles','stage')"), 1)
        self.assertGreater(job.index("('stage_display_roles','stage')"), job.index("'stage_screen_saver_ui'"))
        assets = document(ROOT / 'config/installer-dependencies.json')['private_assets']
        entry, = [e for e in assets if e['kind'] == 'display-role-planes']
        self.assertEqual(entry['producer_sha256'], digest(Path(stage.__file__).read_bytes()))
        self.assertEqual(entry['receipt_sha256'], stage.RECEIPT_SHA)
        self.assertEqual(entry['outputs'][stage.INDEX], stage.INDEX_SHA)
        self.assertEqual(len(entry['outputs']), 9)
        self.assertEqual(entry['private_inputs'], deps['private_inputs'])
        self.assertEqual(deps['private_inputs'], [str(stage.PACKET / stage.RECEIPT)] +
                         [str(stage.PACKET / 'assets' / name) for name in entry['outputs']])
        self.assertEqual(deps['upstream_outputs'], [p for frames in stage.FRAMES.values() for p in frames])
        self.assertEqual(set(deps['upstream_outputs']), set(entry['upstream_sha256']))

    @unittest.skipUnless((ROOT / stage.PACKET / stage.RECEIPT).is_file(), 'Private Display packet required')
    def test_authorized_inputs_and_installer_pins(self):
        assets = document(ROOT / 'config/installer-dependencies.json')['private_assets']
        entry, = [e for e in assets if e['kind'] == 'display-role-planes']
        with TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / 'private/output'
            out.mkdir(parents=True)
            for name in entry['private_inputs']:
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, root / name)
            for name, pin in entry['upstream_sha256'].items():
                shutil.copyfile(ROOT / stage.PACKET / 'assets' / name, out / name)
                self.assertEqual(digest((out / name).read_bytes()), pin)
            rows = stage.stage(out, root=root)
            self.assertEqual({r['output']: r['sha256'] for r in rows}, entry['outputs'])
            for name, pin in entry['outputs'].items():
                self.assertEqual(digest((out / name).read_bytes()), pin)
                self.assertEqual((out / name).stat().st_mode & 0o777, 0o644)

    def test_plane_lengths_roles_and_trailing_data(self):
        raw = bytes([254]) * (404 * 448)
        stream = zlib.compress(raw)
        stage._plane(stream)
        for blob in (zlib.compress(raw[:-1]), zlib.compress(raw+b'x'), zlib.compress(b'\xff'+raw[1:]),
                     stream+b'garbage', stream[:-1], stream+stream):
            with self.subTest(length=len(blob)), self.assertRaises(ValueError):
                stage._plane(blob)


class SyntheticDisplayStage(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.packet = self.root / stage.PACKET
        self.assets = self.packet / 'assets'
        self.assets.mkdir(parents=True)
        self.out = self.root / 'private/output'
        self.out.mkdir()
        self.inputs = []
        self.upstream = []
        self.items = {}
        for key, pngs in stage.FRAMES.items():
            rows = []
            self.items[key] = dict(dimensions=[404, 448], sources=rows)
            for i, png in enumerate(pngs):
                data = ('synthetic frame ' + png).encode()
                (self.out / png).write_bytes(data)
                self.upstream.append(self.out / png)
                row = dict(source_png=png, source_png_sha256=digest(data), surface_sha256=digest(data))
                for prefix in ('', 'preview_'):
                    name = f'{key}-{i}-{prefix}roles.zlib'
                    blob = zlib.compress(bytes([len(self.inputs)]) * (404 * 448))
                    (self.assets / name).write_bytes(blob)
                    self.inputs.append(self.assets / name)
                    row[prefix+'path'] = name
                    row[prefix+'sha256'] = digest(blob)
                rows.append(row)
        self.index = self.assets / stage.INDEX
        self.index.write_text(json.dumps(dict(items=self.items, validated_sources=True)))
        self.inputs.append(self.index)
        self.receipt = self.packet / stage.RECEIPT
        self.receipt.write_text(json.dumps(dict(runtime_files=[p.name for p in self.inputs],
                                                source_fingerprints=self.items)))
        for key, file in (('INDEX_SHA', self.index), ('RECEIPT_SHA', self.receipt)):
            replacement = patch.object(stage, key, digest(file.read_bytes()))
            replacement.start()
            self.addCleanup(replacement.stop)
        self.cache = StageCache(self.out, self.root / 'private/cache')

    def run_stage(self):
        return self.cache.run('stage_display_roles', lambda: stage.stage(self.out, root=self.root),
                              dependencies=[self.receipt, *self.inputs], upstream=self.upstream)

    def test_cold_warm_and_restore(self):
        rows = self.run_stage()
        self.assertEqual([r['output'] for r in rows], [p.name for p in self.inputs])
        self.assertEqual(rows, self.run_stage())
        (self.out / stage.INDEX).unlink()
        (self.out / self.inputs[0].name).write_bytes(b'damaged')
        self.assertEqual(rows, self.run_stage())
        self.assertEqual([r['status'] for r in self.cache.report], ['miss', 'hit', 'hit'])
        self.assertEqual(self.cache.report[-1]['restored'], 2)
        for src in self.inputs:
            target = self.out / src.name
            self.assertEqual(src.read_bytes(), target.read_bytes())
            self.assertEqual(target.stat().st_mode & 0o777, 0o644)

    def test_same_mtime_tamper_rejected_for_every_input(self):
        self.run_stage()
        for src in [self.receipt, *self.inputs, *self.upstream]:
            with self.subTest(file=src.name):
                before = src.stat()
                data = src.read_bytes()
                src.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
                os.utime(src, ns=(before.st_atime_ns, before.st_mtime_ns))
                with self.assertRaisesRegex(ValueError, 'Unexpected Display input'):
                    self.run_stage()
                src.write_bytes(data)
                self.assertTrue(all((self.out / p.name).read_bytes() == p.read_bytes() for p in self.inputs))

    def test_last_plane_missing_keeps_all_previous_outputs(self):
        for p in self.inputs:
            (self.out / p.name).write_bytes(b'previous')
        self.inputs[-2].unlink()
        with self.assertRaisesRegex(ValueError, 'Missing or linked'):
            stage.stage(self.out, root=self.root)
        self.assertTrue(all((self.out / p.name).read_bytes() == b'previous' for p in self.inputs))

    def test_stale_receipt_cannot_redirect_a_plane(self):
        receipt = document(self.receipt)
        receipt['source_fingerprints']['saver']['sources'][0]['path'] = '../other'
        self.receipt.write_text(json.dumps(receipt))
        with patch.object(stage, 'RECEIPT_SHA', digest(self.receipt.read_bytes())):
            with self.assertRaisesRegex(ValueError, 'Inconsistent'):
                stage.stage(self.out, root=self.root)
        self.assertEqual(set(self.out.iterdir()), set(self.upstream))

    def test_links_public_and_overlapping_locations_rejected(self):
        for output in (self.root / 'public', self.packet, self.packet.parent, self.assets):
            with self.subTest(output=output), self.assertRaises(ValueError):
                stage.stage(output, root=self.root)
        destination = self.out / stage.INDEX
        destination.symlink_to(self.index)
        with self.assertRaisesRegex(ValueError, 'Unsafe Display output'):
            stage.stage(self.out, root=self.root)
        self.assertEqual(set(self.out.iterdir()), {*self.upstream, destination})
        destination.unlink()
        linked = self.inputs[-2]
        saved = linked.with_suffix('.save')
        linked.rename(saved)
        linked.symlink_to(saved)
        with self.assertRaisesRegex(ValueError, 'Missing or linked'):
            stage.stage(self.out, root=self.root)


if __name__ == '__main__':
    unittest.main()

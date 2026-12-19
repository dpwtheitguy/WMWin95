import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from candidate_scope import inventory
from check_asset_bundle import validate_bundle


class AssetBundleTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.root = Path(self.work.name)
        (self.root / 'icon.bin').write_bytes(b'art')
        self.doc = {'schema': 2, 'inventory_excludes': ['manifest.json'], 'records': 1,
                    'input_groups': {'icons': {'inputs': {'original': 'source-digest'}}},
                    'setup_code_sha256': {'producer.py': 'producer-digest'},
                    'assets': [{'output': 'icon.bin', 'source': 'input_groups/icons',
                                'owner': 'icons', 'type': 'ICON',
                                'sha256': hashlib.sha256(b'art').hexdigest()}]}

    def check(self):
        (self.root / 'manifest.json').write_text(json.dumps(self.doc))
        return validate_bundle(self.root, inventory(self.root))

    def test_complete_inventory(self):
        self.assertEqual(self.check()['assets'], 1)

    def test_added_output_requires_record_count_update(self):
        (self.root / 'other.bin').write_bytes(b'art')
        self.doc['assets'].append(dict(self.doc['assets'][0], output='other.bin'))
        with self.assertRaisesRegex(ValueError, 'record count'):
            self.check()

    def test_duplicate_cannot_replace_missing_member(self):
        (self.root / 'other.bin').write_bytes(b'art')
        self.doc['assets'] *= 2
        self.doc['records'] = 2
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.check()

    def test_unbound_owner(self):
        self.doc['assets'][0]['owner'] = 'not-staged'
        with self.assertRaisesRegex(ValueError, 'binding'):
            self.check()

    def test_unlisted_extra_member(self):
        (self.root / 'unlisted.bin').write_bytes(b'art')
        with self.assertRaisesRegex(ValueError, 'coverage'):
            self.check()

    def test_wrong_content_digest(self):
        (self.root / 'icon.bin').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'digest'):
            self.check()

    def test_manifest_cannot_list_itself(self):
        self.doc['assets'][0]['output'] = 'manifest.json'
        with self.assertRaisesRegex(ValueError, 'Unsafe'):
            self.check()

    def test_unsafe_names(self):
        for name in ('../icon.bin', '/icon.bin', './icon.bin', 'a//b', ''):
            with self.subTest(name=name):
                self.doc['assets'][0]['output'] = name
                with self.assertRaises(ValueError):
                    self.check()

    def test_inventory_mode_change(self):
        self.check()
        before = inventory(self.root)
        (self.root / 'icon.bin').chmod(0o755)
        with self.assertRaisesRegex(ValueError, 'external inventory'):
            validate_bundle(self.root, before)

    def test_producer_inventory_required(self):
        self.doc['setup_code_sha256'] = {}
        with self.assertRaisesRegex(ValueError, 'producer'):
            self.check()

    def test_source_cache_exclusion_is_not_an_asset_exception(self):
        for name in ('old.pyc', '__pycache__/old.pyc'):
            with self.subTest(name=name):
                path = self.root / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b'cached')
                with self.assertRaisesRegex(ValueError, 'cache or link'):
                    self.check()
                path.unlink()
                if path.parent != self.root:
                    path.parent.rmdir()

    def test_cache_directory_cannot_hide_a_symlink(self):
        cache = self.root / '__pycache__'
        cache.mkdir()
        (cache / 'link').symlink_to(self.root / 'icon.bin')
        with self.assertRaisesRegex(ValueError, 'cache or link'):
            self.check()

    def test_missing_member(self):
        (self.root / 'icon.bin').unlink()
        with self.assertRaisesRegex(ValueError, 'digest'):
            self.check()


if __name__ == '__main__':
    unittest.main()

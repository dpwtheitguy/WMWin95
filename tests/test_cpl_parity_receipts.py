"""Never accept cached control evidence for a different tested source."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    'cpl_parity_checks', Path(__file__).resolve().parents[1] / 'dev/check_cpl_parity.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class SourceReceipts(unittest.TestCase):
    def setUp(self):
        self.before = {'win95lx/apps/keyboard.py': {'sha256': 'current', 'mode': 420},
                       'win95lx/apps/regional.py': {'sha256': 'regional', 'mode': 420}}

    def test_stale_keyboard_implementation_is_rejected(self):
        with self.assertRaises(RuntimeError):
            checks.verify_source_receipt('keyboard_driver_info', Path('unused'),
                                         {'keyboard_sha256': 'stale'}, self.before)

    def test_foreign_regional_module_is_rejected(self):
        for modules in ({}, {'other/module.py': {'sha256': 'regional', 'mode': 420}},
                        {'win95lx/apps/regional.py': {'sha256': 'stale', 'mode': 420}}):
            with self.subTest(modules=modules), self.assertRaises(RuntimeError):
                checks.verify_source_receipt('regional_pages', Path('unused'),
                                             {'modules': modules}, self.before)

    def test_full_tabstrip_source_identity_is_required(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / 'receipt.json'
            sidecar = Path(str(destination) + '.source.json')
            sidecar.write_text(json.dumps(self.before))
            checks.verify_source_receipt('keyboard_tabstrip', destination, {}, self.before)
            sidecar.write_text(json.dumps({'win95lx/apps/keyboard.py': self.before['win95lx/apps/keyboard.py']}))
            with self.assertRaises(RuntimeError):
                checks.verify_source_receipt('keyboard_tabstrip', destination, {}, self.before)

    def test_matching_loaded_modules_are_accepted(self):
        checks.verify_source_receipt('keyboard_driver_info', Path('unused'),
                                     {'keyboard_sha256': 'current'}, self.before)
        checks.verify_source_receipt('regional_pages', Path('unused'),
                                     {'modules': {'win95lx/apps/regional.py': self.before['win95lx/apps/regional.py']}},
                                     self.before)

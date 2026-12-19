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

    def test_navigation_requires_current_full_inventory_and_loaded_modules(self):
        expected = {
            **self.before,
            'win95lx/control_panel/regional_preferences.py': {'sha256': 'prefs', 'mode': 420},
            'win95lx/shell/text_entry.py': {'sha256': 'edit', 'mode': 420},
        }
        modules = {key: value for key, value in expected.items()
                   if key != 'win95lx/apps/keyboard.py'}
        proof = {'modules': modules, 'source_inventory': expected}
        checks.verify_source_receipt('regional_navigation', Path('unused'), proof, expected)
        for missing in modules:
            incomplete = {key: row for key, row in modules.items() if key != missing}
            with self.subTest(missing=missing), self.assertRaises(RuntimeError):
                checks.verify_source_receipt('regional_navigation', Path('unused'),
                                             {**proof, 'modules': incomplete}, expected)
        for inventory in (None, modules, {**expected, 'unexpected': {}}):
            with self.subTest(inventory=inventory), self.assertRaises(RuntimeError):
                checks.verify_source_receipt('regional_navigation', Path('unused'),
                                             {**proof, 'source_inventory': inventory}, expected)

    def test_non_regional_and_unknown_null_module_receipts_are_rejected(self):
        for modules in (None, ['win95lx/apps/regional.py'],
                        {'win95lx/apps/keyboard.py': self.before['win95lx/apps/keyboard.py']},
                        {**self.before, 'untracked.py': None}):
            with self.subTest(modules=modules), self.assertRaises(RuntimeError):
                checks.verify_source_receipt('regional_edit', Path('unused'),
                                             {'modules': modules}, self.before)

    def test_speed_requires_full_inventory_loaded_modules_and_pinned_references(self):
        import hashlib
        config = checks.ROOT / 'config/keyboard-speed-reference.json'
        spec = json.loads(config.read_text())
        profiles = spec['profiles']
        comparisons = [{'profile': profile, 'state': state, 'different_pixels': 0}
                       for profile, row in profiles.items() for state in row['states']]
        comparisons.extend({'profile': profile, 'state': label, 'different_pixels': 0}
                           for profile in profiles for label in spec['edit_states'] + spec['paste_states'])
        self.assertEqual(len(comparisons), 123)
        loaded = {'win95lx/apps/keyboard.py': self.before['win95lx/apps/keyboard.py'],
                  'win95lx/apps/property_sheet.py': {'sha256': 'sheet', 'mode': 420},
                  'win95lx/control_panel/keyboard_preferences.py': {'sha256': 'prefs', 'mode': 420},
                  'win95lx/shell/text_entry.py': {'sha256': 'edit', 'mode': 420}}
        before = {**self.before, **loaded}
        proof = dict(modules=loaded, comparisons=comparisons, external_copy='abc def',
                     clipboard_transports=['UTF8_STRING', 'STRING', 'COMPOUND_TEXT',
                                           'text/plain;charset=utf-8', 'invalid UTF8_STRING'],
                     pastes=[{'label': label} for label in spec['paste_states']],
                     edit_states=[{'label': label} for label in spec['edit_states']],
                     late_pastes=['typing', 'same-edit-click', 'away-and-back', 'focus-out',
                                  'empty-reply', 'superseded', 'duplicate-reply', 'destroyed'],
                     config_sha256=hashlib.sha256(config.read_bytes()).hexdigest())
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / 'receipt.json'
            sidecar = Path(str(destination) + '.source.json')
            sidecar.write_text(json.dumps(before))

            def verify(value):
                checks.verify_source_receipt('keyboard_speed_keys', destination, value, before)

            verify(proof)
            for missing in loaded:
                with self.subTest(missing=missing), self.assertRaises(RuntimeError):
                    verify({**proof, 'modules': {k: v for k, v in loaded.items() if k != missing}})
            for invalid in (dict(config_sha256='stale'), dict(modules=None), dict(external_copy='old'),
                            dict(edit_states=[]), dict(pastes=[]), dict(clipboard_transports=[]), dict(late_pastes=[]),
                            dict(modules={**loaded, 'win95lx/apps/keyboard.py': {'sha256': 'old'}}),
                            dict(comparisons=comparisons[:-1]),
                            dict(comparisons=comparisons[1:] + [comparisons[-1]]),
                            dict(comparisons=[{**comparisons[0], 'different_pixels': 1}] + comparisons[1:])):
                with self.subTest(field=next(iter(invalid))), self.assertRaises(RuntimeError):
                    verify({**proof, **invalid})
            sidecar.write_text(json.dumps(loaded))
            with self.assertRaises(RuntimeError):
                verify(proof)

"""Optional viewer activation trusts component readback, not checkbox flags."""
import json
from pathlib import Path
import runpy
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import Mock, patch

from win95lx.control_panel.component_runtime import (
    CAPABILITY, OPTIONAL_MODULE, ComponentRuntime, ComponentUnavailable,
    MAX_MANIFEST_BYTES,
)


def state(status='installed', installed=True, payload_complete=True, generation='inventory-1', reason=''):
    return SimpleNamespace(status=status, installed=installed,
                           payload_complete=payload_complete,
                           generation=generation, reason=reason, records=())


def viewer_class(module=OPTIONAL_MODULE):
    def initialize(self, *args, **kwargs):
        self.args, self.kwargs = args, kwargs
    return type('EventViewer', (), {'__module__': module, '__init__': initialize})


class ComponentRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.viewer = viewer_class()
        self.reader = Mock(return_value=json.dumps(dict(CAPABILITY)).encode())
        self.importer = Mock(return_value=SimpleNamespace(EventViewer=self.viewer))
        self.runtime = ComponentRuntime(reader=self.reader, importer=self.importer)

    def activate(self, value=None):
        return self.runtime.refresh(value or state(), migration_complete=True)

    def test_builder_capability_contract_is_exact(self):
        builder = runpy.run_path(str(Path(__file__).resolve().parents[1]/'dev/build_diagnostics_deb.py'))
        self.assertEqual(dict(CAPABILITY), builder['CAPABILITY'])
        with self.assertRaises(TypeError):
            CAPABILITY['module'] = 'unreviewed.module'

    def test_public_manifest_validator_returns_fixed_allowlisted_metadata(self):
        from win95lx.control_panel.component_runtime import validate_manifest
        raw = json.dumps(dict(CAPABILITY)).encode()
        self.assertEqual(validate_manifest(raw, expected=dict(CAPABILITY)), dict(CAPABILITY))
        with self.assertRaises(ValueError):
            validate_manifest(raw, expected={**CAPABILITY, 'module': 'other.module'})

    def test_authoritative_component_state_dto_contract(self):
        from win95lx.control_panel.setup_components import ComponentState, State
        actual = ComponentState('full-inventory-sha', State.INSTALLED, (),
                                installed=True, payload_complete=True)
        result = self.activate(actual)
        self.assertTrue(result.available)
        self.assertEqual(result.generation, actual.generation)
        self.assertEqual(result.status, 'installed')
        absent = ComponentState('next-inventory-sha', State.ABSENT, (),
                                installed=False, payload_complete=False)
        self.assertIs(self.activate(absent).available, False)

    def test_construction_does_not_probe_or_import(self):
        self.assertIsNone(self.runtime.snapshot.available)
        self.assertTrue(self.runtime.snapshot.legacy_allowed)
        self.reader.assert_not_called()
        self.importer.assert_not_called()

    def test_missing_new_migration_state_preserves_legacy_route(self):
        snapshot = self.runtime.load(state('absent', False, False))
        self.assertTrue(snapshot.legacy_allowed)
        self.assertIs(snapshot.available, False)  # optional package is still absent
        with self.assertRaisesRegex(ComponentUnavailable, 'retain the existing legacy'):
            self.runtime.factory()
        self.reader.assert_not_called()
        self.importer.assert_not_called()

    def test_valid_payload_does_not_silently_complete_migration(self):
        snapshot = self.runtime.load(state())
        self.assertTrue(snapshot.available)
        self.assertTrue(snapshot.legacy_allowed)
        with self.assertRaises(ComponentUnavailable):
            self.runtime.factory()
        self.runtime.refresh(state(), migration_complete=True)
        self.assertIs(self.runtime.factory(), self.viewer)
        self.assertFalse(self.runtime.snapshot.legacy_allowed)

    def test_active_factory_is_only_allowlisted_optional_class(self):
        self.assertTrue(self.activate().available)
        self.importer.assert_called_once_with('win95lx_optional.diagnostics')
        self.assertIs(self.runtime.factory(), self.viewer)
        instance = self.runtime.create('shell', example=True)
        self.assertEqual(instance.args, ('shell',))
        self.assertEqual(instance.kwargs, {'example': True})

    def test_absent_partial_unknown_authoritative_states_never_import(self):
        cases = [state('absent', False, False), state('partial', True, False),
                 state('partial', False, True), state('unknown', None, None),
                 state('installed', False, False), state('installed', 1, True)]
        for value in cases:
            with self.subTest(value=value):
                result = self.activate(value)
                self.assertIs(result.available, False if value.status == 'absent' else None)
                with self.assertRaises(ComponentUnavailable):
                    self.runtime.factory()
        self.reader.assert_not_called()
        self.importer.assert_not_called()

    def test_missing_corrupt_and_oversized_manifest_fail_closed(self):
        for content in [FileNotFoundError('manifest missing'), b'{', b'\xff',
                        b'[]', b'x'*(MAX_MANIFEST_BYTES+1)]:
            with self.subTest(content=type(content).__name__):
                self.reader.side_effect = content if isinstance(content, Exception) else None
                self.reader.return_value = content
                result = self.activate()
                self.assertIsNone(result.available)
                self.assertEqual(result.status, 'partial')
                self.assertIn('could not be loaded', result.reason)
                with self.assertRaises(ComponentUnavailable):
                    self.runtime.factory()
        self.importer.assert_not_called()

    def test_manifest_schema_fields_and_targets_are_strict(self):
        wrong = []
        for key, value in [('abi', 2), ('abi', True), ('module', 'win95lx.apps.event_viewer'),
                           ('package', 'other-package'), ('component', 'other-component'),
                           ('programme', 'other-programme'), ('entry_point', 'other')]:
            data = dict(CAPABILITY);data[key] = value;wrong.append(json.dumps(data).encode())
        data = dict(CAPABILITY);del data['abi'];wrong.append(json.dumps(data).encode())
        data = dict(CAPABILITY);data['extra'] = 'ignored?';wrong.append(json.dumps(data).encode())
        wrong.append(b'{"abi":1,"abi":1}')
        for payload in wrong:
            with self.subTest(payload=payload):
                self.reader.return_value = payload
                self.assertIsNone(self.activate().available)
        self.importer.assert_not_called()

    def test_import_failure_and_core_class_alias_never_fall_back(self):
        self.importer.side_effect = ModuleNotFoundError('optional module missing')
        self.assertIsNone(self.activate().available)
        self.importer.side_effect = None
        for module in [SimpleNamespace(), SimpleNamespace(EventViewer=object()),
                       SimpleNamespace(EventViewer=viewer_class('win95lx.apps.event_viewer'))]:
            self.importer.return_value = module
            self.assertIsNone(self.activate().available)
            with self.assertRaises(ComponentUnavailable):self.runtime.create('shell')
        self.assertTrue(all(call.args == (OPTIONAL_MODULE,) for call in self.importer.call_args_list))

    def test_load_once_and_explicit_refresh_adopt_changed_state(self):
        first = self.runtime.load(state(), migration_complete=True)
        self.assertIs(self.runtime.load(state('absent', False, False)), first)
        self.reader.assert_called_once()
        self.importer.assert_called_once()
        result = self.runtime.refresh(state('absent', False, False, 'inventory-2'), migration_complete=True)
        self.assertFalse(result.available)
        self.assertEqual(result.generation, 'inventory-2')
        with self.assertRaises(ComponentUnavailable):self.runtime.factory()
        self.runtime.refresh(state(generation='inventory-3'), migration_complete=True)
        self.assertIs(self.runtime.factory(), self.viewer)
        self.assertEqual(self.reader.call_count, 2)
        self.assertEqual(self.importer.call_count, 2)

    def test_repeated_factory_and_launch_have_no_loader_io_or_package_calls(self):
        self.activate()
        reads, imports = self.reader.call_count, self.importer.call_count
        with patch('builtins.open', side_effect=AssertionError('click opened a file')), \
             patch.object(Path, 'open', side_effect=AssertionError('click probed a path')), \
             patch('subprocess.run', side_effect=AssertionError('click queried packages')), \
             patch('importlib.import_module', side_effect=AssertionError('click imported')):
            for _ in range(20):
                self.assertIs(self.runtime.factory(), self.viewer)
                self.assertIsInstance(self.runtime.create('shell'), self.viewer)
        self.assertEqual((self.reader.call_count, self.importer.call_count), (reads, imports))

    def test_failed_refresh_clears_previous_factory_instead_of_using_stale_code(self):
        self.activate()
        self.reader.side_effect = OSError('unreadable')
        self.assertIsNone(self.activate().available)
        with self.assertRaises(ComponentUnavailable):self.runtime.create('shell')

    def test_actual_manifest_file_is_only_read_at_refresh(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'diagnostics.json';path.write_text(json.dumps(dict(CAPABILITY)))
            runtime = ComponentRuntime(path, importer=self.importer)
            self.assertTrue(runtime.load(state(), migration_complete=True).available)
            path.unlink()
            self.assertIs(runtime.factory(), self.viewer)
            self.assertIsNone(runtime.refresh(state(), migration_complete=True).available)
            with self.assertRaises(ComponentUnavailable):runtime.factory()


if __name__ == '__main__':
    unittest.main()

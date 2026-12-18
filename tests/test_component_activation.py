"""Exercise the actual activation/runtime contract without GTK, dpkg or a live service."""
import json
from pathlib import Path
import stat
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.control_panel import component_activation as activation
from win95lx.control_panel.component_runtime import (
    CAPABILITY, OPTIONAL_MODULE, ComponentRuntime, ComponentUnavailable,
)
from win95lx.control_panel.setup_components import (
    ComponentState, PILOT, Record, SetupError, State,
)

RECEIPT = {'schema': 1, 'component': PILOT.component, 'adopted': True}


def installed(version='1.0'):
    records = (Record(PILOT.packages[0], version, 'installed'),)
    return ComponentState('generation-' + version, State.INSTALLED, records, '', True, True, records)


def absent():
    return ComponentState('generation-0', State.ABSENT, (), '', False, False)


class ComponentActivationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.receipt = Path(folder.name) / 'components-adopted.json'
        self.receipt.write_text(json.dumps(RECEIPT))
        self.receipt.chmod(0o644)
        self.shell = SimpleNamespace(accessory_windows={})
        self.inventory = Mock()
        self.inventory.read.return_value = installed()
        self.client = Mock()
        self.client.request.return_value = {'active': [], 'recovery_required': False}
        self.manifest = Mock(return_value=json.dumps(dict(CAPABILITY)).encode())
        self.viewer = type('EventViewer', (), {'__module__': OPTIONAL_MODULE,
                                              '__init__': lambda obj, shell: setattr(obj, 'owner', shell)})
        self.importer = Mock(return_value=SimpleNamespace(EventViewer=self.viewer))
        self.legacy = self.enterContext(patch.object(activation, '_legacy_viewer'))
        self.uid = 0
        original = Path.lstat

        def metadata(path):
            info = original(path)
            if path != self.receipt:
                return info
            return SimpleNamespace(st_mode=info.st_mode, st_size=info.st_size, st_uid=self.uid)

        self.enterContext(patch.object(Path, 'lstat', metadata))

    def activate(self):
        runtime = ComponentRuntime(reader=self.manifest, importer=self.importer)
        return activation.bootstrap(self.shell, receipt=self.receipt, inventory=self.inventory, runtime=runtime,
                                    package_client=self.client)

    def assert_blocked(self, active):
        self.assertTrue(active.reason)
        with self.assertRaises(ComponentUnavailable):
            active.create_viewer(self.shell)
        self.legacy.assert_not_called()

    def test_missing_receipt_preserves_legacy_and_blocks_unadopted_mutation(self):
        self.receipt.unlink()
        active = self.activate()
        self.assertEqual(active.reason, '')
        self.assertTrue(active.can_prepare_components(False))
        active.components_changed(installed())
        active.create_viewer(self.shell)
        self.legacy.assert_called_once_with(self.shell)
        self.client.request.assert_not_called()
        self.inventory.read.assert_not_called()
        self.manifest.assert_not_called()
        self.importer.assert_not_called()

    def test_damaged_untrusted_or_ambiguous_registration_cannot_reenable_core(self):
        for payload in ('{', 'null', '[]', 'x' * 4097,
                        '{"schema":0,"schema":1,"component":"components.diagnostics","adopted":true}',
                        *(json.dumps(dict(RECEIPT, **change)) for change in (
                            {'schema': True}, {'schema': 1.0}, {'component': 'other'},
                            {'adopted': 1}, {'adopted': False}, {'extra': True}))):
            with self.subTest(payload=payload[:80]):
                self.receipt.write_text(payload)
                active = self.activate()
                self.assert_blocked(active)
                self.assertTrue(active.can_prepare_components(True))
                active.components_changed(installed())
                self.assert_blocked(active)
        self.inventory.read.assert_not_called()
        self.importer.assert_not_called()
        self.client.request.assert_not_called()

    def test_wrong_owner_writable_and_symlink_receipts_fail_closed(self):
        self.uid = 1000
        self.assert_blocked(self.activate())
        self.uid = 0
        self.receipt.chmod(0o664)
        self.assert_blocked(self.activate())
        self.receipt.chmod(0o644)
        other = self.receipt.with_name('target')
        self.receipt.rename(other)
        self.receipt.symlink_to(other)
        self.assertTrue(stat.S_ISLNK(self.receipt.lstat().st_mode))
        self.assert_blocked(self.activate())
        other.unlink()
        self.assert_blocked(self.activate())
        self.inventory.read.assert_not_called()

    def test_missing_after_initial_stat_is_corruption_not_permission_to_use_core(self):
        with patch.object(activation, 'protected_json', side_effect=FileNotFoundError):
            self.assert_blocked(self.activate())

    def test_receipt_access_failure_blocks_launch_without_legacy_fallback(self):
        with patch.object(Path, 'lstat', side_effect=PermissionError):
            self.assert_blocked(self.activate())

    def test_boot_has_one_inventory_read_and_clicks_never_probe_installation(self):
        active = self.activate()
        self.inventory.read.assert_called_once_with(PILOT)
        self.manifest.assert_called_once()
        self.importer.assert_called_once_with(OPTIONAL_MODULE)
        with patch.object(Path, 'lstat', side_effect=AssertionError('stat in click')), \
             patch.object(Path, 'open', side_effect=AssertionError('read in click')), \
             patch('subprocess.run', side_effect=AssertionError('command in click')):
            for _ in range(32):
                self.assertEqual(active.reason, '')
                self.assertEqual(active.can_prepare_components(False), '')
                viewer = active.create_viewer(self.shell)
                self.assertIs(type(viewer), self.viewer)
                self.assertIs(viewer.owner, self.shell)
        self.inventory.read.assert_called_once_with(PILOT)
        self.manifest.assert_called_once()
        self.importer.assert_called_once_with(OPTIONAL_MODULE)
        self.legacy.assert_not_called()
        self.client.request.assert_called_once_with(op='status')

    def test_previous_shell_job_withholds_launch_until_explicit_readback(self):
        self.client.request.return_value['active'] = [
            dict(job='a' * 48, state='installing', message='Removing viewer', changed=False)]
        active = self.activate()
        self.assert_blocked(active)
        self.assertIn('Add/Remove Programs', active.reason)
        self.inventory.read.assert_not_called()
        self.importer.assert_not_called()
        active.components_changed(None)
        self.assert_blocked(active)
        active.components_changed(absent())
        self.assert_blocked(active)
        active.components_changed(installed())
        self.assertIsInstance(active.create_viewer(self.shell), self.viewer)
        self.client.request.assert_called_once_with(op='status')

    def test_startup_service_unavailable_requires_explicit_readback(self):
        self.client.request.side_effect = SetupError('Service unavailable.')
        active = self.activate()
        self.assert_blocked(active)
        self.assertIn('Add/Remove Programs', active.reason)
        self.inventory.read.assert_not_called()
        self.importer.assert_not_called()
        active.components_changed(installed())
        self.assertIsInstance(active.create_viewer(self.shell), self.viewer)
        self.client.request.assert_called_once_with(op='status')

    def test_malformed_startup_status_cannot_count_as_idle(self):
        for reply in (None, {}, {'active': False, 'recovery_required': False},
                      {'active': [], 'recovery_required': 0}):
            with self.subTest(reply=reply):
                self.client.request.return_value = reply
                self.assert_blocked(self.activate())
        self.inventory.read.assert_not_called()
        self.importer.assert_not_called()

    def test_idle_repair_state_keeps_verified_viewer_available_for_diagnostics(self):
        self.client.request.return_value['recovery_required'] = True
        active = self.activate()
        self.assertIsInstance(active.create_viewer(self.shell), self.viewer)
        self.client.request.assert_called_once_with(op='status')
        self.inventory.read.assert_called_once_with(PILOT)

    def test_adopted_absent_unknown_partial_and_lost_service_clear_cached_factory(self):
        active = self.activate()
        self.receipt.unlink()
        for state in (absent(), None, object(), ComponentState('partial', State.PARTIAL, (), 'Repair required'),
                      ComponentState('unknown', State.UNKNOWN, ()), ComponentState('invalid', State.INSTALLED, (), '', True, True),
                      ComponentState('bad row', State.INSTALLED, (object(),), '', True, True)):
            with self.subTest(state=state):
                active.components_changed(state)
                self.assert_blocked(active)
        self.inventory.read.assert_called_once_with(PILOT)
        self.importer.assert_called_once()

    def test_inventory_error_is_unknown_until_explicit_checked_readback(self):
        self.inventory.read.side_effect = SetupError('Unavailable')
        active = self.activate()
        self.assert_blocked(active)
        self.importer.assert_not_called()
        active.components_changed(installed())
        self.assertIsInstance(active.create_viewer(self.shell), self.viewer)
        self.inventory.read.assert_called_once_with(PILOT)

    def test_viewer_opened_while_confirming_blocks_removal_at_last_check(self):
        active = self.activate()
        self.assertEqual(active.can_prepare_components(False), '')
        self.shell.accessory_windows['eventvwr'] = active.create_viewer(self.shell)
        with self.assertRaisesRegex(ComponentUnavailable, 'Close Event Viewer'):
            active.prepare_component_change(False)
        self.assertEqual(active.reason, '')
        self.shell.accessory_windows.pop('eventvwr')
        active.prepare_component_change(False)
        self.assert_blocked(active)
        with self.assertRaises(ComponentUnavailable):
            active.prepare_component_change(True)
        active.components_changed(absent())
        self.assert_blocked(active)
        self.assertFalse(active.can_prepare_components(True))

    def test_cached_system_button_updates_with_pending_unknown_and_actual_results(self):
        active = self.activate()
        system = SimpleNamespace(area=Mock(), focus_action=('diagnostics',))
        self.shell.accessory_windows['system'] = system
        active.prepare_component_change(False)
        self.assertEqual(system.focus_action, ('ok',))
        self.assert_blocked(active)
        active.components_changed(None)
        self.assert_blocked(active)
        active.components_changed(installed())
        self.assertEqual(active.reason, '')
        self.assertEqual(system.area.queue_draw.call_count, 3)
        self.assertEqual(self.manifest.call_count, 2)

    def test_same_version_reinstall_works_but_a_new_version_requires_restart(self):
        active = self.activate()
        active.components_changed(absent())
        active.prepare_component_change(True)
        self.assert_blocked(active)
        active.components_changed(installed())
        self.assertIsInstance(active.create_viewer(self.shell), self.viewer)
        active.components_changed(absent())
        active.components_changed(installed('2.0'))
        self.assert_blocked(active)
        self.assertIn('Restart', active.reason)
        self.assertEqual(self.importer.call_count, 2)
        self.inventory.read.return_value = installed('2.0')
        self.assertIsInstance(self.activate().create_viewer(self.shell), self.viewer)

    def test_failed_manifest_refresh_drops_the_old_factory(self):
        active = self.activate()
        self.manifest.return_value = b'{"module":"win95lx.apps.event_viewer"}'
        active.components_changed(installed())
        self.assert_blocked(active)
        self.importer.assert_called_once()

    def test_worker_thread_cannot_publish_or_consume_ui_capability(self):
        active = self.activate()
        failures = []

        def worker():
            for method, value in ((active.components_changed, absent()),
                                  (active.prepare_component_change, False),
                                  (active.create_viewer, self.shell)):
                try:
                    method(value)
                except RuntimeError as error:
                    failures.append(str(error))

        thread = threading.Thread(target=worker)
        thread.start()
        thread.join(2)
        self.assertFalse(thread.is_alive())
        self.assertEqual(len(failures), 3)
        self.assertEqual(active.reason, '')
        self.importer.assert_called_once()


if __name__ == '__main__':
    unittest.main()

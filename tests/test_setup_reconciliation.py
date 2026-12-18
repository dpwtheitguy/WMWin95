"""Reconcile Windows Setup against an in-process engine with synthetic package effects."""
from pathlib import Path
import sys
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from win95lx.control_panel.addremove_preferences import Catalogue, Programme, SetupController, SetupError
from win95lx.control_panel.package_service import PackageEngine
from win95lx.control_panel.setup_components import (
    ComponentTransactionCancelled, ComponentTransactionError, DiagnosticsBackend, InventoryReader, PILOT,
)
from test_setup_components import Fixture
from test_setup_components_engine import Resolver


class SetupReconciliation(unittest.TestCase):
    def setUp(self):
        self.resolver = Resolver()
        self.resolver.installed = self.resolver.payload.present = True
        self.catalogue = Catalogue((), (Programme(PILOT.programme, PILOT.label, PILOT.packages),))
        self.engine = PackageEngine(self.catalogue, run=self.resolver)
        self.requests = []
        self.reader = InventoryReader(self.resolver, self.resolver.payload)
        self.backend = DiagnosticsBackend(Catalogue(()), self, self.reader, poll_interval=.001, timeout=.2)
        self.owner = SetupController(self.backend)
        self.owner.load()
        self.owner.set_feature(PILOT.component, False)
        self.review = self.backend.prepare(self.owner.pending, self.owner.applied)

    def request(self, **message):
        self.requests.append(message['op'])
        return self.engine.operation(message)

    def begin_unresolved(self):
        with self.assertRaises(ComponentTransactionError) as caught:
            self.owner.apply()
        self.assertEqual(caught.exception.phase, 'indeterminate')
        self.assertIsNone(caught.exception.observed)
        self.assertIsNone(self.backend.component_state)
        self.assertFalse(self.backend.writable)
        self.assertEqual(self.requests.count('start'), 1)

    def expire(self):
        token = self.review.token
        plan, _ = self.engine.plans[token]
        self.engine.plans[token] = (plan, time.monotonic() - 1)
        self.begin_unresolved()
        self.assertFalse(self.engine.jobs)

    def restart_before_first_poll(self):
        original = self.request

        def restart(**message):
            result = original(**message)
            if message['op'] == 'start':
                deadline = time.monotonic() + 2
                while self.engine.operation({'op': 'status'})['active']:
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.001)
                self.assertFalse(self.resolver.installed)
                # A daemon restart forgets volatile job IDs. Installed package state survives.
                self.engine = PackageEngine(self.catalogue, run=self.resolver)
            return result

        with patch.object(self, 'request', side_effect=restart):
            self.begin_unresolved()
        self.assertIsNotNone(self.backend.pilot.job)

    def assert_refused(self, message):
        with self.assertRaisesRegex(ComponentTransactionError, message) as caught:
            self.backend.resume_pending()
        self.assertEqual(caught.exception.phase, 'failed')
        self.assertEqual(self.backend.pilot.phase, 'failed')
        self.assertIsNone(self.backend.pilot.job)
        self.assertFalse(self.backend.pilot.observed)
        self.assertEqual(self.requests.count('start'), 1)
        self.assertEqual(self.requests.count('lookup'), 1)
        return caught.exception.observed

    def test_expired_review_reports_actual_state_instead_of_ok_success(self):
        self.expire()
        observed = self.assert_refused('requested')
        self.assertTrue(observed.feature(PILOT.component))
        self.assertTrue(self.backend.writable)
        self.assertFalse(self.engine.jobs)

    def test_repair_after_review_is_terminal_readonly_with_actual_snapshot(self):
        self.engine.recovery = True
        self.begin_unresolved()
        observed = self.assert_refused('repair')
        self.assertTrue(observed.feature(PILOT.component))
        self.assertFalse(self.backend.writable)
        self.assertFalse(self.engine.jobs)

    def test_repair_and_unreadable_inventory_do_not_republish_old_capability(self):
        self.engine.recovery = True
        self.begin_unresolved()
        with patch.object(self.reader, 'read', side_effect=SetupError('Cannot read inventory.')):
            self.assertIsNone(self.assert_refused('repair'))
        self.assertIsNone(self.backend.cached)
        self.assertIsNone(self.backend.component_state)
        self.assertFalse(self.backend.writable)

    def test_restart_after_commit_rechecks_payload_and_does_not_resend_start(self):
        self.restart_before_first_poll()
        observed = self.backend.resume_pending()
        self.assertFalse(observed.feature(PILOT.component))
        self.assertFalse(self.backend.component_state.checked)
        self.assertIsNone(self.backend.pilot.job)
        self.assertEqual(self.requests.count('lookup'), 1)
        self.assertEqual(self.requests.count('start'), 1)
        self.assertEqual(self.requests.count('poll'), 1)
        self.assertEqual(self.resolver.raw(), 'core-logger\t1.0\tinstalled\n')

    def test_lost_job_with_disagreeing_payload_never_claims_success(self):
        self.restart_before_first_poll()
        self.resolver.payload.present = True
        self.assertIsNone(self.assert_refused('requested').feature(PILOT.component))
        self.assertFalse(self.backend.writable)

    def test_reopened_observer_finishes_with_repair_reason_without_cancelling(self):
        other = 'c' * 48
        self.engine.jobs[other] = dict(state='installing', message='Other job', changed=False)
        observer = DiagnosticsBackend(Catalogue(()), self, self.reader, poll_interval=.001, timeout=.2)
        observer.preferences()
        self.assertEqual(observer.pilot.phase, 'observing')
        self.assertTrue(observer.needs_observation)
        previous_jobs = observer.pilot.observed
        self.engine.jobs[other].update(state='failed')
        self.engine.recovery = True
        cancel = threading.Event()
        cancel.set()
        with self.assertRaisesRegex(ComponentTransactionError, 'repair') as caught:
            observer.resume_pending(cancel)
        self.assertEqual(caught.exception.phase, 'failed')
        observer.pilot.observed = previous_jobs
        self.assertFalse(observer.needs_observation)
        self.assertTrue(caught.exception.observed.feature(PILOT.component))
        self.assertFalse(observer.writable)
        self.assertNotIn('cancel', self.requests)
        self.assertNotIn('start', self.requests)

    def test_observer_lifetime_is_phase_only_and_never_queries_service(self):
        self.backend.pilot.observed = (('c' * 48, object()),)
        with patch.object(self, 'request', side_effect=AssertionError('unexpected RPC')), \
             patch.object(self.reader, 'read', side_effect=AssertionError('unexpected inventory read')):
            for phase in ('starting', 'queued', 'downloading', 'installing', 'cancelling', 'indeterminate', 'observing'):
                self.backend.pilot.phase = phase
                self.assertTrue(self.backend.needs_observation, phase)
            for phase in ('idle', 'review', 'failed', 'done', 'cancelled'):
                self.backend.pilot.phase = phase
                self.assertFalse(self.backend.needs_observation, phase)
            with self.assertRaises(AttributeError):
                self.backend.needs_observation = True

    def test_lost_lookup_transport_withholds_capability_until_service_returns(self):
        self.restart_before_first_poll()
        with patch.object(self, 'request', side_effect=SetupError('Service unavailable.')):
            with self.assertRaises(ComponentTransactionError) as caught:
                self.backend.resume_pending()
        self.assertEqual(caught.exception.phase, 'indeterminate')
        self.assertIsNone(caught.exception.observed)
        self.assertIsNone(self.backend.component_state)
        self.assertFalse(self.backend.resume_pending().feature(PILOT.component))
        self.assertEqual(self.requests.count('start'), 1)

    def test_changed_inventory_during_recheck_does_not_confirm_stale_removal(self):
        self.restart_before_first_poll()
        original = self.request
        status_count = 0

        def just_installed(**message):
            nonlocal status_count
            if message['op'] == 'status':
                status_count += 1
                if status_count == 2:
                    self.resolver.installed = self.resolver.payload.present = True
            return original(**message)

        with patch.object(self, 'request', side_effect=just_installed):
            self.assertTrue(self.assert_refused('requested').feature(PILOT.component))

    def test_known_job_is_rejoined_after_one_lost_poll(self):
        original = self.request

        def lose_poll(**message):
            result = original(**message)
            if message['op'] == 'poll':
                raise SetupError('Lost a status response.')
            return result

        with patch.object(self, 'request', side_effect=lose_poll):
            self.begin_unresolved()
        self.assertFalse(self.backend.resume_pending().feature(PILOT.component))
        self.assertEqual(self.requests.count('start'), 1)
        self.assertEqual(self.requests.count('lookup'), 1)
        self.assertEqual(len(self.engine.jobs), 1)

    def test_missing_lookup_field_does_not_count_as_an_absent_job(self):
        self.restart_before_first_poll()
        with patch.object(self, 'request', return_value={'recovery_required': False}):
            with self.assertRaises(ComponentTransactionError) as caught:
                self.backend.resume_pending()
        self.assertEqual(caught.exception.phase, 'indeterminate')
        self.assertIsNone(caught.exception.observed)
        self.assertIsNone(self.backend.component_state)
        self.assertFalse(self.backend.writable)

    def test_cancel_requested_during_known_commit_never_sends_cancel(self):
        original = self.request
        cancel = threading.Event()

        def committing(**message):
            if message['op'] == 'poll' and not cancel.is_set():
                cancel.set()
                return dict(state='installing', message='Committing', changed=False)
            return original(**message)

        with patch.object(self, 'request', side_effect=committing):
            self.owner.apply(cancel)
        self.assertFalse(self.owner.applied.feature(PILOT.component))
        self.assertNotIn('cancel', self.requests)
        self.assertEqual(self.requests.count('start'), 1)


class TerminalPublication(unittest.TestCase):
    """The terminal reply belongs to this request, not to the next active job."""

    def setUp(self):
        self.fixture = Fixture()
        self.backend = DiagnosticsBackend(Catalogue(()), self.fixture, self.fixture.reader,
                                          poll_interval=.001, timeout=.2)
        self.owner = SetupController(self.backend)
        self.owner.load()
        self.owner.set_feature(PILOT.component, True)
        self.backend.prepare(self.owner.pending, self.owner.applied)
        self.next_active = True
        self.outcome = 'done'
        self.original = self.fixture.request
        self.fixture.request = self.request

    def request(self, **message):
        if message['op'] == 'poll':
            self.fixture.installed()
            self.fixture.status = dict(state=self.outcome, message='Original result', changed=True)
        if message['op'] == 'status' and self.fixture.started and self.next_active:
            return dict(recovery_required=False, active=[
                dict(job='c' * 48, state='installing', message='Another change', changed=False)])
        return self.original(**message)

    def handoff(self):
        with self.assertRaises(ComponentTransactionError) as caught:
            self.owner.apply()
        self.assertIsNone(caught.exception.observed)
        self.assertIsNone(self.backend.component_state)
        self.assertTrue(self.backend.needs_observation)
        self.assertEqual(self.backend.pilot.phase, 'observing')
        self.assertIsNone(self.backend.pilot.job)
        self.assertIsNone(self.backend.pilot.start_token)
        self.assertFalse(self.backend.writable)
        self.next_active = False

    def test_success_is_withheld_until_next_change_finishes(self):
        self.handoff()
        cancel = threading.Event()
        cancel.set()
        self.assertTrue(self.backend.resume_pending(cancel).feature(PILOT.component))
        self.assertFalse(self.backend.needs_observation)
        self.assertEqual(len(self.fixture.rpc('poll')), 1)
        self.assertEqual(len(self.fixture.rpc('start')), 1)
        self.assertFalse(self.fixture.rpc('cancel'))

    def test_next_job_removed_viewer_so_first_success_cannot_close_ok(self):
        self.handoff()
        self.fixture.raw = 'core-logger\t1.0\tinstalled\n'
        self.fixture.payload.value = False
        with self.assertRaisesRegex(ComponentTransactionError, 'requested') as caught:
            self.backend.resume_pending()
        self.assertFalse(caught.exception.observed.feature(PILOT.component))
        self.assertFalse(self.backend.component_state.checked)
        self.assertFalse(self.backend.needs_observation)

    def test_foreign_removal_can_finish_before_status_reports_any_active_job(self):
        self.next_active = False

        def removal_completed(**message):
            if message['op'] == 'status' and self.fixture.started:
                self.fixture.raw = 'core-logger\t1.0\tinstalled\n'
                self.fixture.payload.value = False
            return self.request(**message)

        self.fixture.request = removal_completed
        self.handoff()
        self.assertFalse(self.backend.pilot.observed)
        with self.assertRaisesRegex(ComponentTransactionError, 'requested') as caught:
            self.backend.resume_pending()
        self.assertFalse(caught.exception.observed.feature(PILOT.component))
        self.assertFalse(self.backend.needs_observation)

    def test_failure_is_preserved_even_if_next_job_installed_the_viewer(self):
        self.outcome = 'failed'
        self.handoff()
        with self.assertRaisesRegex(ComponentTransactionError, 'Original result') as caught:
            self.backend.resume_pending()
        self.assertTrue(caught.exception.observed.feature(PILOT.component))
        self.assertFalse(self.backend.needs_observation)

    def test_cancel_is_preserved_through_another_job(self):
        self.outcome = 'cancelled'
        self.handoff()
        with self.assertRaisesRegex(ComponentTransactionCancelled, 'Original result') as caught:
            self.backend.resume_pending()
        self.assertTrue(caught.exception.observed.feature(PILOT.component))
        self.assertFalse(self.backend.needs_observation)

    def test_lost_start_lookup_also_waits_for_the_next_job(self):
        self.fixture.failure = 'start'
        with self.assertRaises(ComponentTransactionError):
            self.owner.apply()
        self.fixture.failure = None
        self.backend.timeout = 0
        with self.assertRaises(ComponentTransactionError) as caught:
            self.backend.resume_pending()
        self.assertIsNone(caught.exception.observed)
        self.assertIsNone(self.backend.component_state)
        self.assertTrue(self.backend.needs_observation)
        self.next_active = False
        self.assertTrue(self.backend.resume_pending().feature(PILOT.component))
        self.assertEqual(len(self.fixture.rpc('lookup')), 1)
        self.assertEqual(len(self.fixture.rpc('start')), 1)


if __name__ == '__main__':
    unittest.main()

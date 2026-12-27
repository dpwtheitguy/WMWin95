import copy
import unittest
from window_lifecycle_contract import evaluate


def receipt():
    window = dict(xid=100, alive=True, process_identity=dict(pid=20, start_ticks=300,
        exe_device=1, exe_inode=900), map_state='IsViewable', wm_state='Normal',
        task_present=True, focus_in_client=True, bounds=[0, 0, 800, 572],
        maximized=True, work_area=[0, 0, 800, 572], content_token='fixture-page')
    minimized = dict(window, map_state='IsUnMapped', wm_state='Iconic', focus_in_client=False)
    return dict(schema=1, session='no-wm', wm_observation=dict(session='no-wm'),
        restore_clicks=1, input_kind='xtest', source_sha256={'module': 'test-only'},
        artifacts=['test-only'], stages=dict(before=window, minimized=minimized,
        restored=copy.deepcopy(window)))


class LifecycleTests(unittest.TestCase):
    def test_pass_both_sessions_independently(self):
        for session in ('managed', 'no-wm'):
            value = receipt(); value['session'] = session; value['wm_observation']['session'] = session
            self.assertEqual(evaluate(value)['status'], 'passed')

    def test_detects_original_no_wm_minimize_failure(self):
        value = receipt(); value['stages']['minimized']['map_state'] = 'IsViewable'
        self.assertEqual(evaluate(value)['status'], 'failed')

    def test_detects_task_missing_after_correct_iconification(self):
        value = receipt(); value['stages']['minimized']['task_present'] = False
        self.assertEqual(evaluate(value)['status'], 'failed')

    def test_reused_pid_not_same_process(self):
        value = receipt(); value['stages']['restored']['process_identity'] = dict(value['stages']['before']['process_identity'], start_ticks=999)
        self.assertEqual(evaluate(value)['status'], 'failed')

    def test_different_xid_not_restore(self):
        value = receipt(); value['stages']['restored']['xid'] = 101
        self.assertEqual(evaluate(value)['status'], 'failed')

    def test_bounds_state_content_focus(self):
        for field, wrong in [('bounds', [1, 1, 700, 500]), ('maximized', False),
                             ('content_token', 'reload'), ('focus_in_client', False)]:
            value = receipt(); value['stages']['restored'][field] = wrong
            self.assertEqual(evaluate(value)['status'], 'failed', field)

    def test_callback_is_not_physical_input(self):
        value = receipt(); value['input_kind'] = 'handler'
        self.assertEqual(evaluate(value)['status'], 'failed')

    def test_profile_cannot_inherit_other_wm_evidence(self):
        value = receipt(); value['wm_observation']['session'] = 'managed'
        self.assertEqual(evaluate(value)['status'], 'failed')

    def test_missing_stage_is_not_acceptance(self):
        value = receipt(); del value['stages']['minimized']
        with self.assertRaises(KeyError): evaluate(value)

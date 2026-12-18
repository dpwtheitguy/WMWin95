"""Read-only installer discovery supports reopen/lost replies without retrying."""
import time
import unittest
from unittest.mock import Mock,patch
from win95lx.control_panel.addremove_preferences import Catalogue,Programme
from win95lx.control_panel.package_service import PackageEngine,Plan

class Activity(unittest.TestCase):
    def engine(self):return PackageEngine(Catalogue((),(Programme('diagnostics-event-viewer','Diagnostics tools',('win95lx-event-viewer',)),)),run=Mock())
    def start(self,engine,token='a'*48):
        engine.plans[token]=(Plan('diagnostics-event-viewer',True,('win95lx-event-viewer',),(),'inventory',token),time.monotonic()+300)
        with patch('win95lx.control_panel.package_service.threading.Thread') as thread:
            result=engine.start(token);thread.return_value.start.assert_called_once()
        return result['job']

    def test_lost_start_reply_is_discovered_without_starting_again(self):
        engine=self.engine();job=self.start(engine)
        self.assertEqual(engine.operation({'op':'lookup','token':'a'*48}),{'job':job,'recovery_required':False})
        self.assertEqual(len(engine.jobs),1);engine.run.assert_not_called()
        self.assertNotIn('token',engine.operation({'op':'poll','job':job}))

    def test_status_lists_active_jobs_but_not_tokens_or_finished_history(self):
        engine=self.engine();job=self.start(engine)
        engine.jobs['b'*48]={'state':'done','message':'finished','changed':True,'cancel':False}
        state=engine.operation({'op':'status'})
        self.assertEqual(state['active'],[{'job':job,'state':'queued','message':'Preparing installation...','changed':False}])
        self.assertFalse(state['recovery_required']);self.assertNotIn('token',str(state));engine.run.assert_not_called()

    def test_unknown_token_and_restart_recovery_are_explicit(self):
        engine=self.engine();engine.recovery=True
        self.assertEqual(engine.operation({'op':'lookup','token':'c'*48}),{'job':None,'recovery_required':True})
        self.assertEqual(engine.operation({'op':'status'}),{'active':[],'recovery_required':True})
        engine.run.assert_not_called()

    def test_extra_fields_and_unbounded_tokens_are_rejected(self):
        engine=self.engine()
        for request in ({'op':'status','command':'apt'}, {'op':'lookup','token':'x'}, {'op':'lookup','token':0}, {'op':'lookup','token':'a'*48,'job':'b'*48}):
            with self.subTest(request=request),self.assertRaises(ValueError):engine.operation(request)
        engine.run.assert_not_called()

    def test_evicted_finished_jobs_do_not_leave_stale_token_history(self):
        engine=self.engine()
        for index in range(128):
            ident=f'{index:048x}';engine.jobs[ident]={'state':'done'};engine.job_tokens[ident]=ident
        job=self.start(engine)
        self.assertEqual(engine.job_tokens,{'a'*48:job});self.assertEqual(len(engine.jobs),1)

    def test_local_installer_history_eviction_is_reconciled_on_next_start(self):
        engine=self.engine();engine.job_tokens['b'*48]='already-evicted'
        job=self.start(engine)
        self.assertEqual(engine.job_tokens,{'a'*48:job})

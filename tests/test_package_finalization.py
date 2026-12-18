"""Terminal status must not admit a new writer before journaling finishes."""
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import Mock
import unittest
from win95lx.control_panel.addremove_preferences import Catalogue,Programme,SetupError
from win95lx.control_panel.package_service import PackageEngine,Plan

class Finalization(unittest.TestCase):
 def engine(self,journal=None):return PackageEngine(Catalogue((),(Programme('demo','Demo',('demo',)),)),run=Mock(),journal=journal)
 def test_final_record_stays_active_and_rejects_admission_without_consuming_token(self):
  with tempfile.TemporaryDirectory()as directory:
   engine=self.engine(Path(directory)/'last.json');entered=threading.Event();release=threading.Event();original=engine.record
   def record(plan,job):entered.set();release.wait(3);original(plan,job)
   engine.record=record;job={'state':'queued','message':'queued','changed':False,'cancel':True};ident='a'*48;engine.jobs[ident]=job
   token='b'*48;plan=Plan('demo',True,('demo',),(),'db',token);engine.plans[token]=(plan,time.monotonic()+300)
   worker=threading.Thread(target=engine.execute,args=(plan,job),daemon=True);worker.start()
   try:
    self.assertTrue(entered.wait(2))
    self.assertEqual(job['state'],'cancelled')
    self.assertEqual(engine.operation({'op':'poll','job':ident})['state'],'installing')
    self.assertTrue(engine.operation({'op':'status'})['active'])
    with self.assertRaises(SetupError):engine.plan('demo',False)
    with self.assertRaises(SetupError):engine.start(token)
    self.assertIn(token,engine.plans);engine.run.assert_not_called()
   finally:release.set();worker.join(3)
   self.assertFalse(worker.is_alive());self.assertFalse(engine.operation({'op':'status'})['active'])
   self.assertEqual(engine.operation({'op':'poll','job':ident})['state'],'cancelled')
   with engine.admission():pass
 def test_journal_failure_blocks_new_admission_and_is_not_reported_as_success(self):
  engine=self.engine();engine.record=Mock(side_effect=OSError('disk full'))
  job={'state':'queued','message':'queued','changed':False,'cancel':True}
  engine.execute(Plan('demo',True,('demo',),(),'db','a'*48),job)
  self.assertTrue(engine.recovery);self.assertEqual(job['state'],'failed')
  self.assertIn('could not be saved',job['message']);self.assertFalse(engine.executing)
  with self.assertRaises(SetupError):engine.plan('demo',True)
  engine.run.assert_not_called()
 def test_prepared_token_cannot_start_after_recovery_becomes_required(self):
  engine=self.engine();token='a'*48;engine.plans[token]=(Plan('demo',True,('demo',),(),'db',token),time.monotonic()+300);engine.recovery=True
  with self.assertRaises(SetupError):engine.start(token)
  self.assertIn(token,engine.plans);self.assertFalse(engine.jobs);engine.run.assert_not_called()

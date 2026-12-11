import json,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.package_service import *

def policy():return {'schema':1,'peer_uid':1001,'programmes':[{'id':'demo','label':'Demo','packages':['demo']}]}
def result(text='',code=0):return SimpleNamespace(stdout=text,stderr='',returncode=code)
class PackageTests(unittest.TestCase):
 def engine(self,outputs):return PackageEngine(registry(policy()),Mock(side_effect=outputs))
 def test_policy_rejects_broad_or_invalid_registrations(self):
  for name in ('--remove','/tmp/file','bad;cmd'):
   data=policy();data['programmes'][0]['packages']=[name]
   with self.assertRaises(ValueError):registry(data)
  data=policy();data['peer_uid']=0
  with self.assertRaises(ValueError):registry(data)
 def test_policy_must_be_root_owned_regular_nonwritable(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'p';p.write_text(json.dumps(policy()));p.chmod(0o666)
   with self.assertRaises(ValueError):protected_json(p)
   link=Path(d)/'link';link.symlink_to(p)
   with self.assertRaises(ValueError):protected_json(link)
 def test_install_plan_allows_new_dependencies(self):
  self.assertEqual(parse_changes('Inst libdemo (2 Ubuntu [amd64])\nInst demo (1 Ubuntu [amd64])\nConf demo (1 Ubuntu [amd64])',('demo',),True),(('install','libdemo','2'),('install','demo','1')))
 def test_install_never_removes_or_upgrades(self):
  for text in ('Remv other [1]','Inst other [1] (2 Ubuntu [amd64])','Inst invalid'):
   with self.assertRaises(SetupError):parse_changes(text,('demo',),True)
 def test_removal_cannot_remove_a_dependency_or_other_program(self):
  with self.assertRaises(SetupError):parse_changes('Remv other [1]',('demo',),False)
  self.assertEqual(parse_changes('Remv demo [1]',('demo',),False),(('remove','demo','1'),))
 def test_unknown_program_and_nonboolean_choice_rejected(self):
  e=self.engine([])
  with self.assertRaises(SetupError):e.plan('arbitrary',True)
  with self.assertRaises(ValueError):e.plan('demo',1)
  e.run.assert_not_called()
 def test_plan_is_nonmutating_and_uses_fixed_argv(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])')]);p=e.plan('demo',True)
  self.assertEqual(p['programme'],'demo');self.assertIn('-s',e.run.call_args.args[0]);self.assertEqual(e.run.call_args.args[0][-2:],['--','demo']);self.assertNotIn('shell',e.run.call_args.kwargs)
 def test_failed_resolver_creates_no_token(self):
  e=self.engine([result('db'),result(code=100)])
  with self.assertRaises(SetupError):e.plan('demo',True)
  self.assertEqual(e.plans,{})
 def test_stale_inventory_prevents_execution(self):
  e=self.engine([result('old'),result('Inst demo (1 Ubuntu [amd64])'),result('new')]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False,'changed':False};e.execute(p,j)
  self.assertEqual(j['state'],'failed');self.assertIn('changed',j['message']);self.assertEqual(e.run.call_count,3)
 def test_changed_resolver_prevents_execution(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])'),result('db'),result('Inst demo (2 Ubuntu [amd64])')]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False};e.execute(p,j)
  self.assertEqual(j['state'],'failed');self.assertEqual(e.run.call_count,4)
 def test_preexecution_cancellation_makes_no_package_calls(self):
  e=self.engine([]);p=Plan('demo',True,('demo',),(),'db','token');j={'state':'queued','cancel':True};e.execute(p,j);self.assertEqual(j['state'],'cancelled');e.run.assert_not_called()
 def test_successful_install_downloads_then_pins_and_verifies(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])'),result('db'),result('Inst demo (1 Ubuntu [amd64])'),result(),result('db'),result('Inst demo (1 Ubuntu [amd64])'),result(),result('demo\t1\tinstalled\n')]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False};e.execute(p,j)
  self.assertEqual(j['state'],'done');calls=e.run.call_args_list;self.assertIn('--download-only',calls[4].args[0]);self.assertIn('demo=1',calls[7].args[0]);self.assertIn('--no-download',calls[7].args[0])
 def test_install_failure_does_not_claim_rollback(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])'),result('db'),result('Inst demo (1 Ubuntu [amd64])'),result(),result('db'),result('Inst demo (1 Ubuntu [amd64])'),result(code=100)]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False};e.execute(p,j)
  self.assertEqual(j['state'],'failed');self.assertIn('not been restored',j['message']);self.assertEqual(e.run.call_count,8)
 def test_cancel_during_download_never_runs_package_update(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])')]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False}
  def command(args,**kwargs):
   if '--download-only'in args:j['cancel']=True;return result()
   return result('db')if 'dpkg-query'in args[0]else result('Inst demo (1 Ubuntu [amd64])')
  e.run=Mock(side_effect=command);e.execute(p,j);self.assertEqual(j['state'],'cancelled')
  self.assertFalse(any('--no-download'in c.args[0]for c in e.run.call_args_list))
 def test_database_changed_during_download_prevents_update(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])'),result('db'),result('Inst demo (1 Ubuntu [amd64])'),result(),result('new-db')]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False};e.execute(p,j)
  self.assertEqual(j['state'],'failed');self.assertIn('while files',j['message']);self.assertFalse(e.recovery)
 def test_download_failure_never_runs_package_update(self):
  e=self.engine([result('db'),result('Inst demo (1 Ubuntu [amd64])'),result('db'),result('Inst demo (1 Ubuntu [amd64])'),result(code=100)]);p=Plan(**e.plan('demo',True));j={'state':'queued','cancel':False};e.execute(p,j)
  self.assertEqual(j['state'],'failed');self.assertFalse(any('--no-download'in c.args[0]for c in e.run.call_args_list));self.assertFalse(e.recovery)
 def test_real_download_process_is_interruptible_without_running_dpkg(self):
  import threading,time
  e=PackageEngine(registry(policy()));e.command=lambda *args,**kwargs:[sys.executable,'-c','import time;time.sleep(20)']
  job={'cancel':False};timer=threading.Timer(.12,lambda:job.update(cancel=True));timer.start();start=time.monotonic()
  try:r=e.download(('demo=1',),job)
  finally:timer.cancel()
  self.assertNotEqual(r.returncode,0);self.assertLess(time.monotonic()-start,2)
 def test_observer_failure_cannot_change_successful_removal(self):
  e=self.engine([result('db'),result('Remv demo [1]'),result('db'),result('Remv demo [1]'),result(),result(code=1)]);e.event_sink=Mock(side_effect=RuntimeError('log unavailable'));p=Plan(**e.plan('demo',False));j={'state':'queued','cancel':False};e.execute(p,j)
  self.assertEqual(j['state'],'done');self.assertGreater(e.logging_failures,0)
 def test_successful_remove_does_not_autoremove_or_download(self):
  e=self.engine([result('db'),result('Remv demo [1]'),result('db'),result('Remv demo [1]'),result(),result(code=1)]);p=Plan(**e.plan('demo',False));j={'state':'queued','cancel':False};e.execute(p,j);self.assertEqual(j['state'],'done');self.assertEqual(e.run.call_args_list[4].args[0][-3:],['remove','--','demo'])
 def test_interrupted_journal_blocks_new_changes(self):
  with tempfile.TemporaryDirectory()as d:
   p=Path(d)/'last.json';p.write_text('{"state":"installing"}');e=PackageEngine(registry(policy()),Mock(),p)
   with self.assertRaisesRegex(SetupError,'interrupted'):e.plan('demo',True)
   e.run.assert_not_called()
 def test_requests_reject_extra_fields_unknown_jobs_and_expired_tokens(self):
  e=self.engine([])
  for req in ({'op':'plan','programme':'demo','install':True,'command':'apt'},{'op':'poll','job':'x'},{'op':'start','token':'x'}):
   with self.assertRaises((SetupError,ValueError)):e.operation(req)
 def test_cancel_does_not_interrupt_installing(self):
  e=self.engine([]);e.jobs['x']={'state':'installing','cancel':False,'message':'working','changed':False};e.operation({'op':'cancel','job':'x'});self.assertFalse(e.jobs['x']['cancel'])
 def test_concurrent_change_is_rejected(self):
  e=self.engine([]);e.jobs['x']={'state':'downloading'}
  with self.assertRaises(SetupError):e.plan('demo',True)
  e.run.assert_not_called()
if __name__=='__main__':unittest.main()

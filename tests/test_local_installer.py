import os,tempfile,time,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from win95lx.control_panel.package_service import PackageEngine,registry
from win95lx.control_panel.local_installer import LocalInstaller
from win95lx.control_panel.deb_package import DebInfo,DebError
from win95lx.control_panel.deb_staging import StagedDeb
from win95lx.control_panel.deb_resolver import LocalDebPlan,PackageChange
from win95lx.control_panel.addremove_preferences import SetupError

class LocalInstallerTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.root=Path(self.temp.name);self.file=self.root/'owned.deb';self.file.write_bytes(b'package')
  self.staged=StagedDeb(self.file,DebInfo('hello','1','amd64','','','sha',7))
  self.plan=LocalDebPlan('hello','1','sha',(PackageChange('install','hello','','1'),),False)
  self.engine=PackageEngine(registry({'schema':1,'peer_uid':1001,'programmes':[{'id':'demo','label':'Demo','packages':['demo']}]}),run=Mock(return_value=SimpleNamespace(returncode=0,stdout='1\tinstalled',stderr='')))
  self.engine.inventory=Mock(return_value='inventory')
  self.local=LocalInstaller(self.engine,self.root,os.getuid(),'amd64');self.local.staging=Mock();self.local.staging.stage.return_value=self.staged;self.local.staging.verify.return_value=self.file
  self.resolver=patch('win95lx.control_panel.local_installer.resolve',return_value=self.plan);self.resolve=self.resolver.start();self.addCleanup(self.resolver.stop)
 def job(self):return {'state':'queued','message':'Preparing','cancel':False,'changed':False}
 def entry(self):return (self.staged,self.plan,'inventory',time.monotonic()+300)
 def test_plan_never_installs(self):
  result=self.local.plan('/home/user/package.deb');self.assertTrue(result['token']);self.engine.run.assert_not_called()
 def test_install_executes_only_after_recheck_and_verifies(self):
  job=self.job();self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'done');self.assertTrue(job['changed']);self.assertEqual(self.resolve.call_count,2)
  commands=[call.args[0]for call in self.engine.run.call_args_list]
  self.assertIn('--download-only',commands[0]);self.assertNotIn('--no-download',commands[1]);self.assertEqual(commands[2][0],'/usr/bin/dpkg-query');self.assertFalse(self.file.exists())
 def test_stale_inventory_never_runs_apt(self):
  self.engine.inventory.return_value='different';job=self.job();self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'failed');self.engine.run.assert_not_called();self.assertFalse(self.engine.recovery)
 def test_changed_plan_never_runs_apt(self):
  self.resolve.return_value=LocalDebPlan('hello','2','other',(),False);job=self.job();self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'failed');self.engine.run.assert_not_called()
 def test_pre_cancel_never_runs_apt(self):
  job=self.job();job['cancel']=True;self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'cancelled');self.engine.run.assert_not_called()
 def test_cancel_during_download_never_changes_database(self):
  job=self.job()
  def download(*args):job['cancel']=True;return SimpleNamespace(returncode=0,stdout='',stderr='')
  self.local.download=download;self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'cancelled');self.assertFalse(job['changed']);self.engine.run.assert_not_called()
 def test_install_failure_records_recovery(self):
  self.engine.run.side_effect=[SimpleNamespace(returncode=0,stdout='',stderr=''),SimpleNamespace(returncode=100,stdout='',stderr='')]
  job=self.job();self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'failed');self.assertTrue(self.engine.recovery)
 def test_no_op_does_not_run_install(self):
  self.plan=LocalDebPlan('hello','1','sha',(),False);self.resolve.return_value=self.plan
  job=self.job();self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'done');self.engine.run.assert_not_called()
 def test_upgrade_and_core_changes_rejected(self):
  for change in (PackageChange('update','hello','0','1'),PackageChange('install','dpkg','','1')):
   self.file.write_bytes(b'package');self.resolve.return_value=LocalDebPlan('hello','1','sha',(change,),False)
   with self.assertRaises(SetupError):self.local.plan('/home/user/app.deb')
   self.assertFalse(self.file.exists())
 def test_discard_expiry_and_unknown_start(self):
  result=self.local.plan('/home/user/app.deb');self.local.discard(result['token']);self.assertFalse(self.file.exists())
  with self.assertRaises(SetupError):self.local.start(result['token'])
 def test_shared_job_lock_blocks_other_installation(self):
  self.engine.jobs['another']={'state':'installing'}
  with self.assertRaises(SetupError):self.local.plan('/home/user/app.deb')
 def test_bad_requests_do_not_stage(self):
  for request in ({'op':'local-plan','path':'relative'},{'op':'local-start','token':3},{'op':'local-plan','path':'/file','command':'bad'}):
   with self.assertRaises(SetupError):self.local.operation(request)
  self.local.staging.stage.assert_not_called()
 def test_success_registers_for_addremove(self):
  self.local.execute('token',self.entry(),self.job())
  app=next(p for p in self.engine.catalogue.programmes if p.packages==('hello',))
  self.assertTrue(app.id.startswith('local.'));self.assertEqual(app.label,'hello')
 def test_registered_entry_is_persisted(self):
  self.engine.journal=self.root/'last.json';self.local.register(self.staged)
  import json
  path=self.root/'local-programmes.json';data=json.loads(path.read_text())
  self.assertEqual(data['programmes'][0]['packages'],['hello']);self.assertEqual(path.stat().st_mode&0o777,0o600)
 def test_recovery_blocks_local_plan(self):
  self.engine.recovery=True
  with self.assertRaises(SetupError):self.local.plan('/home/user/app.deb')
  self.local.staging.stage.assert_not_called()
 def test_reinstall_has_fixed_argv_and_is_logged_as_change(self):
  self.plan=LocalDebPlan('hello','1','sha',(PackageChange('reinstall','hello','1','1'),),False,True);self.resolve.return_value=self.plan
  job=self.job();self.local.execute('token',self.entry(),job)
  self.assertEqual(job['state'],'done')
  commands=[c.args[0]for c in self.engine.run.call_args_list]
  self.assertIn('--reinstall',commands[0]);self.assertIn('--reinstall',commands[1]);self.assertNotIn('--no-upgrade',commands[0]);self.assertNotIn('--no-upgrade',commands[1])
 def test_local_install_does_not_trigger_apt_no_download_path_bug(self):
  install=self.local.command(self.staged,self.plan)
  download=self.local.command(self.staged,self.plan,download=True)
  self.assertNotIn('--no-download',install)
  self.assertNotIn('--download-only',install)
  self.assertIn('--download-only',download)
  self.assertIn(str(self.staged.path),install)
  self.assertTrue(self.staged.path.is_absolute())
 def test_nonboolean_local_option_rejected(self):
  with self.assertRaises(SetupError):self.local.operation({'op':'local-plan','path':'/home/u/package.deb','reinstall':'--anything'})
 def test_remove_uses_existing_reviewed_service_plan(self):
  self.engine.plan=Mock(return_value={'token':'remove-token','changes':(('remove','hello','1'),)})
  result=self.local.remove_plan('/home/user/app.deb')
  self.assertEqual(result['operation'],'remove');self.assertEqual(result['service'],'registered');self.engine.plan.assert_called_once();self.assertFalse(self.file.exists())
 def test_essential_removal_rejected(self):
  self.engine.run.return_value=SimpleNamespace(returncode=0,stdout='yes\t',stderr='')
  with self.assertRaises(SetupError):self.local.remove_plan('/home/user/app.deb')
  self.assertFalse(self.file.exists())

"""Real PackageEngine APIs with fake subprocess backend; never executes APT."""
import sys,time,tempfile,threading,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from win95lx.control_panel.setup_components import *
from win95lx.control_panel.addremove_preferences import Catalogue
from win95lx.control_panel.package_service import PackageEngine
class PayloadState:
 def __init__(self):self.present=False
 def inspect(self,_):return Payload(self.present)
class Resolver:
 def __init__(self):self.installed=False;self.partial=False;self.payload=PayloadState();self.commands=[];self.fail_commit=False;self.block_download=False;self.download_started=threading.Event();self.release_download=threading.Event()
 def raw(self):return 'core-logger\t1.0\tinstalled\n'+('win95lx-event-viewer\t1.0\t'+('half-configured'if self.partial else'installed')+'\n'if self.installed else'')
 def __call__(self,args,**kwargs):
  self.commands.append(tuple(args));code=0;text=''
  if Path(args[0]).name=='dpkg-query':
   if '--'in args:text='win95lx-event-viewer\t1.0\tinstalled\n'if self.installed and not self.partial else'';code=0 if text else 1
   else:text=self.raw()
  elif '-s'in args:
   if 'remove'in args:text='Remv win95lx-event-viewer [1.0]\n'if self.installed else''
   else:text='Inst win95lx-event-viewer (1.0 Local [all])\n'if not self.installed else''
  elif '--download-only'in args:
   self.download_started.set()
   if self.block_download:self.release_download.wait(2)
  else:
   self.installed='remove'not in args;self.partial=self.fail_commit;self.payload.present=self.installed and not self.partial;code=1 if self.fail_commit else 0
  return SimpleNamespace(returncode=code,stdout=text,stderr='Controlled error'if code else'')
class Client:
 def __init__(self,engine):self.engine=engine
 def request(self,**value):return self.engine.operation(value)
def wait(controller):
 deadline=time.monotonic()+3
 while time.monotonic()<deadline:
  state=controller.poll()
  if state.state in TERMINAL:return state
  time.sleep(.005)
 raise AssertionError('Fake engine did not settle')
class EngineContract(unittest.TestCase):
 def fixture(self,path):
  run=Resolver();engine=PackageEngine(Catalogue((),(Programme(PILOT.programme,PILOT.label,PILOT.packages),)),run=run,journal=path/'job.json');controller=PilotController(InventoryReader(run,run.payload),Client(engine));return run,engine,controller
 def test_actual_api_install_then_remove_and_core_inventory_retained(self):
  with tempfile.TemporaryDirectory()as temporary:
   run,engine,c=self.fixture(Path(temporary));c.load();c.choose(True);c.review();c.start();self.assertEqual(wait(c).state,'done');self.assertTrue(c.applied.checked)
   c.choose(False);c.review();c.start();self.assertEqual(wait(c).state,'done');self.assertFalse(c.applied.checked);self.assertEqual(run.raw(),'core-logger\t1.0\tinstalled\n');self.assertFalse(engine.recovery)
 def test_actual_api_partial_commit_failure_sets_recovery_no_reverse_operation(self):
  with tempfile.TemporaryDirectory()as temporary:
   run,engine,c=self.fixture(Path(temporary));run.fail_commit=True;c.load();c.choose(True);c.review();c.start();self.assertEqual(wait(c).state,'failed');self.assertEqual(c.applied.state,State.PARTIAL);self.assertTrue(engine.recovery);self.assertFalse(c.available)
   self.assertFalse(any('remove'in args for args in run.commands));self.assertIn('core-logger\t1.0\tinstalled',run.raw())
 def test_actual_api_download_cancel_does_not_commit(self):
  with tempfile.TemporaryDirectory()as temporary:
   run,engine,c=self.fixture(Path(temporary));run.block_download=True;c.load();c.choose(True);c.review();c.start();self.assertTrue(run.download_started.wait(1));c.cancel_job();run.release_download.set();self.assertEqual(wait(c).state,'cancelled');self.assertFalse(c.applied.checked);self.assertFalse(any('--no-download'in args for args in run.commands));self.assertFalse(engine.recovery)
 def test_actual_api_readonly_status_lookup_rejoins_known_job(self):
  with tempfile.TemporaryDirectory()as temporary:
   run,engine,c=self.fixture(Path(temporary));run.block_download=True;c.load();c.choose(True);c.review();c.start();self.assertTrue(run.download_started.wait(1));token=c.start_token;c.job=None;c.phase='indeterminate';self.assertEqual(c.resume_start().state,'downloading');self.assertEqual(c.start_token,token);run.release_download.set();self.assertEqual(wait(c).state,'done');self.assertEqual(len(engine.jobs),1)
if __name__=='__main__':unittest.main()

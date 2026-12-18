import sys,json,hashlib,unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from win95lx.control_panel.setup_components import *

class FakePayload:
 def __init__(self,value=False):self.value=value
 def inspect(self,binding):return Payload(self.value)
class Fixture:
 def __init__(self):
  self.raw='core-logger\t1.0\tinstalled\n';self.payload=FakePayload();self.calls=[];self.failure=None;self.started=False;self.recovery=False;self.status={'state':'queued','message':'Queued','changed':False};self.reader=InventoryReader(self.run,self.payload);self.controller=PilotController(self.reader,self)
 def run(self,args,**kwargs):
  self.calls.append(('read',tuple(args)));return SimpleNamespace(returncode=0,stdout=self.raw)
 def request(self,**value):
  self.calls.append(('rpc',value.copy()));op=value['op']
  if self.failure==op:
   if op=='start':self.started=True
   raise SetupError('Controlled response loss')
  if op=='catalogue':return {'programmes':[{'id':PILOT.programme,'label':PILOT.label,'packages':list(PILOT.packages)}]}
  if op=='plan':return {'programme':PILOT.programme,'install':value['install'],'packages':PILOT.packages,'changes':(('install'if value['install']else'remove',PILOT.packages[0],'1.0'),),'inventory':hashlib.sha256(self.raw.encode()).hexdigest(),'token':'a'*48}
  if op=='status':return {'recovery_required':self.recovery,'active':[{'job':'b'*48,**self.status}]if self.started and self.status['state']in ACTIVE else[]}
  if op=='lookup':return {'job':'b'*48 if self.started else None,'recovery_required':self.recovery}
  if op=='start':self.started=True;return {'job':'b'*48}
  return self.status.copy()
 def installed(self):self.raw='core-logger\t1.0\tinstalled\nwin95lx-event-viewer\t1.0\tinstalled\n';self.payload.value=True
 def start(self,install=True):self.controller.load();self.controller.choose(install);self.controller.review();self.controller.start()
 def rpc(self,op):return [v for kind,v in self.calls if kind=='rpc'and v['op']==op]

class PilotBackendTests(unittest.TestCase):
 def test_checkbox_is_actual_inventory_and_payload_not_saved_preference(self):
  f=Fixture();self.assertEqual(f.controller.load().state,State.ABSENT);f.controller.choose(True);self.assertFalse(f.controller.applied.checked);self.assertTrue(f.controller.pending);self.assertFalse(f.rpc('start'))
 def test_pending_cancel_and_unchanged_apply_make_no_plan_or_start_request(self):
  f=Fixture();f.controller.load();f.controller.choose(True);f.controller.cancel_pending();self.assertIsNone(f.controller.review());self.assertFalse(f.rpc('plan'));self.assertFalse(f.rpc('start'))
 def test_service_absence_keeps_real_checked_state_readonly(self):
  f=Fixture();f.installed();f.failure='catalogue';self.assertTrue(f.controller.load().checked);self.assertFalse(f.controller.available)
  with self.assertRaises(SetupError):f.controller.choose(False)
 def test_install_success_requires_post_inventory_and_payload(self):
  f=Fixture();f.start();self.assertFalse(f.controller.applied.checked);f.installed();f.status={'state':'done','message':'Installed','changed':True};self.assertEqual(f.controller.poll().state,'done');self.assertTrue(f.controller.applied.checked)
 def test_remove_keeps_core_logger_and_reopen_reflects_real_state(self):
  f=Fixture();f.installed();f.start(False);f.raw='core-logger\t1.0\tinstalled\nwin95lx-event-viewer\t1.0\tconfig-files\n';f.payload.value=False;f.status={'state':'done','message':'Removed','changed':True};self.assertEqual(f.controller.poll().state,'done');self.assertFalse(PilotController(f.reader,f).load().checked);self.assertIn('core-logger',f.raw)
 def test_changed_full_inventory_rejects_stale_review(self):
  f=Fixture();f.controller.load();f.controller.choose(True);f.raw+='unrelated-app\t2.0\tinstalled\n'
  with self.assertRaisesRegex(SetupError,'changed'):f.controller.review()
  self.assertFalse(f.rpc('plan'));self.assertFalse(f.rpc('start'))
 def test_changed_inventory_after_confirmation_rejects_start(self):
  f=Fixture();f.controller.load();f.controller.choose(True);f.controller.review();f.raw+='unrelated-app\t2.0\tinstalled\n'
  with self.assertRaisesRegex(SetupError,'changed'):f.controller.start()
  self.assertFalse(f.rpc('start'))
 def test_mismatched_service_plan_not_accepted(self):
  f=Fixture();f.controller.load();f.controller.choose(True);original=f.request
  def wrong(**value):
   result=original(**value)
   if value['op']=='plan':result['packages']=['core-logger']
   return result
  f.controller.client=SimpleNamespace(request=wrong)
  with self.assertRaisesRegex(SetupError,'mismatched'):f.controller.review()
  self.assertFalse(f.rpc('start'))
 def test_lost_start_reply_is_indeterminate_and_not_retried(self):
  f=Fixture();f.controller.load();f.controller.choose(True);f.controller.review();f.failure='start'
  with self.assertRaises(SetupError):f.controller.start()
  self.assertEqual(f.controller.phase,'indeterminate')
  with self.assertRaises(SetupError):f.controller.start()
  self.assertEqual(len(f.rpc('start')),1)
 def test_cancel_before_mutation_waits_for_terminal_job_and_rechecks_inventory(self):
  f=Fixture();f.start();f.status={'state':'downloading','message':'Downloading','changed':False};f.controller.cancel_job();self.assertEqual(f.controller.phase,'cancelling');f.status={'state':'cancelled','message':'Cancelled','changed':False};f.controller.poll();self.assertFalse(f.controller.applied.checked);self.assertEqual(f.controller.phase,'cancelled')
 def test_installing_cannot_pretend_cancel_or_rollback(self):
  f=Fixture();f.start();f.status={'state':'installing','message':'Updating; wait','changed':False};f.controller.cancel_job();self.assertEqual(f.controller.phase,'installing')
  with self.assertRaises(SetupError):f.controller.cancel_pending()
 def test_failure_reloads_partial_state_without_automatic_reverse_install(self):
  f=Fixture();f.start();f.raw+='win95lx-event-viewer\t1.0\thalf-configured\n';f.status={'state':'failed','message':'Repair required','changed':False};f.controller.poll();self.assertEqual(f.controller.applied.state,State.PARTIAL);self.assertIsNone(f.controller.pending);self.assertEqual(len(f.rpc('start')),1)
  self.assertEqual(PilotController(f.reader,f).load().state,State.PARTIAL)
 def test_done_without_payload_is_not_success(self):
  f=Fixture();f.start();f.raw+='win95lx-event-viewer\t1.0\tinstalled\n';f.status={'state':'done','message':'Installed','changed':True};self.assertEqual(f.controller.poll().state,'failed');self.assertEqual(f.controller.applied.state,State.PARTIAL)
 def test_snapshot_generation_matches_engine_full_raw_inventory_hash(self):
  f=Fixture();self.assertEqual(f.reader.read(PILOT).generation,hashlib.sha256(f.raw.encode()).hexdigest());self.assertEqual(f.calls[0][1][0],'/usr/bin/dpkg-query')
 def test_unknown_payload_or_ambiguous_architectures_not_false_checkbox(self):
  f=Fixture();f.payload.value=None;self.assertIsNone(f.controller.load().checked);f.installed();f.raw+='win95lx-event-viewer:i386\t1.1\tinstalled\n';self.assertEqual(f.reader.read(PILOT).state,State.UNKNOWN)
 def test_malformed_inventory_fails_instead_of_reporting_absent(self):
  f=Fixture();f.raw='unparseable';
  with self.assertRaises(SetupError):f.controller.load()
 def test_lost_start_reply_resumes_lookup_without_repeating_start(self):
  f=Fixture();f.controller.load();f.controller.choose(True);f.controller.review();f.failure='start'
  with self.assertRaises(SetupError):f.controller.start()
  f.failure=None;self.assertEqual(f.controller.resume_start().state,'queued');self.assertEqual(len(f.rpc('start')),1);self.assertEqual(len(f.rpc('lookup')),1)
 def test_reopen_observes_global_active_job_without_claiming_ownership(self):
  f=Fixture();f.started=True;f.status={'state':'installing','message':'Updating','changed':False};controller=PilotController(f.reader,f);controller.load();self.assertEqual(controller.phase,'observing');self.assertIsNone(controller.job);self.assertFalse(controller.available)
  f.installed();f.status={'state':'done','message':'Done','changed':True};self.assertTrue(controller.refresh_observed().checked);self.assertEqual(controller.phase,'idle');self.assertFalse(f.rpc('start'))
 def test_recovery_flag_blocks_even_clean_installed_package(self):
  f=Fixture();f.installed();f.recovery=True;self.assertTrue(f.controller.load().checked);self.assertFalse(f.controller.available)
  with self.assertRaises(SetupError):f.controller.choose(False)
 def test_status_loss_retains_job_and_can_resume_poll(self):
  f=Fixture();f.start();f.failure='poll'
  with self.assertRaises(SetupError):f.controller.poll()
  self.assertEqual(f.controller.phase,'indeterminate');self.assertEqual(f.controller.job,'b'*48)
  f.failure=None;f.installed();f.status={'state':'done','message':'Done','changed':True};self.assertEqual(f.controller.poll().state,'done');self.assertEqual(len(f.rpc('start')),1)
 def test_lookup_without_known_job_refreshes_observation_not_success(self):
  f=Fixture();f.controller.start_token='a'*48;f.controller.phase='indeterminate';self.assertIsNone(f.controller.resume_start());self.assertEqual(f.controller.phase,'idle');self.assertFalse(f.rpc('start'))
 def test_completed_job_then_second_review_can_cancel_without_new_start(self):
  f=Fixture();f.start();f.installed();f.status={'state':'done','message':'Installed','changed':True};f.controller.poll();self.assertIsNone(f.controller.job)
  f.controller.choose(False);f.controller.review();f.controller.cancel_pending();self.assertTrue(f.controller.pending);self.assertIsNone(f.controller.reviewed);self.assertEqual(len(f.rpc('start')),1)
 def test_orphan_payload_without_registered_package_is_unknown_not_absent(self):
  for leftover in('manifest','module'):
   with self.subTest(leftover=leftover),tempfile.TemporaryDirectory()as temporary:
    root=Path(temporary);manifest=root/'diagnostics.json';module=root/'diagnostics.py';(manifest if leftover=='manifest'else module).write_text('{}')
    f=Fixture();f.reader.payload=PayloadProbe(manifest,module);value=f.reader.read(PILOT);self.assertEqual(value.state,State.UNKNOWN);self.assertFalse(value.installed);self.assertIsNone(value.payload_complete);self.assertIsNone(value.checked)
 def test_ready_status_clears_prior_service_and_payload_reasons(self):
  f=Fixture();f.failure='status';f.controller.load();self.assertIn('unavailable',f.controller.reason);f.failure=None;f.controller.load();self.assertTrue(f.controller.available);self.assertEqual(f.controller.reason,'')
  f.payload.value=None;f.controller.load();self.assertFalse(f.controller.available);self.assertTrue(f.controller.reason);f.payload.value=False;f.controller.load();self.assertTrue(f.controller.available);self.assertEqual(f.controller.reason,'')
 def test_payload_disappearing_during_inspection_is_unknown_not_absent(self):
  with tempfile.TemporaryDirectory()as temporary:
   root=Path(temporary);manifest=root/'diagnostics.json';module=root/'diagnostics.py';manifest.write_text('{}');module.write_text('');manifest.chmod(0o644);module.chmod(0o644);original=Path.lstat
   def protected(path):
    info=original(path);return SimpleNamespace(st_mode=info.st_mode,st_uid=0)
   with patch('pathlib.Path.lstat',protected),patch('win95lx.control_panel.component_runtime.read_manifest',side_effect=FileNotFoundError):self.assertIsNone(PayloadProbe(manifest,module).inspect(PILOT).present)
 def test_payload_rejects_manifest_types_duplicates_and_oversize(self):
  with tempfile.TemporaryDirectory()as temporary:
   root=Path(temporary);manifest=root/'diagnostics.json';module=root/'diagnostics.py';module.write_text('class EventViewer: pass\n');module.chmod(0o644)
   valid={'abi':1,'component':PILOT.component,'programme':PILOT.programme,'package':PILOT.packages[0],'module':PILOT.module,'entry_point':PILOT.entry_point}
   original_lstat=Path.lstat
   def protected(path):
    info=original_lstat(path);return SimpleNamespace(st_mode=info.st_mode,st_uid=0)
   malformed=[json.dumps({**valid,'abi':True}),json.dumps({**valid,'abi':1.0}),json.dumps(valid)[:-1]+',"abi":1}',json.dumps(valid)+' '*17000]
   with patch('pathlib.Path.lstat',protected):
    for payload in malformed:
     manifest.write_text(payload);manifest.chmod(0o644)
     with self.subTest(payload=payload[:30]):self.assertIsNone(PayloadProbe(manifest,module).inspect(PILOT).present)
 def test_payload_manifest_contract_matches_root_frozen_builder(self):
  with tempfile.TemporaryDirectory()as temporary:
   root=Path(temporary);manifest=root/'diagnostics.json';module=root/'diagnostics.py';manifest.write_text(json.dumps({'abi':1,'component':'components.diagnostics','programme':'diagnostics-event-viewer','package':'win95lx-event-viewer','module':'win95lx_optional.diagnostics','entry_point':'EventViewer'}));module.write_text('class EventViewer: pass\n');manifest.chmod(0o644);module.chmod(0o644)
   # Mock only ownership metadata; retain real files/JSON and do not chown host files.
   original_lstat=Path.lstat
   def protected(path):
    info=original_lstat(path);return SimpleNamespace(st_mode=info.st_mode,st_uid=0)
   with patch('pathlib.Path.lstat',protected):
    self.assertTrue(PayloadProbe(manifest,module).inspect(PILOT).present)
    data=json.loads(manifest.read_text());data['module']='wrong.module';manifest.write_text(json.dumps(data));self.assertIsNone(PayloadProbe(manifest,module).inspect(PILOT).present)



class DiagnosticsAdapterTests(unittest.TestCase):
 def backend(self,f):
  original=Catalogue((Component('desktop.other','Other feature','desktop','Not in this pilot'),),(Programme('desktop-enhancements','Desktop Enhancements',(),True),Programme('tools','Other tools',('other-tool',))))
  return DiagnosticsBackend(original,package_client=f,reader=f.reader,poll_interval=0,free_bytes=lambda:1234)
 def test_parent_and_details_pending_cancel_do_not_execute(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);parent=SetupController(backend);parent.load();child=SetupController(backend);child.applied=child.pending=parent.pending;child.set_feature(PILOT.component,True)
  self.assertTrue(child.pending.feature(PILOT.component));self.assertFalse(parent.pending.feature(PILOT.component));child.cancel();self.assertFalse(child.pending.feature(PILOT.component));self.assertFalse(f.rpc('plan'));self.assertFalse(f.rpc('start'))
 def test_details_ok_only_updates_parent_pending_until_confirmed_apply(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);parent=SetupController(backend);parent.load();child=SetupController(backend);child.applied=child.pending=parent.pending;child.set_feature(PILOT.component,True);parent.pending=child.pending
  plan=backend.prepare(parent.pending,parent.applied);self.assertIsInstance(plan,Review);self.assertFalse(f.rpc('start'));backend.discard_prepared();self.assertTrue(parent.pending.feature(PILOT.component));self.assertFalse(f.rpc('start'))
 def test_adapter_apply_requires_review_and_rejects_programme_changes(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True)
  with self.assertRaisesRegex(SetupError,'Prepare and confirm'):controller.apply()
  with self.assertRaisesRegex(SetupError,'Install/Uninstall'):controller.set_programme('tools',True)
  self.assertFalse(f.rpc('start'))
 def test_one_inventory_derives_all_programmes_and_components_same_generation(self):
  f=Fixture();f.raw+='other-tool\t4.0\tinstalled\nunrelated:amd64\t1\tinstalled\nunrelated:i386\t2\tinstalled\n';backend=self.backend(f);value=backend.preferences();self.assertEqual(sum(kind=='read'for kind,_ in f.calls),2);self.assertEqual(value.generation,backend.component_state.generation)
  programme=next(p for p in value.programmes if p.id=='tools');self.assertTrue(programme.installed);self.assertEqual(programme.versions,(('other-tool','4.0'),));self.assertIsNone(value.feature('desktop.other'));self.assertEqual(backend.group_label('diagnostics'),'Diagnostics tools');self.assertIs(backend.package_client,f)
 def test_install_postreadback_updates_existing_controller_contract(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True);backend.prepare(controller.pending,controller.applied);original=f.request
  def complete(**value):
   if value['op']=='poll':f.installed();f.status={'state':'done','message':'Done','changed':True}
   return original(**value)
  f.request=complete;controller.apply();self.assertTrue(controller.applied.feature(PILOT.component));self.assertEqual(controller.applied,controller.pending);self.assertIs(backend.cached,controller.applied);self.assertEqual(len(f.rpc('start')),1)
 def test_failure_carries_actual_partial_snapshot_without_rollback(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True);backend.prepare(controller.pending,controller.applied);original=f.request
  def fail(**value):
   if value['op']=='poll':f.raw+='win95lx-event-viewer\t1.0\thalf-configured\n';f.recovery=True;f.status={'state':'failed','message':'Repair required','changed':False}
   return original(**value)
  f.request=fail
  with self.assertRaises(ComponentTransactionError)as caught:controller.apply()
  self.assertIsNone(caught.exception.observed.feature(PILOT.component));self.assertIs(backend.cached,caught.exception.observed);self.assertFalse(backend.writable);self.assertEqual(len(f.rpc('start')),1);self.assertFalse(any(v.get('install')is False for v in f.rpc('plan')))
 def test_failed_postreadback_clears_component_state_and_cached_snapshot(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True);backend.prepare(controller.pending,controller.applied);original=f.request
  def unavailable(**value):
   if value['op']=='poll':
    def fail(*_args,**_kwargs):raise OSError('Controlled inventory read failure')
    f.reader.run=fail;f.status={'state':'failed','message':'Inspect packages','changed':False}
   return original(**value)
  f.request=unavailable
  with self.assertRaises(ComponentTransactionError)as caught:controller.apply()
  self.assertIsNone(caught.exception.observed);self.assertIsNone(backend.component_state);self.assertIsNone(backend.cached);self.assertFalse(backend.writable)
 def test_explicit_refresh_read_failure_does_not_keep_old_component_state(self):
  f=Fixture();backend=self.backend(f);backend.preferences()
  def fail(*_args,**_kwargs):raise OSError('Controlled failure')
  f.reader.run=fail
  with self.assertRaises(SetupError):backend.preferences(refresh=True)
  self.assertIsNone(backend.component_state);self.assertIsNone(backend.cached);self.assertFalse(backend.writable)
 def test_immediately_terminal_cancel_response_is_not_polled_again(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  import threading
  f=Fixture();backend=self.backend(f);backend.timeout=-1;controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True);backend.prepare(controller.pending,controller.applied);cancel=threading.Event();original=f.request
  def terminal_cancel(**value):
   if value['op']=='poll':cancel.set()
   if value['op']=='cancel':f.status={'state':'cancelled','message':'Cancelled before commit','changed':False}
   return original(**value)
  f.request=terminal_cancel
  with self.assertRaises(ComponentTransactionCancelled)as caught:controller.apply(cancel)
  self.assertFalse(caught.exception.observed.feature(PILOT.component));self.assertEqual(len(f.rpc('poll')),1);self.assertEqual(len(f.rpc('cancel')),1)
 def test_prepare_inventory_read_failure_carries_no_stale_observation(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);owner=SetupController(backend);owner.load();owner.set_feature(PILOT.component,True)
  def fail(*args,**kwargs):raise OSError('Controlled read failure')
  f.reader.run=fail
  with self.assertRaises(ComponentTransactionError)as caught:backend.prepare(owner.pending,owner.applied)
  self.assertIsNone(caught.exception.observed);self.assertIsNone(backend.cached);self.assertIsNone(backend.component_state);self.assertFalse(backend.writable);self.assertFalse(f.rpc('start'))
 def test_empty_plan_does_not_confirm_installed_state_change(self):
  f=Fixture();backend=self.backend(f);before=backend.preferences();pending=replace(before,features=tuple((key,True if key==PILOT.component else value)for key,value in before.features));original=f.request
  def empty(**value):
   response=original(**value)
   if value['op']=='plan':response['changes']=[]
   return response
  f.request=empty
  with self.assertRaisesRegex(ComponentTransactionError,'no changes'):backend.prepare(pending,before)
  self.assertIsNone(backend.prepared);self.assertFalse(f.rpc('start'))
 def test_continuously_changing_inventory_is_readonly(self):
  f=Fixture();original=f.request;count=[0]
  def changing(**value):
   if value['op']=='status':
    count[0]+=1;f.raw+='other-%d\t1\tinstalled\n'%count[0]
   return original(**value)
  f.request=changing;backend=self.backend(f);backend.preferences();self.assertFalse(backend.writable);self.assertIn('changed during inspection',backend.pilot.reason)
 def test_operation_finishing_between_inventory_and_status_is_reobserved(self):
  f=Fixture();backend=self.backend(f);original=f.request
  def finish(**value):
   if value['op']=='catalogue':f.installed()
   return original(**value)
  f.request=finish;observed=backend.preferences();self.assertTrue(observed.feature(PILOT.component));self.assertTrue(backend.component_state.installed);self.assertTrue(backend.writable)
 def test_lost_start_does_not_publish_premature_payload_and_resumes_without_start(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();f.installed();backend=self.backend(f);owner=SetupController(backend);owner.load();owner.set_feature(PILOT.component,False);backend.prepare(owner.pending,owner.applied);f.failure='start'
  with self.assertRaises(ComponentTransactionError)as caught:owner.apply()
  self.assertIsNone(caught.exception.observed);self.assertIsNone(backend.component_state);self.assertFalse(backend.writable)
  f.failure=None;original=f.request
  def complete(**value):
   if value['op']=='poll':f.raw='core-logger\t1.0\tinstalled\n';f.payload.value=False;f.status={'state':'done','message':'Removed','changed':True}
   return original(**value)
  f.request=complete;actual=backend.resume_pending();self.assertFalse(actual.feature(PILOT.component));self.assertFalse(backend.component_state.installed);self.assertEqual(len(f.rpc('start')),1)
 def test_reopened_observer_waits_for_other_job_without_cancelling(self):
  import threading
  f=Fixture();f.started=True;backend=self.backend(f);backend.preferences();self.assertEqual(backend.pilot.phase,'observing');self.assertIsNone(backend.component_state);original=f.request;count=[0]
  def finished(**value):
   if value['op']=='status':
    count[0]+=1
    if count[0]>=2:f.installed();f.status={'state':'done','message':'Installed','changed':True}
   return original(**value)
  f.request=finished;cancel=threading.Event();cancel.set();actual=backend.resume_pending(cancel);self.assertTrue(actual.feature(PILOT.component));self.assertFalse(f.rpc('cancel'));self.assertFalse(f.rpc('start'))
 def test_unresolved_resume_returns_no_capability_or_observed_success(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);owner=SetupController(backend);owner.load();owner.set_feature(PILOT.component,True);backend.prepare(owner.pending,owner.applied);f.failure='start'
  with self.assertRaises(ComponentTransactionError):owner.apply()
  f.failure='lookup'
  with self.assertRaises(ComponentTransactionError)as caught:backend.resume_pending()
  self.assertIsNone(caught.exception.observed);self.assertIsNone(backend.component_state);self.assertFalse(backend.writable);self.assertEqual(len(f.rpc('start')),1)
 def test_lost_reply_keeps_adapter_and_catalogue_disabled_until_lookup(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  f=Fixture();backend=self.backend(f);controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True);backend.prepare(controller.pending,controller.applied);f.failure='start'
  with self.assertRaises(ComponentTransactionError):controller.apply()
  self.assertFalse(backend.writable);self.assertFalse(next(c for c in backend.catalogue.components if c.id==PILOT.component).available)
  f.failure=None;f.started=False;backend.preferences(refresh=True)
  self.assertEqual(backend.pilot.phase,'indeterminate');self.assertFalse(backend.writable)
  backend.pilot.resume_start();backend._cache_state(backend.pilot.applied)
  self.assertTrue(backend.writable);self.assertTrue(next(c for c in backend.catalogue.components if c.id==PILOT.component).available);self.assertEqual(len(f.rpc('start')),1)
 def test_cancel_before_start_leaves_packages_and_parent_actual_unchanged(self):
  from win95lx.control_panel.addremove_preferences import SetupController
  import threading
  f=Fixture();backend=self.backend(f);controller=SetupController(backend);controller.load();controller.set_feature(PILOT.component,True);backend.prepare(controller.pending,controller.applied);cancel=threading.Event();cancel.set()
  with self.assertRaises(ComponentTransactionCancelled)as caught:controller.apply(cancel)
  self.assertFalse(caught.exception.observed.feature(PILOT.component));self.assertFalse(f.rpc('start'))

if __name__=='__main__':unittest.main()

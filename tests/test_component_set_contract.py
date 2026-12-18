import sys,json,tempfile,hashlib,unittest,importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch,Mock
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'src'))
from win95lx.control_panel.component_registry import *
from win95lx.control_panel.component_batch import *
from win95lx.control_panel.component_gate import LaunchGate,Permit
from win95lx.control_panel.setup_components import ComponentState,State,Record

class Environment:
 def __init__(self):
  self.values={DIAGNOSTICS.id:True,CALCULATOR.id:False};self.partial=set();self.calls=[];self.plans={};self.jobs={};self.seq=0;self.lose_start=False;self.foreign=False;self.unstable=False
 def read(self,binding):
  key=binding.component;v=self.values[key];rows=[Record('core-logger','1','installed')]
  for k,s in SPECS.items():
   if self.values[k]or k in self.partial:rows.append(Record(s.package,'1','half-configured'if k in self.partial else'installed'))
  raw=repr(rows);gen=hashlib.sha256(raw.encode()).hexdigest()
  own=tuple(r for r in rows if r.package==binding.packages[0]);part=key in self.partial
  return ComponentState(gen,State.PARTIAL if part else State.INSTALLED if v else State.ABSENT,own,'Partial package.'if part else'',None if part else v,None if part else v,tuple(rows))
 def request(self,**q):
  self.calls.append(q);op=q['op']
  if op=='catalogue':return {'programmes':[{'id':s.programme,'packages':s.binding.packages}for s in SPECS.values()]}
  if op=='status':
   jobs=[{'job':j,**v['status']}for j,v in self.jobs.items()if v['status']['state']in ACTIVE]
   if self.foreign:jobs.append({'job':'f'*48,'state':'installing','message':'Other operation','changed':False})
   return {'active':jobs,'recovery_required':False}
  if op=='plan':
   key=next(k for k,s in SPECS.items()if s.programme==q['programme']);s=SPECS[key];self.seq+=1;token=f'{self.seq:048x}';gen=self.read(s.binding).generation;self.plans[token]=(key,q['install'],gen)
   return {'programme':s.programme,'install':q['install'],'packages':s.binding.packages,'inventory':gen,'token':token,'changes':(('install'if q['install']else'remove',s.package,'1'),)}
  if op=='start':
   key,install,gen=self.plans[q['token']]
   if self.read(SPECS[key].binding).generation!=gen:raise SetupError('Stale generation')
   j=q['token'];self.jobs[j]={'key':key,'install':install,'status':{'state':'queued','message':'Queued','changed':False}}
   if self.lose_start:self.lose_start=False;raise SetupError('Lost Start response')
   return {'job':j}
  if op=='lookup':return {'job':q['token'] if q['token']in self.jobs else None,'recovery_required':False}
  if op=='poll':return self.jobs[q['job']]['status'].copy()
  if op=='cancel':self.jobs[q['job']]['status']={'state':'cancelled','message':'Cancelled','changed':False};return self.jobs[q['job']]['status'].copy()
  raise AssertionError(q)
 def finish(self,*,fail=False,partial=False):
  j=next(reversed(self.jobs));job=self.jobs[j];key=job['key']
  if partial:self.partial.add(key)
  elif not fail:self.values[key]=job['install']
  job['status']={'state':'failed'if fail else'done','message':'Failed'if fail else'Verified','changed':not fail or partial}
 def rpc(self,op):return [q for q in self.calls if q['op']==op]

class BatchTests(unittest.TestCase):
 def setUp(self):self.env=Environment();self.b=ComponentBatch(self.env,self.env)
 def start(self,r):return self.b.start(r,permit=self.b.gate.prepare(self.b.current,r.install))
 def mixed(self):self.b.stage({DIAGNOSTICS.id:False,CALCULATOR.id:True})
 def first_done(self):
  self.mixed();r=self.b.prepare_next();self.start(r);self.env.finish();self.b.poll();self.b.publish(lambda _:None)
 def test_stage_and_review_do_not_start_and_rejection_discards_only_pending(self):
  self.mixed();self.assertEqual(len(self.env.rpc('start')),0);self.b.prepare_next();self.b.discard_review();self.assertTrue(self.env.values[DIAGNOSTICS.id]);self.assertFalse(self.env.values[CALCULATOR.id]);self.assertFalse(self.env.rpc('start'))
 def test_mixed_apply_fresh_review_per_step_and_one_start_each(self):
  self.first_done();first=self.env.rpc('plan')[0];r=self.b.prepare_next();self.assertEqual(len(self.env.rpc('start')),1);self.start(r);self.env.finish();self.b.poll();self.b.publish(lambda _:None);self.assertIsNone(self.b.prepare_next());self.assertEqual(len(self.env.rpc('start')),2);self.assertFalse(self.b.actual[DIAGNOSTICS.id].checked);self.assertTrue(self.b.actual[CALCULATOR.id].checked)
  self.assertNotEqual(self.env.plans[self.env.rpc('start')[0]['token']][2],self.env.plans[self.env.rpc('start')[1]['token']][2])
 def test_repeated_confirm_never_submits_twice(self):
  self.mixed();r=self.b.prepare_next();self.start(r)
  with self.assertRaises(SetupError):self.b.start(r,permit=Permit(self.b.current,r.install))
  self.assertEqual(len(self.env.rpc('start')),1)
 def test_lost_reply_lookup_resumes_without_start_retry(self):
  self.mixed();r=self.b.prepare_next();self.env.lose_start=True
  with self.assertRaises(SetupError):self.start(r)
  self.assertIsNone(self.b.actual);self.env.finish();self.b.resume();self.assertEqual(len(self.env.rpc('start')),1);self.assertEqual(len(self.env.rpc('lookup')),1);self.assertFalse(self.b.actual[DIAGNOSTICS.id].checked)
 def test_second_partial_failure_retains_first_effect_no_rollback(self):
  self.first_done();r=self.b.prepare_next();self.start(r);self.env.finish(fail=True,partial=True)
  with self.assertRaises(BatchFailure)as caught:self.b.poll()
  self.assertFalse(caught.exception.observed[DIAGNOSTICS.id].checked);self.assertIsNone(caught.exception.observed[CALCULATOR.id].checked);self.assertEqual(len(self.env.rpc('start')),2);self.assertFalse(any(q['op']in('restore','rollback')for q in self.env.calls))
 def test_cancel_between_steps_does_not_undo_success_or_start_next(self):
  self.first_done();self.b.cancel();self.assertEqual(self.b.phase,'cancelled');self.assertFalse(self.env.values[DIAGNOSTICS.id]);self.assertFalse(self.env.values[CALCULATOR.id]);self.assertEqual(len(self.env.rpc('start')),1)
 def test_close_first_false_starts_nothing_then_same_review_can_be_confirmed(self):
  self.mixed();r=self.b.prepare_next()
  with self.assertRaises(SetupError):self.b.start(r,permit=Permit(self.b.current,r.install))
  self.assertFalse(self.env.rpc('start'));self.start(r);self.assertEqual(len(self.env.rpc('start')),1)
 def test_cancel_terminal_response_consumed_without_poll_again(self):
  self.mixed();r=self.b.prepare_next();self.start(r)
  with self.assertRaises(BatchFailure):self.b.cancel()
  self.assertEqual(self.b.phase,'publish');self.b.publish(lambda _:None);self.assertEqual(self.b.phase,'cancelled');self.assertFalse(self.env.rpc('poll'))
 def test_commit_cancellation_is_rejected_without_rpc(self):
  self.mixed();r=self.b.prepare_next();self.start(r);j=next(iter(self.env.jobs));self.env.jobs[j]['status']={'state':'installing','message':'Commit','changed':False};self.b.poll()
  with self.assertRaises(SetupError):self.b.cancel()
  self.assertFalse(self.env.rpc('cancel'))
 def test_unknown_id_or_nonboolean_is_never_a_component_choice(self):
  for choices in ({'desktop.future':True},{CALCULATOR.id:1}):
   with self.assertRaises(SetupError):self.b.stage(choices)
  self.assertFalse(self.env.rpc('plan'))
 def test_foreign_job_after_own_done_blocks_capability_publication(self):
  self.mixed();r=self.b.prepare_next();self.start(r);self.env.finish();self.env.foreign=True;self.b.poll();self.assertEqual(self.b.phase,'unresolved');self.assertIsNone(self.b.actual)

class FailureBoundaryTests(unittest.TestCase):
 def test_failed_refresh_clears_previously_known_state(self):
  env=Environment();batch=ComponentBatch(env,env);batch.refresh();self.assertIsNotNone(batch.actual)
  with patch.object(env,'read',side_effect=SetupError('Database unavailable')):
   with self.assertRaises(SetupError):batch.refresh()
  self.assertIsNone(batch.actual)
 def test_new_job_during_second_inventory_pass_blocks_publication(self):
  env=Environment();batch=ComponentBatch(env,env);original=env.read;count=[0]
  def changing(binding):
   count[0]+=1
   if count[0]==4:env.foreign=True
   return original(binding)
  env.read=changing
  with self.assertRaises(SetupError):batch.refresh()
  self.assertIsNone(batch.actual)
 def test_absent_lookup_after_rejected_start_is_failure_not_success(self):
  env=Environment();batch=ComponentBatch(env,env);batch.stage({DIAGNOSTICS.id:False});r=batch.prepare_next();old=env.request
  def expired(**q):
   if q['op']=='start':env.calls.append(q);raise SetupError('Expired confirmation')
   return old(**q)
  env.request=expired
  with self.assertRaises(SetupError):batch.start(r,permit=batch.gate.prepare(DIAGNOSTICS.id,False))
  with self.assertRaises(BatchFailure):batch.resume()
  self.assertTrue(batch.actual[DIAGNOSTICS.id].checked);self.assertEqual(len(env.rpc('start')),1)
 def test_payload_version_change_requires_restart(self):
  env=Environment();factory=type('EventViewer',(),{'__module__':DIAGNOSTICS.module});runtime=RegistryRuntime(reader=lambda _:json.dumps(DIAGNOSTICS.capability).encode(),importer=lambda _:SimpleNamespace(EventViewer=factory))
  state=env.read(DIAGNOSTICS.binding);runtime.refresh({DIAGNOSTICS.id:state},frozenset((DIAGNOSTICS.id,)));self.assertIs(runtime.factory(DIAGNOSTICS.id),factory)
  from dataclasses import replace
  changed=replace(state,records=(Record(DIAGNOSTICS.package,'2','installed'),));runtime.refresh({DIAGNOSTICS.id:changed},frozenset((DIAGNOSTICS.id,)))
  with self.assertRaisesRegex(ComponentUnavailable,'restart'):runtime.factory(DIAGNOSTICS.id)

class GateTests(unittest.TestCase):
 def test_actual_open_window_vetoes_before_permit_and_new_launch_is_blocked(self):
  windows={'calc':object()};gate=LaunchGate(windows)
  with self.assertRaises(SetupError):gate.prepare(CALCULATOR.id,False)
  windows.clear();permit=gate.prepare(CALCULATOR.id,False)
  with self.assertRaises(SetupError):gate.assert_launch(CALCULATOR.id)
  gate.consume(permit,CALCULATOR.id,False)
  with self.assertRaises(SetupError):gate.consume(permit,CALCULATOR.id,False)
 def test_worker_cannot_issue_close_first_permit(self):
  import threading
  gate=LaunchGate({});errors=[]
  def worker():
   try:gate.prepare(CALCULATOR.id,False)
   except Exception as e:errors.append(e)
  t=threading.Thread(target=worker);t.start();t.join();self.assertIsInstance(errors[0],RuntimeError)
 def test_worker_terminal_holds_launch_until_main_publication_and_retry(self):
  env=Environment();gate=LaunchGate({});batch=ComponentBatch(env,env,gate);batch.stage({DIAGNOSTICS.id:False});review=batch.prepare_next();permit=gate.prepare(DIAGNOSTICS.id,False);batch.start(review,permit=permit);env.finish();batch.poll()
  self.assertEqual(batch.phase,'publish')
  with self.assertRaises(SetupError):gate.assert_launch(DIAGNOSTICS.id)
  with self.assertRaises(RuntimeError):batch.publish(lambda _:(_ for _ in ()).throw(RuntimeError('publisher unavailable')))
  with self.assertRaises(SetupError):gate.assert_launch(DIAGNOSTICS.id)
  seen=[];batch.publish(lambda actual:seen.append(actual[DIAGNOSTICS.id].checked));self.assertEqual(seen,[False]);gate.assert_launch(DIAGNOSTICS.id)
 def test_runtime_cached_factory_is_blocked_while_change_is_unpublished(self):
  env=Environment();gate=LaunchGate({});factory=type('EventViewer',(),{'__module__':DIAGNOSTICS.module})
  runtime=RegistryRuntime(reader=lambda _:json.dumps(DIAGNOSTICS.capability).encode(),importer=lambda _:SimpleNamespace(EventViewer=factory),gate=gate)
  runtime.refresh({DIAGNOSTICS.id:env.read(DIAGNOSTICS.binding)},frozenset((DIAGNOSTICS.id,)));self.assertIs(runtime.factory(DIAGNOSTICS.id),factory)
  batch=ComponentBatch(env,env,gate);batch.stage({DIAGNOSTICS.id:False});r=batch.prepare_next();batch.start(r,permit=gate.prepare(DIAGNOSTICS.id,False));env.finish();batch.poll()
  with self.assertRaises(SetupError):runtime.factory(DIAGNOSTICS.id)
  batch.publish(lambda actual:runtime.refresh(actual,frozenset((DIAGNOSTICS.id,))))
  with self.assertRaises(ComponentUnavailable):runtime.factory(DIAGNOSTICS.id)

class ReservationTests(unittest.TestCase):
 def test_both_registered_packages_reserved_from_local_deb_paths(self):
  from win95lx.control_panel.package_service import COMPONENT_PACKAGES
  from win95lx.control_panel.local_installer import LocalInstaller
  for spec in SPECS.values():
   self.assertEqual(COMPONENT_PACKAGES[spec.package],spec.programme)
   for name in (spec.package,spec.package+':amd64'):
    with self.assertRaises(SetupError):LocalInstaller.reject_components(object(),(name,))
 def test_generic_programme_plan_cannot_bypass_component_reservation(self):
  from win95lx.control_panel.package_service import PackageEngine
  from win95lx.control_panel.addremove_preferences import Catalogue,Programme
  run=Mock(return_value=SimpleNamespace(returncode=0,stdout='Inst win95lx-calculator (1 local [all])\n',stderr=''))
  engine=PackageEngine(Catalogue((),(Programme('generic','Calculator',('win95lx-calculator',)),)),run=run);engine.inventory=Mock(return_value='inventory')
  with self.assertRaisesRegex(SetupError,'Windows Setup'):engine.plan('generic',True)
  self.assertFalse(engine.plans);self.assertFalse(engine.jobs);self.assertEqual(run.call_count,1);self.assertIn('-s',run.call_args.args[0])

class PayloadReaderTests(unittest.TestCase):
 def test_original_reader_uses_correct_fixed_payload_for_both_packages(self):
  import stat
  from win95lx.control_panel.component_payload import inventory_reader
  with tempfile.TemporaryDirectory()as td:
   root=Path(td);module_root=root/'modules';manifest_root=root/'manifests';manifest_root.mkdir();(module_root/'win95lx_optional').mkdir(parents=True)
   for spec in SPECS.values():
    (manifest_root/(spec.id.split('.')[-1]+'.json')).write_text(json.dumps(spec.capability));(module_root/'win95lx_optional'/(spec.module.split('.')[-1]+'.py')).write_text('payload')
   run=Mock(return_value=SimpleNamespace(returncode=0,stdout='win95lx-event-viewer\t1\tinstalled\nwin95lx-calculator\t1\tinstalled\n'))
   reader=inventory_reader(run=run,manifest_root=manifest_root,module_root=module_root);real_lstat=Path.lstat
   def protected(path):
    result=real_lstat(path)
    if path.is_file():return SimpleNamespace(st_mode=stat.S_IFREG|0o644,st_uid=0)
    return result
   # UID/mode are mocked only; no file ownership or host package state changes.
   with patch.object(Path,'lstat',protected):
    states=[reader.read(spec.binding)for spec in SPECS.values()]
    self.assertTrue(all(s.checked is True for s in states));self.assertEqual(states[0].generation,states[1].generation)
    (manifest_root/'calculator.json').write_text(json.dumps({**CALCULATOR.capability,'entry_point':'EventViewer'}))
    self.assertIsNone(reader.read(CALCULATOR.binding).checked)
   self.assertEqual(run.call_count,3)
 def test_unreviewed_binding_has_no_payload_probe(self):
  from win95lx.control_panel.component_payload import RegistryPayloadProbe
  from dataclasses import replace
  with patch.object(Path,'exists',side_effect=AssertionError('unreviewed path read')):
   self.assertIsNone(RegistryPayloadProbe().inspect(replace(CALCULATOR.binding,module='other.module')).present)

class RuntimeTests(unittest.TestCase):
 def setUp(self):self.env=Environment();self.env.values[CALCULATOR.id]=True
 def test_legacy_receipt_grants_only_existing_diagnostics_adoption(self):
  old=json.dumps({'schema':1,'component':DIAGNOSTICS.id,'adopted':True}).encode();self.assertEqual(parse_adoption(old),frozenset((DIAGNOSTICS.id,)));self.assertEqual(parse_adoption(None),frozenset())
  for bad in ({'schema':1,'component':CALCULATOR.id,'adopted':True},{'schema':2,'adopted':['unreviewed']},{'schema':2,'adopted':[CALCULATOR.id,CALCULATOR.id]}):
   with self.assertRaises(ValueError):parse_adoption(json.dumps(bad).encode())
 def test_strict_metadata_module_abi_duplicate_and_core_alias_rejected(self):
  for spec in SPECS.values():
   for patcher in ({'module':'arbitrary.module'},{'abi':True},{'entry_point':'build_window'}):
    with self.assertRaises(ValueError):validate_capability(spec.id,json.dumps({**spec.capability,**patcher}).encode())
  with self.assertRaises(ValueError):validate_capability(CALCULATOR.id,b'{"abi":1,"abi":1}')
  reader=Mock(return_value=json.dumps(CALCULATOR.capability).encode());factory=type('CalculatorAdapter',(),{'__module__':'win95lx.apps.calculator'})
  runtime=RegistryRuntime(reader=reader,importer=lambda _:SimpleNamespace(CalculatorAdapter=factory));states={CALCULATOR.id:self.env.read(CALCULATOR.binding)};self.assertIsNone(runtime.refresh(states,frozenset((CALCULATOR.id,)))[CALCULATOR.id].available)
 def test_actual_staged_adapter_wraps_builder_and_payload_removal_blocks_cached_factory(self):
  with tempfile.TemporaryDirectory()as td:
   root=Path(td)
   builder_spec=importlib.util.spec_from_file_location('calculator_package_builder',BASE/'dev/build_calculator_deb.py');builder=importlib.util.module_from_spec(builder_spec);builder_spec.loader.exec_module(builder)
   builder.build(BASE/'src',root/'package')
   source=root/'package/stage/usr/lib/python3/dist-packages/win95lx_optional/calculator.py';module_path=root/'calculator.py';module_path.write_bytes(source.read_bytes());manifest=root/'calculator.json';manifest.write_text(json.dumps(CALCULATOR.capability));imports=[]
   def importer(name):
    imports.append(name);self.assertEqual(name,CALCULATOR.module);spec=importlib.util.spec_from_file_location(name,module_path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);module.build_window=Mock(return_value='constructed-calculator');return module
   runtime=RegistryRuntime(root,importer=importer);states={CALCULATOR.id:self.env.read(CALCULATOR.binding)};runtime.refresh(states,frozenset((CALCULATOR.id,)));self.assertEqual(runtime.create(CALCULATOR.id),'constructed-calculator')
   with patch('builtins.open',side_effect=AssertionError('per-click open')),patch.object(Path,'open',side_effect=AssertionError('per-click probe')):
    for _ in range(20):self.assertEqual(runtime.create(CALCULATOR.id),'constructed-calculator')
   self.assertEqual(len(imports),1);manifest.unlink();module_path.unlink();self.env.values[CALCULATOR.id]=False;runtime.refresh({CALCULATOR.id:self.env.read(CALCULATOR.binding)},frozenset((CALCULATOR.id,)))
   with self.assertRaises(ComponentUnavailable):runtime.factory(CALCULATOR.id)
 def test_missing_new_calculator_adoption_keeps_legacy_route_explicit(self):
  runtime=RegistryRuntime();runtime.load({},frozenset((DIAGNOSTICS.id,)));self.assertTrue(runtime.snapshot[CALCULATOR.id].legacy_allowed);self.assertFalse(runtime.snapshot[DIAGNOSTICS.id].legacy_allowed)
  with self.assertRaises(ComponentUnavailable):runtime.factory(CALCULATOR.id)

if __name__=='__main__':unittest.main()

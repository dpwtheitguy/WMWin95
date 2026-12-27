"""Private two-leaf Setup adapter; sequential reviewed jobs, no atomicity claim."""
from dataclasses import dataclass,replace
from types import SimpleNamespace,MappingProxyType
from win95lx.control_panel.addremove_preferences import (SetupBackend,SetupError,Catalogue,Component,Programme,SetupSnapshot)
from win95lx.control_panel.component_registry import SPECS
from win95lx.control_panel.component_batch import ComponentBatch,BatchFailure
from win95lx.control_panel.component_gate import LaunchGate

@dataclass(frozen=True)
class StepReview:
 component:str
 label:str
 index:int
 total:int
 inner:object
 @property
 def install(self):return self.inner.install
 @property
 def changes(self):return self.inner.changes
 @property
 def generation(self):return self.inner.generation

class ComponentSetBackend(SetupBackend):
 component_set_supported=True
 def __init__(self,reader,client,windows,*,poll_interval=.05,gate=None,catalogue=None):
  self.base_catalogue=catalogue;self.programmes=();self.reader=reader;self.client=client;self.gate=gate or LaunchGate(windows);self.batch=ComponentBatch(reader,client,self.gate);self.poll_interval=poll_interval;self.package_client=client if catalogue is not None else None;self.cached=None;self.actual_components=None;self.registered=set();self.completed=0;self.total=0;self.review=None;self.last_status=None
  self.read_only_reason=''
  self.service=SimpleNamespace(reason='The component installer service is unavailable.');self.catalogue=self._catalogue()
 @property
 def component_groups(self):return {s.programme:s.group for s in SPECS.values()}
 def _catalogue(self):
  pilot=Catalogue(tuple(Component(k,s.label,s.group,('Standard calculator; Scientific mode is not implemented.'if s.kind=='calc'else'View collected events; logging and stored data are retained.'),k in self.registered and not self.read_only_reason,self.read_only_reason or(''if k in self.registered else self.service.reason),'package_bound','session_restart',s.binding.packages)for k,s in sorted(SPECS.items(),key=lambda item:item[1].group=='diagnostics')),tuple(Programme(s.programme,s.label,s.binding.packages)for s in SPECS.values())).validate()
  if self.base_catalogue is None:return pilot
  components=tuple(replace(c,available=False,reason=c.reason or 'This setting is not connected to the component installer.')for c in self.base_catalogue.components if c.id not in SPECS)
  programmes={p.id:p for p in (*self.base_catalogue.programmes,*self.programmes,*pilot.programmes)}
  return Catalogue(components+pilot.components,tuple(programmes.values())).validate()
 def group_label(self,group):return {'accessories':'Accessories','diagnostics':'Diagnostics tools'}.get(group,group.title())
 @property
 def writable(self):return bool(self.registered)and not self.read_only_reason
 @property
 def needs_publication(self):return self.batch.phase=='publish'
 @property
 def needs_observation(self):return self.batch.phase in ('running','unresolved')
 @property
 def can_cancel(self):
  if self.batch.current is None:return True
  return self.batch.controllers[self.batch.current].phase!='installing'
 def _snapshot(self,states):
  from win95lx.control_panel.setup_components import programmes_from_records
  generation=next(iter(states.values())).generation
  self.actual_components=states
  self.cached=SetupSnapshot(programmes_from_records(self.catalogue,next(iter(states.values())).all_records),tuple((c.id,states[c.id].checked if c.id in states else None)for c in self.catalogue.components),generation,0)
  return self.cached
 def preferences(self,refresh=False):
  if self.cached is not None and not refresh:return self.cached
  self.cached=None;self.actual_components=None
  values=self.client.request(op='catalogue')['programmes']
  from win95lx.control_panel.package_service import registry
  self.programmes=registry({'schema':1,'peer_uid':1000,'programmes':values}).programmes
  self.registered={k for k,s in SPECS.items()if sum(p.get('id')==s.programme and tuple(p.get('packages',()))==s.binding.packages for p in values)==1}
  states=self.batch.refresh(allow_recovery=True)
  self.read_only_reason='A previous installation requires repair. Installed programs can be viewed, but changes are unavailable until recovery is verified.'if self.batch.recovery_required else ''
  self.service.reason=self.read_only_reason or'The component installer service is unavailable.'
  self.catalogue=self._catalogue();return self._snapshot(states)
 def component_reason(self,key):
  if self.read_only_reason:return self.read_only_reason
  state=self.actual_components.get(key) if self.actual_components is not None else None
  return state.reason if state is not None and state.reason else 'Installed component state is unknown or incomplete. Refresh or repair it.'
 def validate_changes(self,before,pending):
  features,programmes=super().validate_changes(before,pending)
  if programmes:raise SetupError('Use Windows Setup for component changes.')
  if any(k not in SPECS for k,_ in features):raise SetupError('Unreviewed component choice.')
  return features,()
 def begin(self,pending,before):
  features,_=self.validate_changes(before,pending);current=self.preferences(True)
  if current!=before:raise SetupError('Installed components changed. Review actual state again.')
  self.batch.stage(dict(features));self.completed=0;self.total=len(features);self.review=None
 def next_review(self):
  inner=self.batch.prepare_next()
  if inner is None:self.review=None;return None
  spec=SPECS[self.batch.current];self.review=StepReview(spec.id,spec.label,self.completed+1,self.total,inner);return self.review
 def permit(self,review):
  if review is not self.review:raise SetupError('Stale component review.')
  return self.gate.prepare(review.component,review.install)
 def start_step(self,review,permit):
  if review is not self.review:raise SetupError('Stale component review.')
  return self.batch.start(review.inner,permit=permit)
 def observe_step(self,cancel=None):
  if cancel is not None and cancel.is_set()and self.batch.phase=='running'and self.can_cancel:result=self.batch.cancel()
  else:result=self.batch.resume()if self.batch.phase=='unresolved'else self.batch.poll()
  self.last_status=result;return result
 def publish_step(self,publisher):
  succeeded=self.batch.after_publish=='between'
  def publish(states):
   self._snapshot(states);publisher(states)
  self.batch.publish(publish)
  if succeeded:self.completed+=1
  return self.cached
 def discard_review(self):
  self.batch.discard_review();self.review=None
  return self._snapshot(self.batch.actual)
 def apply(self,*args,**kwargs):raise SetupError('Two-component Apply requires the reviewed step coordinator.')

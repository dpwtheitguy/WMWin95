"""Private non-atomic coordinator; each programme job needs its own fresh review."""
from types import MappingProxyType
from win95lx.control_panel.addremove_preferences import SetupError
from win95lx.control_panel.setup_components import PilotController,ACTIVE,TERMINAL
from win95lx.control_panel.component_registry import SPECS
from win95lx.control_panel.component_gate import LaunchGate

class BatchFailure(SetupError):
 def __init__(self,message,observed):super().__init__(message);self.observed=observed

class ComponentBatch:
 def __init__(self,reader,client,gate=None):
  self.reader=reader;self.client=client;self.gate=gate or LaunchGate({});self.after_publish=None;self.actual=None;self.recovery_required=False;self.desired={};self.phase='idle';self.current=None;self.review=None;self.submitted=False;self.controllers={k:PilotController(reader,client,s.binding)for k,s in SPECS.items()}
 def refresh(self,*,allow_recovery=False):
  self.actual=None
  status=self.client.request(op='status')
  if not isinstance(status,dict)or type(status.get('recovery_required'))is not bool or not isinstance(status.get('active'),list):self.actual=None;raise SetupError('Invalid global installer status.')
  if status['active'] or status['recovery_required'] and not allow_recovery:self.actual=None;raise SetupError('Installer is busy or requires recovery.')
  states={k:self.reader.read(s.binding)for k,s in SPECS.items()}
  status2=self.client.request(op='status');verify={k:self.reader.read(s.binding)for k,s in SPECS.items()};status3=self.client.request(op='status')
  if status2!=status or status3!=status or states!=verify or len({s.generation for s in states.values()})!=1:self.actual=None;raise SetupError('Component inventory is not stable.')
  self.recovery_required=status['recovery_required']
  self.actual=MappingProxyType(states);return self.actual
 def stage(self,choices):
  if self.phase not in ('idle','done','failed','cancelled'):raise SetupError('Finish or cancel the existing batch first.')
  if not isinstance(choices,dict)or any(k not in SPECS or type(v)is not bool for k,v in choices.items()):raise SetupError('Only reviewed component boolean choices are supported.')
  self.refresh()
  if any(self.actual[k].checked is None for k in choices):raise SetupError('Unknown components cannot be changed.')
  self.desired=dict(choices);self.phase='between';self.current=None
 def prepare_next(self):
  if self.phase!='between':raise SetupError('The existing job must settle before another review.')
  self.refresh();remaining=[k for k in SPECS if k in self.desired and self.actual[k].checked!=self.desired[k]]
  if not remaining:self.phase='done';return None
  self.current=remaining[0];p=self.controllers[self.current];p.load();p.choose(self.desired[self.current]);self.review=p.review();self.submitted=False;self.phase='review';return self.review
 def discard_review(self):
  if self.phase!='review':raise SetupError('Only an unsubmitted review can be discarded.')
  self.controllers[self.current].cancel_pending();self.gate.published(self.current);self.review=None;self.current=None;self.phase='cancelled'
 def start(self,review,*,permit):
  # One-use permit is issued after GTK confirmation; worker never calls GTK.

  if self.phase!='review'or review is not self.review or self.submitted:raise SetupError('This review has already been submitted or is stale.')
  self.gate.consume(permit,self.current,review.install)
  self.submitted=True;self.phase='running';self.actual=None
  try:return self.controllers[self.current].start()
  except SetupError:self.phase='unresolved';raise
 def _consume(self,status):
  if status.state in ACTIVE:self.phase='running';return status
  if status.state=='observing':self.actual=None;self.phase='unresolved';return status
  if status.state not in TERMINAL:self.actual=None;self.phase='unresolved';raise SetupError('Unresolved component job.')
  try:self.refresh()
  except SetupError:self.actual=None;self.phase='unresolved';raise
  self.phase='publish';self.after_publish='between'if status.state=='done'else'cancelled'if status.state=='cancelled'else'failed'
  if status.state=='done':return status
  raise BatchFailure(status.message,self.actual)
 def poll(self):
  if self.phase not in ('running','unresolved'):raise SetupError('No submitted job to observe.')
  try:return self._consume(self.controllers[self.current].poll())
  except BatchFailure:raise
  except SetupError:self.actual=None;self.phase='unresolved';raise
 def resume(self):
  if self.phase!='unresolved':raise SetupError('No unresolved job to resume.')
  p=self.controllers[self.current]
  try:
   status=p.resume_start() if p.start_token is not None else None
   if status is not None:return self._consume(status)
   p.refresh_observed()
   if p.phase in ('failed','cancelled'):
    self.refresh();self.after_publish=p.phase;self.phase='publish';raise BatchFailure(p.reason,self.actual)
   if p.phase!='idle':raise SetupError('Operation still unresolved.')
   # A lost operation record is not proof this confirmed job succeeded.
   self.refresh();self.phase='publish';self.after_publish='failed';raise BatchFailure('Installer no longer reports the confirmed job; actual state refreshed.',self.actual)
  except BatchFailure:raise
  except SetupError:self.actual=None;self.phase='unresolved';raise
 def publish(self,publisher):
  self.gate.check_thread()
  if self.phase!='publish'or self.actual is None:raise SetupError('No stable outcome ready for publication.')
  publisher(self.actual)  # On failure retain the launch guard; retry publication.
  self.gate.published(self.current);self.current=None;self.review=None;self.phase=self.after_publish;self.after_publish=None
 def cancel(self):
  if self.phase=='review':return self.discard_review()
  if self.phase=='between':self.phase='cancelled';return
  if self.phase!='running':raise SetupError('Resolve status before cancellation.')
  p=self.controllers[self.current]
  if p.phase=='installing':raise SetupError('The package commit cannot be cancelled.')
  return self._consume(p.cancel_job())

"""Windows Setup pilot: package truth, not preference-backed checkboxes.

All methods doing I/O run on the existing applet worker, never in draw handlers.
Only the registered programme is requested; this adapter never constructs apt.
"""
from dataclasses import dataclass,field
from enum import Enum
from pathlib import Path
import hashlib,json,re,stat,subprocess
from win95lx.control_panel.addremove_preferences import SetupError,Programme,identifier
from win95lx.control_panel.package_service import PackageClient

class State(str,Enum):
 ABSENT='absent';INSTALLED='installed';PARTIAL='partial';UNKNOWN='unknown'
@dataclass(frozen=True)
class Binding:
 component:str='components.diagnostics'
 programme:str='diagnostics-event-viewer'
 label:str='Diagnostics tools'
 packages:tuple=('win95lx-event-viewer',)
 module:str='win95lx_optional.diagnostics'
 entry_point:str='EventViewer'
 def validate(self):
  identifier(self.component);Programme(self.programme,self.label,self.packages).validate()
  if not self.packages or len(set(self.packages))!=len(self.packages):raise SetupError('Invalid component package mapping.')
  return self
PILOT=Binding().validate()
@dataclass(frozen=True)
class Payload:
 present:bool|None
 reason:str=''
@dataclass(frozen=True)
class Record:
 package:str
 version:str
 status:str
@dataclass(frozen=True)
class ComponentState:
 generation:str
 state:State
 records:tuple
 reason:str=''
 installed:bool|None=None
 payload_complete:bool|None=None
 all_records:tuple=()
 @property
 def status(self):return self.state.value
 @property
 def checked(self):return True if self.state==State.INSTALLED else False if self.state==State.ABSENT else None

Snapshot=ComponentState

class PayloadProbe:
 """No imports; verify package-owned capability metadata and module file."""
 def __init__(self,manifest=Path('/usr/share/win95lx/components/diagnostics.json'),module=Path('/usr/lib/python3/dist-packages/win95lx_optional/diagnostics.py')):self.manifest,self.module=Path(manifest),Path(module)
 def inspect(self,binding):
  try:
   present=tuple(path.exists()or path.is_symlink()for path in(self.manifest,self.module))
   if not any(present):return Payload(False)
   if not all(present):return Payload(None,'The optional component payload is incomplete.')
   for path in(self.manifest,self.module):
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode)or info.st_uid!=0 or info.st_mode&0o022:return Payload(None,'The optional component files are not protected.')
   from win95lx.control_panel.component_runtime import read_manifest,validate_manifest
   expected={'abi':1,'component':binding.component,'programme':binding.programme,'package':binding.packages[0],'module':binding.module,'entry_point':binding.entry_point}
   validate_manifest(read_manifest(self.manifest),expected)
   return Payload(True)
  except FileNotFoundError:return Payload(None,'The optional component payload is incomplete.')
  except(OSError,ValueError):return Payload(None,'The optional component payload could not be verified.')

class InventoryReader:
 def __init__(self,run=None,payload=None):self.run=run or subprocess.run;self.payload=payload or PayloadProbe()
 def read(self,binding):
  # Exact bytes/format match PackageEngine.inventory, covering the full DB.
  try:result=self.run(['/usr/bin/dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Status}\n'],capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=15,env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C','DEBIAN_FRONTEND':'noninteractive'})
  except(OSError,subprocess.TimeoutExpired)as error:raise SetupError('Installed component information is unavailable.')from error
  if result.returncode:raise SetupError('Installed component information is unavailable.')
  generation=hashlib.sha256(result.stdout.encode()).hexdigest();rows=[];all_rows=[]
  for line in result.stdout.splitlines():
   fields=line.split('\t')
   if len(fields)!=3 or not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?',fields[0])or not fields[1] and fields[2]!='not-installed' or fields[2]not in('not-installed','config-files','half-installed','unpacked','half-configured','triggers-awaited','triggers-pending','installed'):raise SetupError('Installed component information is incomplete.')
   record=Record(*fields);all_rows.append(record)
   if fields[0].split(':')[0]in binding.packages:rows.append(record)
  payload=self.payload.inspect(binding);groups={name:[r for r in rows if r.package.split(':')[0]==name]for name in binding.packages}
  ambiguous=any(len([r for r in group if r.status=='installed'])>1 for group in groups.values())
  transitional=any(r.status not in('installed','not-installed','config-files')for r in rows)
  installed=all(any(r.status=='installed'for r in group)for group in groups.values())
  absent=all(not any(r.status=='installed'for r in group)for group in groups.values())
  package_state=None if ambiguous or transitional else True if installed else False if absent else None
  def observed(state,reason=''):return Snapshot(generation,state,tuple(rows),reason,package_state,payload.present,tuple(all_rows))
  if payload.present is None:return observed(State.UNKNOWN,payload.reason or'The optional component payload could not be verified.')
  if ambiguous:return observed(State.UNKNOWN,'Architecture-specific component registration is required.')
  if transitional:return observed(State.PARTIAL,'Package configuration is incomplete; inspect the package manager before continuing.')
  if installed and payload.present:return observed(State.INSTALLED)
  if absent and not payload.present:return observed(State.ABSENT)
  return observed(State.PARTIAL,'The installed package and optional viewer payload disagree.')

@dataclass(frozen=True)
class Review:
 token:str=field(repr=False)
 generation:str
 install:bool
 changes:tuple
@dataclass(frozen=True)
class Job:
 state:str
 message:str
 changed:bool
ACTIVE=frozenset(('queued','downloading','installing'))
TERMINAL=frozenset(('done','failed','cancelled'))
def job_response(value):
 if not isinstance(value,dict)or not isinstance(value.get('state'),str)or value['state']not in ACTIVE|TERMINAL or not isinstance(value.get('message'),str)or type(value.get('changed'))is not bool:raise SetupError('The installer returned an invalid job status.')
 return Job(value['state'],value['message'],value['changed'])

class PilotController:
 def __init__(self,reader,client=None,binding=PILOT):
  self.reader=reader;self.client=client or PackageClient();self.binding=binding.validate();self.applied=None;self.pending=None;self.reviewed=None;self.job=None;self.start_token=None;self.phase='idle';self.available=False;self.registered=False;self.reason='';self.observed=();self.recovery=False;self._desired=None
  self._deferred_result=None
 def _status(self):
  value=self.client.request(op='status')
  if not isinstance(value,dict)or type(value.get('recovery_required'))is not bool or not isinstance(value.get('active'),list)or len(value['active'])>128:raise SetupError('Installer status is invalid.')
  jobs=[]
  for row in value['active']:
   if not isinstance(row,dict)or not isinstance(row.get('job'),str)or not re.fullmatch('[0-9a-f]{48}',row['job'])or job_response(row).state not in ACTIVE:raise SetupError('Active installer status is invalid.')
   jobs.append((row['job'],job_response(row)))
  if len({ident for ident,_ in jobs})!=len(jobs):raise SetupError('Duplicate active installer jobs.')
  self.observed=tuple(jobs);self.recovery=value['recovery_required'];self.available=self.registered and not self.recovery and not jobs and self.applied is not None and self.applied.checked is not None and self.phase not in ACTIVE|{'starting','cancelling','indeterminate','observing'}
  if self.recovery:self.reason='A previous package operation requires repair. Installed state is read-only.'
  elif jobs:self.reason='Another package operation is in progress. Wait for its actual status.'
  elif self.phase in ACTIVE|{'starting','cancelling','indeterminate','observing'}:self.reason='Installation is unresolved. Resume status before changing components.'
  elif self.applied and self.applied.checked is None:self.reason=self.applied.reason
  elif not self.registered:self.reason='This optional component is not registered with the installer.'
  else:self.reason=''
  return value
 def load(self):
  self.applied=self.reader.read(self.binding);self.pending=self.applied.checked;self.reviewed=None
  try:
   values=self.client.request(op='catalogue')['programmes'];matches=[p for p in values if p.get('id')==self.binding.programme]
   self.registered=len(matches)==1 and tuple(matches[0].get('packages',()))==self.binding.packages
   self._status()
   verified=self.reader.read(self.binding)
   if verified!=self.applied:
    self.applied=verified;self.pending=verified.checked;self._status()
    if self.reader.read(self.binding)!=verified:self.available=False;self.reason='Installed components changed during inspection. Refresh before changing them.'
   if self.observed and self.job is None:self.phase='observing'
  except(SetupError,KeyError,TypeError,AttributeError):self.available=False;self.reason='The component installer service is unavailable. Installed state remains read-only.'
  return self.applied
 def choose(self,installed):
  if type(installed)is not bool:raise SetupError('Invalid component choice.')
  if self.phase in ACTIVE|{'starting','cancelling','indeterminate','observing'}:raise SetupError('An installation may still be in progress.')
  if not self.available:raise SetupError(self.reason)
  if self.applied is None or self.applied.checked is None:raise SetupError('Inspect the incomplete or unknown component state before changing it.')
  self.pending=installed;self.reviewed=None
 def cancel_pending(self):
  if self.phase in ACTIVE|{'starting','cancelling','indeterminate','observing'}:raise SetupError('Wait for the current installation status before closing.')
  self.pending=self.applied.checked;self.reviewed=None
  if self.phase!='observing':self.phase='idle'
 def review(self):
  if self.applied is None or self.pending is None:raise SetupError('Component information is not ready.')
  if self.pending==self.applied.checked:return None
  self._status()
  if not self.available:raise SetupError(self.reason)
  if self.phase in ACTIVE|{'starting','cancelling','indeterminate','observing'}:raise SetupError('An installation may still be in progress.')
  current=self.reader.read(self.binding)
  if current!=self.applied:
   self.applied=current;self.pending=current.checked;self.reviewed=None;raise SetupError('Installed components changed. Review the refreshed state and try again.')
  value=self.client.request(op='plan',programme=self.binding.programme,install=self.pending)
  if not isinstance(value,dict)or value.get('programme')!=self.binding.programme or type(value.get('install'))is not bool or value['install']!=self.pending or not isinstance(value.get('packages'),(tuple,list))or tuple(value['packages'])!=self.binding.packages or value.get('inventory')!=current.generation or not isinstance(value.get('token'),str)or not re.fullmatch('[0-9a-f]{48}',value['token']):raise SetupError('The installer returned a mismatched component plan.')
  if not isinstance(value.get('changes'),(tuple,list)):raise SetupError('The component plan has invalid changes.')
  changes=[]
  for row in value['changes']:
   if not isinstance(row,(tuple,list))or len(row)!=3 or row[0]!=('install'if self.pending else'remove')or not all(isinstance(v,str)and v for v in row)or not self.pending and row[1]not in self.binding.packages:raise SetupError('The component plan contains an unsupported change.')
   changes.append(tuple(row))
  if not changes:raise SetupError('The component plan contains no changes despite the requested installed-state change. Refresh and review again.')
  self.reviewed=Review(value['token'],current.generation,self.pending,tuple(changes));self.phase='review';return self.reviewed
 def start(self):
  if self.phase!='review'or self.reviewed is None:raise SetupError('Review the component change first.')
  if self.reader.read(self.binding)!=self.applied:self.reviewed=None;self.phase='idle';raise SetupError('Installed components changed after confirmation. Review again.')
  self.start_token=self.reviewed.token;self._desired=self.reviewed.install;self.reviewed=None;self.phase='starting';self.available=False
  try:
   result=self.client.request(op='start',token=self.start_token);job=result.get('job','')
   if not re.fullmatch('[0-9a-f]{48}',job):raise SetupError('Invalid job identifier.')
  except(SetupError,AttributeError,TypeError):
   self.phase='indeterminate';self.reason='The start result is unknown. Look up its status; do not retry automatically.';raise SetupError(self.reason)
  self.job=job;self.phase='queued';return job
 def _observe(self,value):
  status=job_response(value);self.phase=status.state;self.reason=status.message
  if status.state in ACTIVE:self.available=False
  if status.state in TERMINAL:
   try:
    self.applied=self.reader.read(self.binding);self.pending=self.applied.checked;self._status()
    unsettled=bool(self.observed)or self.reader.read(self.binding)!=self.applied
   except SetupError:self.phase='indeterminate';raise
   self.last_job=self.job;self.job=None;self.start_token=None
   if unsettled:
    # Our job is over. The new job is foreign and must never receive our
    # Cancel. Preserve the original outcome until fresh inventory is stable.
    self._deferred_result=status;self.phase='observing';self.available=False
    self.reason='Installed components are changing. Checking the final state.'
    return Job(self.phase,self.reason,status.changed)
   if self.available:self.reason=status.message
   if status.state=='done'and self._desired is not None and self.applied.checked!=self._desired:self.phase='failed';self.reason='The package operation finished but the actual component payload was not verified.'
   self._desired=None
  return Job(self.phase,self.reason,status.changed)
 def poll(self):
  if self.job is None:raise SetupError('No known installation job is available.')
  try:return self._observe(self.client.request(op='poll',job=self.job))
  except SetupError:self.phase='indeterminate';self.available=False;self.reason='Installation status is unavailable. Retry status, not Start.';raise
 def cancel_job(self):
  if self.job is None:raise SetupError('No known installation job is available.')
  try:status=self._observe(self.client.request(op='cancel',job=self.job))
  except SetupError:self.phase='indeterminate';self.available=False;raise
  if status.state in('queued','downloading'):self.phase='cancelling'
  return status
 def resume_start(self):
  if self.start_token is None:raise SetupError('No start confirmation is available to look up.')
  value=self.client.request(op='lookup',token=self.start_token)
  if not isinstance(value,dict)or 'job'not in value or type(value.get('recovery_required'))is not bool or value['job']is not None and(not isinstance(value['job'],str)or not re.fullmatch('[0-9a-f]{48}',value['job'])):raise SetupError('Installer lookup is invalid.')
  if value['job']is not None:
   if self.job is not None and self.job!=value['job']:raise SetupError('The installer returned a different job for this confirmation.')
   self.job=value['job'];return self.poll()
  # A rejected Start and a restarted service can both return no job. Never
  # reuse the old ID or infer success from an empty list of active jobs.
  self.job=None
  self.refresh_observed()
  return None
 def refresh_observed(self):
  # A reopened observer has no right to cancel other jobs. Require live
  # status either side of inventory readback; load() allows offline browsing.
  self.phase='observing';self.available=False
  self._status()
  if self.observed:return self.applied
  if self.recovery:self.phase='failed'
  self.applied=self.reader.read(self.binding);self.pending=self.applied.checked
  self.phase='idle';self._status()
  if self.observed:self.phase='observing';return self.applied
  if self.recovery:self.phase='failed'
  elif self.reader.read(self.binding)!=self.applied:
   # A different change can finish between the first read and the second
   # status reply. Wait for a stable pair before reporting the result.
   self.phase='observing';self.available=False
   return self.applied
  elif self._deferred_result is not None and self._deferred_result.state!='done':
   self.phase=self._deferred_result.state;self.reason=self._deferred_result.message
  elif self._desired is not None and self.applied.checked!=self._desired:
   self.phase='failed';self.reason='The requested component change could not be verified. Review the installed state before trying again.'
  self.start_token=None;self._desired=None;self._deferred_result=None
  return self.applied

# Adapter for the existing SetupController / immutable SetupSnapshot UI contract.
import shutil,time
from dataclasses import replace
from win95lx.control_panel.addremove_preferences import (Component,Catalogue,InstalledProgramme,SetupSnapshot,SetupBackend,SetupCancelled,GROUP_LABELS)
DIAGNOSTICS_GROUP='diagnostics'
DIAGNOSTICS_GROUP_LABEL='Diagnostics tools'

class ComponentTransactionError(SetupError):
 def __init__(self,message,observed=None,phase='failed'):
  super().__init__(message);self.observed=observed;self.phase=phase
class ComponentTransactionCancelled(SetupCancelled):
 def __init__(self,message,observed=None):super().__init__(message);self.observed=observed
class _CapabilitySurface:
 def __init__(self,pilot):self.pilot=pilot
 @property
 def mutable(self):return self.pilot.available
 @property
 def reason(self):return self.pilot.reason or'The optional component is not currently available for changes.'

def pilot_catalogue(catalogue,binding=PILOT,available=False,reason='Component information is still loading.'):
 components=tuple(replace(c,available=False,reason=c.reason or'This setting is not bound to the component installer.')for c in catalogue.components if c.id!=binding.component)
 leaf=Component(binding.component,'Event Viewer',DIAGNOSTICS_GROUP,'View system and Win95LX events. Core logging and existing event data remain installed.',available,reason,'package_bound','reopen_window',binding.packages)
 programmes=list(catalogue.programmes);existing=next((p for p in programmes if p.id==binding.programme),None)
 if existing and existing.packages!=binding.packages:raise SetupError('The registered component package mapping disagrees.')
 if existing is None:programmes.append(Programme(binding.programme,binding.label,binding.packages))
 return Catalogue(components+(leaf,),tuple(programmes)).validate()

def programmes_from_records(catalogue,records):
 installed={};names={name for programme in catalogue.programmes for name in programme.packages}
 for record in records:
  if record.status!='installed':continue
  name=record.package.split(':')[0]
  if name not in names:continue
  if name in installed and installed[name]!=record.version:raise SetupError('Architecture-specific program registration is required.')
  installed[name]=record.version
 return tuple(InstalledProgramme(p.id,p.label,p.builtin or all(name in installed for name in p.packages),tuple((name,installed[name])for name in p.packages if name in installed),p.builtin)for p in catalogue.programmes)

class DiagnosticsBackend(SetupBackend):
 """One package-bound feature; explicitly does not invoke base APT rollback.

 prepare() is worker-only and returns the plan for native UI confirmation.
 apply() requires that exact prepared choice, starts once, observes/polls, then
 returns actual readback. On failure observed is carried by the exception: the
 UI must replace its old applied/pending state or show a read-error if None.
 """
 def __init__(self,catalogue,package_client=None,reader=None,*,poll_interval=.1,timeout=1300,free_bytes=None):
  self.base_catalogue=catalogue.validate();self.package_client=package_client;self.pilot=PilotController(reader or InventoryReader(),package_client);self.component_state=None;self.prepared=None;self.last_status=None;self.poll_interval=poll_interval;self.timeout=timeout;self.free_bytes=free_bytes or(lambda:shutil.disk_usage('/').free)
  super().__init__(pilot_catalogue(catalogue),_CapabilitySurface(self.pilot))
 @property
 def writable(self):return self.pilot.available
 @property
 def needs_observation(self):
  """Current phase owns the observer lifetime, even if an old job list remains."""
  return self.pilot.phase in ACTIVE|{'starting','cancelling','indeterminate','observing'}
 def group_label(self,group):return DIAGNOSTICS_GROUP_LABEL if group==DIAGNOSTICS_GROUP else GROUP_LABELS.get(group,group.title())
 def _cache_state(self,observed):
  self.component_state=None if self.needs_observation else observed;self.catalogue=pilot_catalogue(self.base_catalogue,self.pilot.binding,self.pilot.available,self.pilot.reason)
  try:free=self.free_bytes()
  except OSError:free=0
  self.cached=SetupSnapshot(programmes_from_records(self.catalogue,observed.all_records),tuple((c.id,observed.checked if c.id==self.pilot.binding.component else None)for c in self.catalogue.components),observed.generation,free)
  return self.cached
 def preferences(self,refresh=False):
  if self.cached is None or refresh:
   try:return self._cache_state(self.pilot.load())
   except SetupError:
    self.cached=None;self.component_state=None;self.pilot.available=False;raise
  return self.cached
 def validate_changes(self,before,pending):
  features,programmes=super().validate_changes(before,pending)
  if programmes:raise SetupError('Use the Install/Uninstall page for program changes.')
  if any(ident!=self.pilot.binding.component for ident,_ in features):raise SetupError('Only Diagnostics tools is bound to this pilot.')
  return features,()
 def prepare(self,pending,before,cancel=None):
  self.prepared=None
  try:
   features,_=self.validate_changes(before,pending)
   if not features:return None
   if cancel is not None and cancel.is_set():raise ComponentTransactionCancelled('The component change was cancelled before installation.',self.cached)
   current=self.preferences(refresh=True)
   if (current.generation,current.features,current.programmes)!=(before.generation,before.features,before.programmes):raise ComponentTransactionError('Installed components changed. Review the refreshed state.',current)
   self.pilot.choose(features[0][1]);self.prepared=self.pilot.review();return self.prepared
  except(ComponentTransactionError,ComponentTransactionCancelled):raise
  except SetupError as error:
   # preferences clears cached/state when its authoritative read fails. Never
   # republish an old pilot.applied snapshot after that failure.
   if self.cached is not None and self.pilot.applied is not None:self._cache_state(self.pilot.applied)
   raise ComponentTransactionError(str(error),self.cached,self.pilot.phase)from error
 def discard_prepared(self):
  self.prepared=None
  if self.pilot.phase=='review':self.pilot.cancel_pending()
 def _failure_readback(self):
  try:
   self.pilot.applied=self.pilot.reader.read(self.pilot.binding);observed=self._cache_state(self.pilot.applied)
   return None if self.component_state is None else observed
  except SetupError:self.cached=None;self.component_state=None;self.pilot.available=False;return None
 def resume_pending(self,cancel=None):
  """Worker-only reconciliation: lookup/poll, never resend Start.

  Reopened global jobs are observed, never cancelled by this controller.
  A still-unresolved operation publishes no usable component capability.
  """
  deadline=time.monotonic()+self.timeout;cancel_sent=False
  self.pilot.available=False;self.component_state=None
  try:
   while True:
    # Recheck the confirmation even when a previous poll supplied a job ID.
    # After a service restart the ID may have disappeared from memory.
    if self.pilot.phase=='indeterminate'and self.pilot.start_token is not None:
     status=self.pilot.resume_start()
    elif self.pilot.job is not None:status=self.pilot.poll()
    else:
     self.pilot.refresh_observed();status=None
    if status is None:
     if self.pilot.phase=='failed':raise ComponentTransactionError(self.pilot.reason,self._cache_state(self.pilot.applied))
     if self.pilot.phase=='cancelled':raise ComponentTransactionCancelled(self.pilot.reason,self._cache_state(self.pilot.applied))
     if self.pilot.phase=='idle':return self._cache_state(self.pilot.applied)
    else:
     if status.state in ('queued','downloading')and cancel is not None and cancel.is_set()and not cancel_sent:
      status=self.pilot.cancel_job();cancel_sent=True
     self.last_status=status
     if status.state in TERMINAL:
      observed=self._cache_state(self.pilot.applied)
      if status.state=='done':return observed
      if status.state=='cancelled':raise ComponentTransactionCancelled(status.message,observed)
      raise ComponentTransactionError(status.message,observed,self.pilot.phase)
    if time.monotonic()>deadline:raise SetupError('Installation is still unresolved. Resume status; do not repeat Start.')
    time.sleep(self.poll_interval)
  except(ComponentTransactionError,ComponentTransactionCancelled):raise
  except SetupError as error:
   if self.pilot.phase=='failed'and self.pilot.recovery:
    self.cached=None;self.component_state=None;self.pilot.available=False
    raise ComponentTransactionError(self.pilot.reason+' Installed state could not be verified.')from error
   self.pilot.phase='indeterminate';self.pilot.available=False;self.component_state=None
   self._failure_readback()
   raise ComponentTransactionError(str(error),None,self.pilot.phase)from error
 def apply(self,pending,before,cancel=None):
  features,_=self.validate_changes(before,pending)
  if not features:return before
  if self.prepared is None or self.prepared.generation!=before.generation or self.prepared.install!=features[0][1]:raise SetupError('Prepare and confirm this component change before applying it.')
  if cancel is not None and cancel.is_set():self.discard_prepared();raise ComponentTransactionCancelled('The component change was cancelled before installation.',self.cached)
  try:
   self.prepared=None;self.pilot.start();deadline=time.monotonic()+self.timeout;cancel_sent=False;pending_status=None
   while True:
    status=self.pilot.poll()if pending_status is None else pending_status;pending_status=None;self.last_status=status
    if status.state=='observing':
     self.cached=None;self.component_state=None
     raise ComponentTransactionError(status.message,None,self.pilot.phase)
    if status.state in TERMINAL:
     observed=self._cache_state(self.pilot.applied)
     if status.state=='done':return observed
     if status.state=='cancelled':raise ComponentTransactionCancelled(status.message,observed)
     raise ComponentTransactionError(status.message,observed,self.pilot.phase)
    if status.state in ('queued','downloading')and cancel is not None and cancel.is_set()and not cancel_sent:pending_status=self.pilot.cancel_job();cancel_sent=True
    if(pending_status is None or pending_status.state not in TERMINAL)and time.monotonic()>deadline:self.pilot.phase='indeterminate';raise SetupError('Installation is still unresolved. Resume status; do not repeat Start.')
    time.sleep(self.poll_interval)
  except(ComponentTransactionError,ComponentTransactionCancelled):raise
  except SetupError as error:
   observed=self._failure_readback();raise ComponentTransactionError(str(error),observed,self.pilot.phase)from error

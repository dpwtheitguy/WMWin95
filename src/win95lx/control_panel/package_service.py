"""Guest-only, allowlisted application transactions. No import-time side effects."""
from dataclasses import dataclass, asdict
from contextlib import contextmanager
from pathlib import Path
import argparse, hashlib, json, os, re, secrets, signal, socket, socketserver, stat, subprocess, tempfile, threading, time
from win95lx.control_panel.addremove_preferences import Programme, Catalogue, ReadOnlyPackages, SetupError, SetupCancelled

SOCKET=Path('/run/win95lx-packages/control.sock')
POLICY=Path('/etc/win95lx/packages.json')
MAX=65536
# Component-owned payloads must use their registered Windows Setup workflow.
COMPONENT_PACKAGES={'win95lx-event-viewer':'diagnostics-event-viewer','win95lx-calculator':'accessories-calculator'}
ENV={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C','DEBIAN_FRONTEND':'noninteractive'}
BASE_SYSTEM_PACKAGES=frozenset(('apt','dpkg','libc6','python3','python3-minimal','systemd','systemd-sysv','lightdm','xserver-xorg-core','ubuntu-minimal','linux-image-generic'))

class DependencyBlocked(SetupError):
 kind='dependency_blocked'
 def __init__(self,requested,also_removed):
  self.details={'requested':list(dict.fromkeys(requested)),
                'also_removed':list(dict.fromkeys(also_removed)),
                'protected':sorted({name for name in also_removed if name.split(':',1)[0] in BASE_SYSTEM_PACKAGES})}
  if self.details['protected']:
   self.summary='This program is required by the base system and cannot be removed on its own.\n\nNo programs were changed. You can repair or reinstall it from its Setup file.'
  else:
   self.summary='Other installed programs depend on this program. Removing it would also remove those programs.\n\nNo programs were changed. Choose Details to review the affected components.'
  super().__init__(self.summary)

def error_response(error):
 result={'ok':False,'error':str(error)}
 if isinstance(error,DependencyBlocked):result.update(error_kind=error.kind,details=error.details)
 return result

def response_error(reply):
 if reply.get('error_kind')=='dependency_blocked':
  value=reply.get('details')
  if isinstance(value,dict) and set(value)=={'requested','also_removed','protected'}:
   valid=all(isinstance(value[key],list) and len(value[key])<=256 and all(isinstance(name,str) and re.fullmatch(r'[a-z0-9][a-z0-9+.:_-]{0,127}',name) for name in value[key]) for key in value)
   if valid and value['requested'] and value['also_removed']:
    error=DependencyBlocked(value['requested'],value['also_removed'])
    if error.details==value:return error
  return SetupError('Removal information could not be verified. Refresh installed programs and try again.')
 return SetupError(reply.get('error','The installer service is unavailable.'))

class RecoveryRequired(SetupError):pass

def registry(data):
 if not isinstance(data,dict) or set(data)!={'schema','peer_uid','programmes'} or data['schema']!=1 or type(data['peer_uid'])is not int or data['peer_uid']<1000:raise ValueError('Invalid installer policy.')
 if not isinstance(data['programmes'],list) or not 1<=len(data['programmes'])<=64:raise ValueError('Invalid program registry.')
 rows=[]
 for row in data['programmes']:
  if not isinstance(row,dict) or set(row)!={'id','label','packages'} or not isinstance(row['packages'],list):raise ValueError('Invalid registered program.')
  rows.append(Programme(**row).validate())
 return Catalogue((),tuple(rows)).validate()

def protected_json(path, *, object_pairs_hook=None):
 path=Path(path);s=path.lstat()
 if not stat.S_ISREG(s.st_mode) or s.st_uid!=0 or s.st_mode&0o022:raise ValueError('Installer policy is not protected.')
 return json.loads(path.read_text(),object_pairs_hook=object_pairs_hook)

@dataclass(frozen=True)
class Plan:
 programme:str
 install:bool
 packages:tuple
 changes:tuple
 inventory:str
 token:str

def parse_changes(output,requested,install):
 changes=[];blocked=[]
 for line in output.splitlines():
  if line.startswith('Remv '):
   m=re.fullmatch(r'Remv ([a-z0-9][a-z0-9+.:_-]*) \[([^\]]+)\].*',line)
   if not m or install:raise SetupError('This change would remove another component. No software was changed.')
   if m[1] not in requested:blocked.append(m[1])
   changes.append(('remove',m[1],m[2]))
  elif line.startswith('Inst '):
   m=re.fullmatch(r'Inst ([a-z0-9][a-z0-9+.:_-]*) (?:\[([^\]]+)\] )?\(([^ ]+) .*',line)
   if not m or not install or m[2] is not None:raise SetupError('This change would upgrade or replace an existing component. No software was changed.')
   changes.append(('install',m[1],m[3]))
  elif line.startswith(('Purg ','Conf ')) and not line.startswith('Conf '):raise SetupError('Unsupported package operation.')
 if blocked:raise DependencyBlocked(requested,blocked)
 return tuple(changes)

class PackageEngine:
 def __init__(self,catalogue,run=None,journal=None,event_sink=None):
  self.catalogue=catalogue.validate();self.native_run=run is None;self.run=run or subprocess.run;self.journal=Path(journal)if journal else None;self.plans={};self.jobs={};self.job_tokens={};self.lock=threading.RLock();self.execution_lock=threading.RLock();self.executing=set();self.recovery=False
  self.event_sink=event_sink;self.logging_failures=0
  if self.journal and self.journal.exists():
   try:
    previous=json.loads(self.journal.read_text());self.recovery=previous.get('state')=='installing' or previous.get('recovery_required') is True
   except (OSError,ValueError):self.recovery=True
 @contextmanager
 def admission(self):
  if not self.execution_lock.acquire(blocking=False):raise SetupError('Another installation is in progress.')
  try:
   with self.lock:
    if self.executing:raise SetupError('Another installation is finishing. Please wait.')
    yield
  finally:self.execution_lock.release()
 @contextmanager
 def execution(self,job):
  # Admission and both registered/local transactions share this lock, including
  # their final journal write. A prior terminal record cannot overwrite a new
  # operation's in-progress recovery marker.
  with self.execution_lock:
   with self.lock:self.executing.add(id(job))
   try:yield
   except Exception:
    with self.lock:
     self.recovery=True
     job.update(state='failed',message='Installation status could not be saved. Refresh to inspect installed software before another change.')
   finally:
    with self.lock:self.executing.discard(id(job))
 def public_job(self,job):
  value={k:v for k,v in job.items() if k!='cancel'}
  if id(job) in self.executing and value.get('state') in ('done','failed','cancelled'):
   value.update(state='installing',message='Finishing the software change. Please wait...')
  return value
 def inventory(self):
  result=self.run(['/usr/bin/dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Status}\n'],capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=15,env=ENV)
  if result.returncode:raise SetupError('Installed software information is unavailable.')
  return hashlib.sha256(result.stdout.encode()).hexdigest()
 def command(self,install,packages,simulate=False,download=False):
  args=['/usr/bin/apt-get','-s'if simulate else '-y','--no-install-recommends','--no-upgrade']
  if install:args+=['--no-remove']
  if download:args+=['--download-only']
  if not simulate and not download:args+=['--no-download']
  return args+['install'if install else 'remove','--',*packages]
 def plan(self,ident,install):
  if type(install)is not bool:raise ValueError('Invalid installation choice.')
  app=next((p for p in self.catalogue.programmes if p.id==ident),None)
  if app is None:raise SetupError('This program is not registered for installation.')
  with self.admission():
   if self.recovery:raise SetupError('A previous installation was interrupted. The package manager must be checked before another change.')
   if any(j['state']in ('queued','downloading','installing')for j in self.jobs.values()):raise SetupError('Another installation is in progress.')
   before=self.inventory()
   result=self.run(self.command(install,app.packages,True),capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=45,env=ENV)
   self.log('plan-resolver',result)
   if result.returncode:raise SetupError('The installation could not be prepared. Check the software source, available disk space and package manager, then try again.')
   changes=parse_changes(result.stdout,app.packages,install)
   reserved={name.split(':',1)[0] for name in app.packages}
   reserved.update(change[1].split(':',1)[0] for change in changes)
   if any(name in COMPONENT_PACKAGES and COMPONENT_PACKAGES[name]!=ident for name in reserved):
    raise SetupError('Use Windows Setup to change this optional Windows component.')
   if len(changes)>256:raise SetupError('This change requires too many components.')
   value=Plan(ident,install,app.packages,changes,before,secrets.token_hex(24))
   if len(self.plans)>128:self.plans.clear()
   self.plans[value.token]=(value,time.monotonic()+300)
   return asdict(value)
 def start(self,token):
  with self.admission():
   if self.recovery:raise SetupError('A previous installation was interrupted. The package manager must be checked before another change.')
   if any(j['state']in ('queued','downloading','installing')for j in self.jobs.values()):raise SetupError('Another installation is in progress.')
   value,expiry=self.plans.pop(token,(None,0))
   if value is None or time.monotonic()>expiry:raise SetupError('The installation confirmation expired. Please try again.')
   if len(self.jobs)>=128:
    for key in tuple(self.jobs):
     if self.jobs[key]['state']not in ('queued','downloading','installing'):del self.jobs[key]
   self.job_tokens={token:job for token,job in self.job_tokens.items() if job in self.jobs}
   ident=secrets.token_hex(24);job={'state':'queued','message':'Preparing installation...','cancel':False,'changed':False};self.jobs[ident]=job;self.job_tokens[token]=ident
  threading.Thread(target=self.execute,args=(value,job),daemon=True).start()
  return {'job':ident}
 def record(self,plan,job):
  if self.journal:
   self.journal.parent.mkdir(parents=True,exist_ok=True)
   temp=self.journal.with_suffix('.new');temp.write_text(json.dumps({'plan':asdict(plan),'state':job['state'],'message':job['message'],'recovery_required':self.recovery})+'\n');os.chmod(temp,0o600);temp.replace(self.journal)
  if self.event_sink:
   try:self.event_sink(plan,dict(job))
   except Exception:self.logging_failures+=1
 def log(self,phase,result):
  if self.journal:
   self.journal.parent.mkdir(parents=True,exist_ok=True)
   path=self.journal.parent/'resolver-and-transactions.log'
   with path.open('a')as stream:
    os.chmod(path,0o600);stream.write(json.dumps({'time':time.time(),'phase':phase,'returncode':result.returncode,'stdout':result.stdout,'stderr':getattr(result,'stderr','')})+'\n')
 def download(self,packages,job):
  args=self.command(True,packages,download=True)
  if not self.native_run:return self.run(args,capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=600,env=ENV)
  with tempfile.TemporaryFile()as output,tempfile.TemporaryFile()as errors:
   process=subprocess.Popen(args,stdout=output,stderr=errors,stdin=subprocess.DEVNULL,env=ENV,start_new_session=True)
   deadline=time.monotonic()+600
   while process.poll()is None:
    if job['cancel']or time.monotonic()>deadline:
     try:os.killpg(process.pid,signal.SIGTERM)
     except ProcessLookupError:pass
     try:process.wait(timeout=3)
     except subprocess.TimeoutExpired:
      try:os.killpg(process.pid,signal.SIGKILL)
      except ProcessLookupError:pass
      process.wait()
     break
    time.sleep(.03)
   output.seek(0);errors.seek(0)
   return subprocess.CompletedProcess(args,process.returncode,output.read().decode('utf-8','replace'),errors.read().decode('utf-8','replace'))
 def execute(self,plan,job):
  with self.execution(job):return self._execute(plan,job)
 def _execute(self,plan,job):
  try:
   if job['cancel']:job.update(state='cancelled',message='Installation cancelled.');return
   if self.inventory()!=plan.inventory:raise SetupError('Installed software changed. Please prepare the change again.')
   check=self.run(self.command(plan.install,plan.packages,True),capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=45,env=ENV)
   self.log('resolver',check)
   if check.returncode or parse_changes(check.stdout,plan.packages,plan.install)!=plan.changes:raise SetupError('The required components changed. Please prepare the change again.')
   packages=tuple(f'{name}={version}'for action,name,version in plan.changes if action=='install') if plan.install else plan.packages
   if not plan.changes:job.update(state='done',message='No changes were needed.');return
   if plan.install:
    job.update(state='downloading',message='Copying installation files...');self.record(plan,job)
    downloaded=self.download(packages,job)
    self.log('download',downloaded)
    if job['cancel']:job.update(state='cancelled',message='Installation cancelled. No programs were changed.');return
    if downloaded.returncode:raise SetupError('Installation files could not be copied. Check the connection and software source, then try again.')
   # Cancellation never interrupts dpkg while it is modifying the package database.
   with self.lock:
    if job['cancel']:job.update(state='cancelled',message='Installation cancelled. No programs were changed.');return
   if plan.install:
    if self.inventory()!=plan.inventory:raise SetupError('Installed software changed while files were being copied. Please prepare the change again.')
    final=self.run(self.command(True,plan.packages,True),capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=45,env=ENV)
    self.log('pre-commit-resolver',final)
    if final.returncode or parse_changes(final.stdout,plan.packages,True)!=plan.changes:raise SetupError('The required components changed while files were being copied. No programs were changed.')
   with self.lock:
    if job['cancel']:job.update(state='cancelled',message='Installation cancelled. No programs were changed.');return
    job.update(state='installing',message='Updating installed programs. Please wait...')
   self.record(plan,job)
   changed=self.run(self.command(plan.install,packages),capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=600,env=ENV)
   self.log('package-change',changed)
   job['changed']=True
   if changed.returncode:raise RecoveryRequired('The installation did not finish. Refresh the program list. The package manager may require repair; previous versions have not been restored.')
   app=next(p for p in self.catalogue.programmes if p.id==plan.programme)
   state=ReadOnlyPackages(self.run).snapshot(Catalogue((),(app,)))
   if state.programmes[0].installed!=plan.install:raise RecoveryRequired('Installed program verification failed. Refresh the list before trying again.')
   job.update(state='done',message='The program was installed.'if plan.install else 'The program was removed.')
  except Exception as error:
   with self.lock:
    if job['state']=='installing':self.recovery=True
    job.update(state='failed',message=str(error)if isinstance(error,SetupError)else 'The package operation stopped unexpectedly. Refresh to inspect installed programs.')
  finally:
   self.record(plan,job)
 def operation(self,request):
  if not isinstance(request,dict):raise ValueError('Invalid installer request.')
  op=request.get('op')
  if op=='status' and set(request)=={'op'}:
   with self.lock:
    active=[]
    for ident,job in self.jobs.items():
     value=self.public_job(job)
     if value['state'] in ('queued','downloading','installing'):
      active.append({'job':ident,'state':value['state'],'message':str(value.get('message',''))[:512],'changed':bool(value.get('changed',False))})
    if len(active)>128:raise SetupError('Installation status could not be read consistently.')
    result={'recovery_required':bool(self.recovery),'active':active}
    if len(json.dumps(result).encode())>MAX-128:raise SetupError('Installation status is too large. Refresh to inspect installed components.')
    return result
  if op=='lookup' and set(request)=={'op','token'}:
   token=request['token']
   if not isinstance(token,str) or re.fullmatch(r'[0-9a-f]{48}',token) is None:raise ValueError('Invalid installation confirmation.')
   with self.lock:
    ident=self.job_tokens.get(token)
    return {'job':ident if ident in self.jobs else None,'recovery_required':bool(self.recovery)}
  if op=='catalogue' and set(request)=={'op'}:return {'programmes':[{'id':p.id,'label':p.label,'packages':list(p.packages)}for p in self.catalogue.programmes]}
  if op=='plan' and set(request)=={'op','programme','install'}:return self.plan(request['programme'],request['install'])
  if op=='start' and set(request)=={'op','token'} and isinstance(request['token'],str):return self.start(request['token'])
  if op in ('poll','cancel') and set(request)=={'op','job'} and isinstance(request['job'],str):
   with self.lock:
    job=self.jobs.get(request['job'])
    if job is None:raise SetupError('Installation status is unavailable. Refresh the program list.')
    if op=='cancel' and job['state']in ('queued','downloading'):job['cancel']=True
    return self.public_job(job)
  raise ValueError('Invalid installer request.')

class PackageClient:
 def __init__(self,path=SOCKET):self.path=Path(path)
 def request(self,**value):
  try:
   with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)as sock:
    sock.settimeout(55 if value.get('op')in ('plan','local-plan','local-remove-plan') else 5);sock.connect(str(self.path));sock.sendall(json.dumps(value).encode()+b'\n');data=b''
    while not data.endswith(b'\n'):
     part=sock.recv(4096)
     if not part or len(data)+len(part)>MAX:raise SetupError('The installer service returned an incomplete response.')
     data+=part
   reply=json.loads(data)
   if not reply.get('ok'):raise response_error(reply)
   return reply['result']
  except(OSError,ValueError)as e:raise SetupError('The installer service is unavailable. No new change was requested.')from e

def main():
 from win95lx.guest_identity import is_development_guest
 from win95lx.control_panel.network_service import active_local_peer
 if os.geteuid()!=0 or not Path('/etc/win95lx/guest-id').is_file()or not is_development_guest():raise SystemExit('Guest-only service.')
 data=protected_json(POLICY);catalogue=registry(data);uid=data['peer_uid']
 from win95lx.logging.events import event,emit_best_effort
 codes={'queued':'2100','downloading':'2101','installing':'2102','done':'2103','failed':'2104','cancelled':'2105'}
 def log_event(plan,job):
  state=job['state'];app=next((p.label for p in engine.catalogue.programmes if p.id==plan.programme),plan.programme)
  row=event(job['message'],source='Package Installer',severity=4 if state=='failed'else 1,status=1 if state=='done'else 2 if state=='failed'else 99 if state=='cancelled'else 0,code=codes[state],application=app,activity=1 if plan.install else 2,correlation=hashlib.sha256(plan.token.encode()).hexdigest())
  if not emit_best_effort(row,mirror_journal=True):raise OSError('Event logging unavailable.')
 engine=PackageEngine(catalogue,journal='/var/lib/win95lx/packages/last-transaction.json',event_sink=log_event)
 from win95lx.control_panel.local_installer import LocalInstaller
 local_directory=Path('/var/lib/win95lx/packages/local');local_directory.mkdir(mode=0o700,parents=True,exist_ok=True)
 for stale in local_directory.glob('*.deb'):stale.unlink()
 architecture=subprocess.check_output(['/usr/bin/dpkg','--print-architecture'],text=True).strip()
 local=LocalInstaller(engine,local_directory,uid,architecture)
 class Handler(socketserver.StreamRequestHandler):
  def handle(self):
   self.request.settimeout(60)
   try:
    if not active_local_peer(self.request,uid):return
    line=self.rfile.readline(MAX+1)
    if len(line)>MAX or not line.endswith(b'\n'):return
    try:
     request=json.loads(line)
     if not isinstance(request,dict):raise ValueError('Invalid installer request.')
     result={'ok':True,'result':local.operation(request)if str(request.get('op','')).startswith('local-')else engine.operation(request)}
    except(SetupError,ValueError,TypeError,RuntimeError,OSError)as error:result=error_response(error)
    self.wfile.write(json.dumps(result).encode()+b'\n')
   except(OSError,ValueError):return
 SOCKET.parent.mkdir(mode=0o755,parents=True,exist_ok=True);directory=SOCKET.parent.lstat()
 if directory.st_uid!=0 or directory.st_mode&0o022 or not stat.S_ISDIR(directory.st_mode):raise SystemExit('Unprotected service directory.')
 if SOCKET.exists()or SOCKET.is_symlink():raise SystemExit('Existing installer socket.')
 class Server(socketserver.ThreadingUnixStreamServer):daemon_threads=True
 server=Server(str(SOCKET),Handler);os.chmod(SOCKET,0o666)
 def terminate(*_):
  # Never kill an active package database update during a service restart.
  if any(j['state']in ('queued','downloading','installing')for j in engine.jobs.values()):return
  raise SystemExit(0)
 signal.signal(signal.SIGTERM,terminate)
 try:server.serve_forever()
 finally:server.server_close();SOCKET.unlink(missing_ok=True)
if __name__=='__main__':main()

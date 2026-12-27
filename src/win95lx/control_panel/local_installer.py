"""Local DEB transaction adapter sharing the existing installer job lock/journal."""
from dataclasses import asdict
from pathlib import Path
import secrets,subprocess,threading,time,hashlib,json,os
from win95lx.control_panel.addremove_preferences import SetupError,Programme,Catalogue
from win95lx.control_panel.deb_package import DebError
from win95lx.control_panel.deb_staging import DebStaging
from win95lx.control_panel.deb_resolver import resolve

ACTIVE=('queued','downloading','installing')
# Initial local-install scope deliberately excludes replacement of the running OS.
CORE={'apt','dpkg','sudo','systemd','systemd-sysv','libc6','lightdm','xserver-xorg-core','python3','python3-minimal','ubuntu-minimal','linux-image-generic'}

class LocalInstaller:
 def __init__(self,engine,directory,peer_uid,architecture):
  self.engine=engine;self.staging=DebStaging(directory);self.peer_uid=peer_uid;self.architecture=architecture;self.plans={}
  if self.engine.journal:
   path=self.engine.journal.parent/'local-programmes.json'
   if path.exists():
    from win95lx.control_panel.package_service import protected_json
    for item in protected_json(path)['programmes']:
     app=Programme(**item).validate()
     from win95lx.control_panel.package_service import COMPONENT_PACKAGES
     reserved={name.split(':')[0]for name in app.packages}&COMPONENT_PACKAGES.keys()
     if reserved:
      canonical=all(any(p.id==COMPONENT_PACKAGES[name]and name in p.packages for p in self.engine.catalogue.programmes)for name in reserved)
      if not canonical:raise SetupError('The optional component installer policy needs repair before Setup can continue.')
      notices=getattr(self.engine,'registry_migration_notices',[]);notices.append('Ignored obsolete local registration for optional Windows component.');self.engine.registry_migration_notices=notices
      continue
     if not app.id.startswith('local.')or len(app.packages)!=1:raise ValueError('Invalid local program registry.')
     if app.id not in {p.id for p in self.engine.catalogue.programmes}:self.engine.catalogue=Catalogue((),self.engine.catalogue.programmes+(app,)).validate()
 def reject_components(self,names):
  from win95lx.control_panel.package_service import COMPONENT_PACKAGES
  if any(name.split(':')[0]in COMPONENT_PACKAGES for name in names):raise SetupError('Use Windows Setup to change this optional Windows component.')
 def register(self,staged):
  self.reject_components((staged.info.package,))
  name=staged.info.package;ident='local.'+hashlib.sha256(name.encode()).hexdigest()[:16]
  if any(name in p.packages for p in self.engine.catalogue.programmes):return
  app=Programme(ident,name,(name,));self.engine.catalogue=Catalogue((),self.engine.catalogue.programmes+(app,)).validate()
  if self.engine.journal:
   path=self.engine.journal.parent/'local-programmes.json';temp=path.with_suffix('.new')
   temp.write_text(json.dumps({'programmes':[asdict(p)for p in self.engine.catalogue.programmes if p.id.startswith('local.')]})+'\n');os.chmod(temp,0o600);temp.replace(path)
 def busy(self):return any(j['state']in ACTIVE for j in self.engine.jobs.values())
 def discard(self,token):
  with self.engine.lock:
   entry=self.plans.pop(token,None)
   if entry:entry[0].path.unlink(missing_ok=True)
   else:self.engine.plans.pop(token,None)
  return {}
 def plan(self,path,reinstall=False):
  with self.engine.admission():return self._plan(path,reinstall)
 def _plan(self,path,reinstall=False):
  if type(reinstall)is not bool:raise SetupError("Invalid reinstall option.")
  if not isinstance(path,str)or not path.startswith('/')or len(path)>4096 or '\0'in path:raise SetupError('Select a valid package file.')
  with self.engine.lock:
   if self.engine.recovery:raise SetupError('A previous installation needs repair before another change can be made.')
   if self.busy():raise SetupError('Another installation is in progress.')
   for token,entry in list(self.plans.items()):
    if time.monotonic()>entry[3]:self.plans.pop(token);entry[0].path.unlink(missing_ok=True)
   if len(self.plans)>=8:raise SetupError('Close an existing Setup wizard before opening another.')
   staged=None
   try:
    staged=self.staging.stage(path,self.peer_uid);self.reject_components((staged.info.package,));inventory=self.engine.inventory()
    plan=resolve(self.staging,staged,architecture=self.architecture,run=self.engine.run,reinstall=reinstall)
    self.reject_components(c.package for c in plan.changes)
    if staged.info.package in CORE or any(c.package.split(':')[0]in CORE for c in plan.changes):raise SetupError('This package changes a core desktop component. Local Setup does not yet support that change.')
    if any(c.operation=='update'for c in plan.changes):raise SetupError('This package requires an upgrade of installed software. Local Setup currently supports new installations and already installed versions.')
    token=secrets.token_hex(24);self.plans[token]=(staged,plan,inventory,time.monotonic()+300)
    return {'token':token,'package':asdict(staged.info),'changes':[asdict(c)for c in plan.changes]}
   except Exception:
    if staged:staged.path.unlink(missing_ok=True)
    raise
 def remove_plan(self,path):
  with self.engine.admission():return self._remove_plan(path)
 def _remove_plan(self,path):
  from win95lx.control_panel.package_service import ENV
  if not isinstance(path,str)or not path.startswith('/')or len(path)>4096:raise SetupError('Select a valid package file.')
  staged=self.staging.stage(path,self.peer_uid)
  try:
   name=staged.info.package;self.reject_components((name,))
   if name in CORE:raise SetupError('This is a core desktop component. Setup cannot remove it.')
   flags=self.engine.run(['/usr/bin/dpkg-query','-W','-f=${Essential}\t${Protected}',name],capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=8,env=ENV)
   if flags.returncode not in (0,1)or 'yes'in flags.stdout.split():raise SetupError('This system component cannot be removed by Setup.')
   with self.engine.lock:
    if self.busy():raise SetupError('Another installation is in progress.')
    self.register(staged)
    app=next(p for p in self.engine.catalogue.programmes if name in p.packages)
   plan=self.engine.plan(app.id,False)
   return {'token':plan['token'],'package':asdict(staged.info),'changes':[{'operation':c[0],'package':c[1],'old_version':c[2],'new_version':''}for c in plan['changes']],'service':'registered','operation':'remove'}
  finally:staged.path.unlink(missing_ok=True)
 def start(self,token):
  with self.engine.admission():return self._start(token)
 def _start(self,token):
  with self.engine.lock:
   if self.busy():raise SetupError('Another installation is in progress.')
   entry=self.plans.pop(token,None)
   if entry is None:raise SetupError('The installation plan expired. Go Back and prepare it again.')
   if time.monotonic()>entry[3]:entry[0].path.unlink(missing_ok=True);raise SetupError('The installation plan expired. Go Back and prepare it again.')
   if self.engine.recovery:entry[0].path.unlink(missing_ok=True);raise SetupError('The package manager needs repair before another change.')
   if len(self.engine.jobs)>=128:
    for key in tuple(self.engine.jobs):
     if self.engine.jobs[key]['state']not in ACTIVE:del self.engine.jobs[key]
   ident=secrets.token_hex(24);job={'state':'queued','message':'Preparing installation...','cancel':False,'changed':False};self.engine.jobs[ident]=job
   thread=threading.Thread(target=self.execute,args=(token,entry,job),daemon=True);thread.start()
  return {'job':ident}
 def command(self,staged,plan,*,download=False):
  args=['/usr/bin/apt-get','-y','--no-remove','--no-install-recommends']
  # --no-upgrade makes APT skip installed targets even with --reinstall.
  # Reinstall plans have already rejected every version-changing upgrade.
  args+=['--reinstall']if plan.reinstall else['--no-upgrade']
  # APT24 treats --no-download plus a local DEB as a relative archive name.
  # Preparation already downloaded pinned dependencies; normal install still
  # uses the reviewed absolute staged file and exact dependency versions.
  if download:args+=['--download-only']
  # Bind repository dependencies to the exact versions reviewed by the user.
  pins=[f'{c.package}={c.new_version}'for c in plan.changes if c.package.split(':')[0]!=staged.info.package]
  return args+['install','--',str(staged.path),*pins]
 def execute(self,token,entry,job):
  with self.engine.execution(job):return self._execute(token,entry,job)
 def _execute(self,token,entry,job):
  from win95lx.control_panel.package_service import Plan,ENV
  staged,expected,inventory,_=entry
  logplan=Plan(staged.info.package,True,(staged.info.package,),tuple(('install',c.package,c.new_version)for c in expected.changes),inventory,token)
  def record():self.engine.record(logplan,job)
  def recheck():
   if self.engine.inventory()!=inventory:raise SetupError('Installed software changed. Go Back and prepare the installation again.')
   actual=resolve(self.staging,staged,architecture=self.architecture,run=self.engine.run,reinstall=expected.reinstall)
   if actual!=expected:raise SetupError('The dependency plan changed. Go Back and review the installation again.')
  try:
   record()
   if job['cancel']:job.update(state='cancelled',message='Installation cancelled. No programs were changed.');return
   recheck()
   if not expected.changes:self.register(staged);job.update(state='done',message='This version is already installed. No changes were needed.');return
   job.update(state='downloading',message='Copying installation files...');record()
   # Reuse the registered installer's cancellable process runner without changing
   # the command builder used by other operations.
   result=self.download(staged,expected,job);self.engine.log('local-download',result)
   if job['cancel']:job.update(state='cancelled',message='Installation cancelled. No programs were changed.');return
   if result.returncode:raise SetupError('Installation files could not be copied. Check the connection and available disk space.')
   recheck()
   with self.engine.lock:
    if job['cancel']:job.update(state='cancelled',message='Installation cancelled. No programs were changed.');return
    job.update(state='installing',message='Installing program files. Please wait...')
   record()
   result=self.engine.run(self.command(staged,expected),capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=600,env=ENV)
   self.engine.log('local-install',result);job['changed']=True
   if result.returncode:raise SetupError('Setup did not finish. The package manager may need repair; previous versions were not restored.')
   result=self.engine.run(['/usr/bin/dpkg-query','-W','-f=${Version}\t${db:Status-Status}',staged.info.package],capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=15,env=ENV)
   if result.returncode or result.stdout.strip()!=staged.info.version+'\tinstalled':raise SetupError('Setup could not verify the installed version. The package manager may need repair.')
   self.register(staged)
   job.update(state='done',message=staged.info.package+(' was reinstalled successfully.'if expected.reinstall else' was installed successfully.'))
  except Exception as error:
   if job['state']=='installing':self.engine.recovery=True
   job.update(state='failed',message=str(error)if isinstance(error,(SetupError,DebError))else'Setup stopped unexpectedly. Check installed software before trying again.')
  finally:
   try:record()
   finally:staged.path.unlink(missing_ok=True)
 def download(self,staged,plan,job):
  from win95lx.control_panel.package_service import ENV
  import os,signal
  args=self.command(staged,plan,download=True)
  if not self.engine.native_run:return self.engine.run(args,capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=600,env=ENV)
  import tempfile
  with tempfile.TemporaryFile()as out,tempfile.TemporaryFile()as err:
   process=subprocess.Popen(args,stdout=out,stderr=err,stdin=subprocess.DEVNULL,env=ENV,start_new_session=True);deadline=time.monotonic()+600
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
   out.seek(0);err.seek(0)
   return subprocess.CompletedProcess(args,process.returncode,out.read().decode('utf-8','replace'),err.read().decode('utf-8','replace'))
 def operation(self,request):
  if set(request)=={'op','path'}and request['op']=='local-remove-plan':return self.remove_plan(request['path'])
  if set(request)in ({'op','path'},{'op','path','reinstall'})and request['op']=='local-plan':return self.plan(request['path'],request.get('reinstall',False))
  if set(request)=={'op','token'}and isinstance(request['token'],str):
   if request['op']=='local-start':return self.start(request['token'])
   if request['op']=='local-discard':return self.discard(request['token'])
  raise SetupError('Invalid local Setup request.')

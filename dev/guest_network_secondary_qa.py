#!/usr/bin/python3
"""Guest-only Network UI validation: one isolated dummy and explicit cleanup."""
import argparse,hashlib,json,os,pwd,re,stat,subprocess,sys,time,uuid
from pathlib import Path
POLICY=Path('/etc/win95lx/network-policy.json');UNIT=Path('/etc/systemd/system/win95lx-network.service');SOCKET=Path('/run/win95lx-network/control.sock');JOURNAL=Path('/var/lib/win95lx/network/pending.json')
def run(*args,check=True):return subprocess.run(args,text=True,capture_output=True,check=check,timeout=35,stdin=subprocess.DEVNULL,env={**os.environ,'LC_ALL':'C'})
def nm(*args,check=True):return run('nmcli','--wait','12','--colors','no',*args,check=check)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(path,value):
 temporary=path.with_suffix('.tmp');temporary.write_text(json.dumps(value,indent=2)+'\n');temporary.chmod(0o600);temporary.replace(path)
def primary(owned):
 return {'routes4':run('ip','-j','route','show','table','main').stdout,'routes6':run('ip','-j','-6','route','show','table','main').stdout,'rules4':run('ip','-j','rule','show').stdout,'rules6':run('ip','-j','-6','rule','show').stdout,'ens2':nm('-g','GENERAL.CONNECTION,IP4.ADDRESS,IP4.GATEWAY,IP4.ROUTE,IP4.DNS,IP4.DOMAIN,IP6.ADDRESS,IP6.GATEWAY,IP6.ROUTE,IP6.DNS','device','show','ens2').stdout,'primary_resolver':run('resolvectl','status','ens2').stdout,'hostname':run('hostname').stdout,'resolv_conf':Path('/etc/resolv.conf').read_text(),'profile_uuids':sorted(x for x in nm('-g','UUID','connection','show').stdout.splitlines()if x!=owned)}
def guard():
 if os.geteuid()!=0 or run('hostname').stdout.strip()!='win95lx-dev' or not Path('/etc/win95lx/guest-id').is_file():raise RuntimeError('Recognized guest maintenance root required')
 if pwd.getpwnam('win95').pw_uid!=1001:raise RuntimeError('Expected ordinary desktop UID1001')
def expected_unit(installer):
 text=Path(installer).read_text()
 marker="cat > /etc/systemd/system/win95lx-network.service <<'UNIT'\n"
 if text.count(marker)!=1:raise RuntimeError('Reviewed installer unit template not recognized')
 unit=text.split(marker,1)[1].split('\nUNIT\n',1)
 if len(unit)!=2:raise RuntimeError('Incomplete reviewed unit template')
 return (unit[0]+'\n').encode()

def cleanup(state,out,baseline):
 identity,device=state['uuid'],state['device']
 # A recovery journal may contain the only transaction rollback record.
 if JOURNAL.exists()or JOURNAL.is_symlink():raise RuntimeError('Recovery journal present; resolve owned transaction before cleanup')
 if UNIT.is_symlink()or POLICY.is_symlink():raise RuntimeError('Refusing symlink authorization artifact')
 if UNIT.exists()and digest(UNIT)!=state['unit_sha256']:raise RuntimeError('Service changed since preparation')
 if POLICY.exists()and digest(POLICY)!=state['policy_sha256']:raise RuntimeError('Policy changed since preparation')
 if UNIT.exists():run('systemctl','disable','--now','win95lx-network.service');UNIT.unlink();run('systemctl','daemon-reload')
 if POLICY.exists():POLICY.unlink()
 # A timeout may occur after NM created the UUID but before created_profile receipt.
 props=nm('-g','connection.type,connection.interface-name','connection','show','uuid',identity,check=False)
 if props.returncode==0:
  if props.stdout.splitlines()!=['dummy',device]:raise RuntimeError('Owned profile identity changed; refusing deletion')
  nm('connection','down','uuid',identity,check=False);nm('connection','delete','uuid',identity)
 if run('ip','link','show',device,check=False).returncode==0:
  info=json.loads(run('ip','-d','-j','link','show',device).stdout)[0]
  if info.get('linkinfo',{}).get('info_kind')!='dummy':raise RuntimeError('Refusing deletion of non-dummy device')
  run('ip','link','delete',device)
 current=primary(identity);bad=[k for k in baseline if baseline[k]!=current[k]];(out/'stop-watch').touch()
 result={'primary_unchanged':not bad,'differing_fields':bad,'owned_uuid_removed':identity not in nm('-g','UUID','connection','show').stdout,'policy_absent':not POLICY.exists(),'unit_absent':not UNIT.exists(),'socket_absent':not SOCKET.exists(),'journal_absent':not JOURNAL.exists()}
 save(out/'cleanup.json',result)
 if bad or not all(result[k]for k in('owned_uuid_removed','policy_absent','unit_absent','socket_absent','journal_absent')):raise RuntimeError('Cleanup incomplete; inspect protected receipt')
 return result

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('prepare','watch','verify','cleanup'));p.add_argument('--output',type=Path,required=True);p.add_argument('--installer',type=Path);a=p.parse_args();guard();out=a.output.resolve()
 if not out.is_relative_to(Path('/root')):p.error('Use protected /root evidence directory in guest')
 statefile=out/'state.json'
 if a.action=='prepare':
  if out.exists():raise RuntimeError('Fresh evidence directory required')
  if any(p.exists()or p.is_symlink()for p in(POLICY,UNIT,SOCKET,JOURNAL)):raise RuntimeError('Existing service/policy/socket/journal requires separate review; refusing overwrite')
  status=run('systemctl','show','win95lx-network.service','--property=LoadState','--value').stdout.strip()
  if status!='not-found':raise RuntimeError('Preexisting service not restored by this no-overwrite fixture')
  release=Path('/opt/win95lx/current').resolve();sys.path.insert(0,str(release/'src'))
  from win95lx.guest_identity import is_development_guest
  from win95lx.control_panel.network_service import validate_policy
  if not is_development_guest():raise RuntimeError('Missing immutable guest identity')
  if not a.installer or not a.installer.is_file():raise RuntimeError('Explicit reviewed installer required')
  unit_bytes=expected_unit(a.installer)
  for path in(release/'src',*(release/'src').rglob('*'),a.installer):
   info=path.lstat()
   if path.is_symlink()or info.st_uid!=0 or info.st_mode&0o022:raise RuntimeError('Protected immutable source/installer required')
  sessions=[]
  for row in run('loginctl','list-sessions','--no-legend').stdout.splitlines():
   sid=row.split()[0];props=dict(line.split('=',1)for line in run('loginctl','show-session',sid,'-p','User','-p','Active','-p','Remote','-p','Type').stdout.splitlines()if'='in line)
   if props=={'User':'1001','Active':'yes','Remote':'no','Type':'x11'}:sessions.append(sid)
  if not sessions:raise RuntimeError('Active local ordinary desktop session required; SSH/runuser not a substitute')
  device='w95uat1216';identity=str(uuid.uuid4())
  if run('ip','link','show',device,check=False).returncode==0:raise RuntimeError('Device already exists')
  baseline=primary(identity);out.mkdir(mode=0o700,parents=True);save(out/'primary-before.json',baseline)
  policy={'schema':2,'peer_uid':1001,'profiles':[{'uuid':identity,'device':device,'kind':'dummy','qa_only':True,'hardware':None}]};validate_policy(policy)
  policy_bytes=(json.dumps(policy)+'\n').encode()
  state={'device':device,'uuid':identity,'release':str(release),'desktop_sessions':sessions,'installer_sha256':digest(a.installer),'created_profile':False,'policy_sha256':hashlib.sha256(policy_bytes).hexdigest(),'unit_sha256':hashlib.sha256(unit_bytes).hexdigest(),'preexisting_unit_policy':False};save(statefile,state)
  save(out/'versions.json',{'nm':run('nmcli','--version').stdout,'ip':run('ip','-Version').stdout,'release':str(release),'modules':{n:digest(release/'src/win95lx/control_panel'/n)for n in('network_service.py','network_preferences.py')}})
  # No primary profile is passed to any mutating command.
  nm('connection','add','type','dummy','ifname',device,'con-name',device,'connection.uuid',identity,'connection.autoconnect','no','connection.permissions','user:win95','ipv4.method','manual','ipv4.addresses','192.0.2.1/30','ipv4.never-default','yes','ipv4.route-table','49995','ipv4.dns-priority','32760','ipv4.dns-search','~win95lx-uat.invalid','ipv4.ignore-auto-dns','yes','ipv4.gateway','','ipv4.dns','','ipv6.method','disabled')
  state['created_profile']=True;save(statefile,state);nm('connection','up','uuid',identity)
  fd=os.open(POLICY,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'wb')as stream:stream.write(policy_bytes);stream.flush();os.fsync(stream.fileno())
  state['policy_sha256']=digest(POLICY);save(statefile,state)
  # Start the independent primary watcher BEFORE enabling any applet service.
  log=open(out/'watch.log','w');watch=subprocess.Popen([sys.executable,__file__,'watch','--output',str(out)],stdout=log,stderr=subprocess.STDOUT,start_new_session=True);state['watch_pid']=watch.pid;save(statefile,state);time.sleep(1.2)
  if watch.poll()is not None:raise RuntimeError('Independent baseline watcher failed; service not started')
  if Path('/opt/win95lx/current').resolve()!=release:raise RuntimeError('Installed release changed during setup')
  run('/bin/sh',str(a.installer))
  if digest(UNIT)!=state['unit_sha256']:raise RuntimeError('Installer produced unexpected unit')
  save(statefile,state)
  if primary(identity)!=baseline:raise RuntimeError('Primary baseline differs; stop and inspect protected receipts')
  save(out/'ready.json',{'ready':True,'device':device,'uuid':identity,'allowed_edit':'192.0.2.1→192.0.2.2/30 on this dummy only; no DNS/gateway/hostname edit','peer':'actual active local UID1001 desktop process only','network_profile_contents_logged':False})
  print('Prepared scoped dummy; root now owns actual normal-desktop UI. Always run cleanup.')
  return
 state=json.loads(statefile.read_text());identity,device=state['uuid'],state['device'];baseline=json.loads((out/'primary-before.json').read_text())
 if not device.startswith('w95uat')or len(device)>15:raise RuntimeError('Invalid owned name')
 uuid.UUID(identity)
 if a.action=='watch':
  with open(out/'watch-samples.jsonl','a',buffering=1)as log:
   while not(out/'stop-watch').exists():
    current=primary(identity);bad=[k for k in baseline if baseline[k]!=current[k]];log.write(json.dumps({'time':time.time(),'primary_unchanged':not bad,'differing_fields':bad})+'\n')
    if bad:raise RuntimeError('Primary changed; no automatic primary repair attempted')
    time.sleep(1)
 elif a.action=='verify':
  current=primary(identity);bad=[k for k in baseline if baseline[k]!=current[k]]
  owned=nm('-g','connection.uuid,connection.type,connection.interface-name,connection.autoconnect,ipv4.addresses,ipv4.gateway,ipv4.dns,ipv4.never-default,ipv4.route-table,ipv4.dns-search','connection','show','uuid',identity).stdout
  kernel=json.loads(run('ip','-j','address','show','dev',device).stdout)
  save(out/('verify-'+str(time.time_ns())+'.json'),{'primary_unchanged':not bad,'differing_fields':bad,'owned_only_fields':owned,'owned_kernel':kernel});assert not bad
 else:cleanup(state,out,baseline)
if __name__=='__main__':main()

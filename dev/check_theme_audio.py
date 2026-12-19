#!/usr/bin/env python3
"""Check Themes sound preview input using owned Xvfb and private audio transport.

Requires a frozen source/art pair with parent manifests and a scoped
win95lx-audio-* systemd service (KillMode=control-group, RemainAfterExit=no).
Original licensed assets and generated captures must remain private.
"""
import argparse,os,sys,hashlib,json,uuid,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent/'tools')]
from candidate_scope import inventory
import owned_x11
p=argparse.ArgumentParser()
for name in ['source','assets','output']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--size',choices=('800x600','1280x720'),required=True);p.add_argument('--expected-uid',type=int);p.add_argument('--child',action='store_true');p.add_argument('--display-pid',type=int);a=p.parse_args()
for name in ['source','assets','output']:setattr(a,name,getattr(a,name).resolve())
assert os.getuid()==os.geteuid()!=0 and sys.dont_write_bytecode
if a.expected_uid is not None:assert os.getuid()==a.expected_uid
if a.child:
 assert owned_x11.owns_display(os.environ['DISPLAY'],a.display_pid)
 from theme_audio_ui_case import run
 run(a)
else:
 # The fatal-callback policy must be bounded by an owned service cgroup.
 groups=Path('/proc/self/cgroup').read_text().splitlines();units=[part for line in groups for part in line.split(':',2)[-1].split('/')if part.startswith('win95lx-audio-')and part.endswith('.service')]
 assert len(set(units))==1,'Launch under a win95lx-audio-* systemd service with KillMode=control-group.'
 unit=units[0];proof=None
 for flags in ([],['--user']):
  result=subprocess.run(['systemctl',*flags,'show',unit,'-p','Id','-p','LoadState','-p','KillMode','-p','RemainAfterExit','-p','InvocationID','-p','MainPID'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
  values=dict(line.split('=',1)for line in result.stdout.splitlines()if '='in line)
  if result.returncode==0 and values.get('LoadState')=='loaded':proof=values;break
 assert proof is not None and proof['Id']==unit and proof['KillMode']=='control-group'and proof['RemainAfterExit']=='no'and proof['MainPID']==str(os.getpid())and proof['InvocationID']==os.environ.get('INVOCATION_ID')and proof['InvocationID']
 assert not a.output.is_relative_to(a.source)and not a.output.is_relative_to(a.assets)
 assert not a.output.exists();os.umask(0o077);a.output.mkdir();before={name:inventory(getattr(a,name))for name in ['source','assets']}
 (a.output/'supervisor.json').write_text(json.dumps(proof,indent=2)+'\n')
 for name,folder in [('source','source'),('assets','assets')]:assert before[name]==json.loads((getattr(a,'source'if name=='source'else'assets').parent/(folder+'-manifest.json')).read_bytes())
 prefix=a.output.with_name('absent-'+uuid.uuid4().hex);os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(prefix));sys.pycache_prefix=str(prefix)
 try:owned_x11.run(__file__,sys.argv[1:],size=a.size,timeout=100)
 finally:
  assert not prefix.exists()and before=={name:inventory(getattr(a,name))for name in ['source','assets']}
  (a.output/'inputs.json').write_text(json.dumps({name:hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()for name,value in before.items()},indent=2)+'\n')

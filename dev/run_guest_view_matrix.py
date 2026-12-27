#!/usr/bin/env python3
"""Run a frozen View actor at known virtual sizes in the isolated KVM guest.

Root only on win95lx-clockqa. No package install, host display access or release
promotion. Each case has an owned non-admin Xvfb and a bounded service cgroup.
"""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--job',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--sizes',default='800x600,1280x720',help='Comma-separated sizes, or all advertised modes');p.add_argument('--keep-going',action='store_true');a=p.parse_args()
 assert os.geteuid()==0 and os.uname().nodename=='win95lx-clockqa'and subprocess.check_output(['systemd-detect-virt'],text=True).strip()=='kvm'
 import sys;sys.path.insert(0,str(a.source));from win95lx.display_modes import DISPLAY_MODES
 sizes=list(DISPLAY_MODES)if a.sizes=='all'else[tuple(map(int,s.split('x')))for s in a.sizes.split(',')];assert all(size in DISPLAY_MODES for size in sizes)
 # Fail before booting any test display if the sealed job is incomplete.
 required=('check_theme_audio.py','owned_x11.py','candidate_scope.py','theme_audio_ui_case.py','pixels.py','compare.py','native-classic-details.png')
 missing=[name for name in required if not(a.job/name).is_file()]
 if missing:p.error('Incomplete frozen job: '+', '.join(missing))
 a.output.mkdir(mode=0o700,parents=True,exist_ok=False);os.chown(a.output,1001,1001);rows=[]
 (a.output/'job-inputs.json').write_text(json.dumps({name:hashlib.sha256((a.job/name).read_bytes()).hexdigest()for name in required},indent=2)+'\n')
 for width,height in sizes:
  size=f'{width}x{height}';case=a.output/size;case.mkdir(mode=0o700);os.chown(case,1001,1001);unit='win95lx-audio-view-'+str(os.getpid())+'-'+size;cmd=['systemd-run','--wait','--pipe','--unit='+unit,'--property=User=win95','--property=Group=win95','--property=UMask=0077','--property=KillMode=control-group','--property=RuntimeMaxSec=150','--setenv=PYTHONDONTWRITEBYTECODE=1','--setenv=PATH='+str(a.job)+':/usr/local/bin:/usr/bin:/bin','/usr/bin/python3','-I','-B',str(a.job/'check_theme_audio.py'),'--source',str(a.source),'--assets',str(a.assets),'--size',size,'--expected-uid','1001','--output',str(case/'capture')]
  start=time.monotonic()
  with(case/'terminal.log').open('x')as log:r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=160)
  result=case/'capture/result.json';value=json.loads(result.read_text())if result.exists()else{};row=dict(size=size,returncode=r.returncode,passed=r.returncode==0 and value.get('passed')is True,checks=len(value.get('rows',())),seconds=round(time.monotonic()-start,3));rows.append(row);(a.output/'summary.json').write_text(json.dumps(dict(rows=rows,complete=len(rows)==len(sizes)),indent=2));print(json.dumps(row),flush=True)
  if not row['passed']and not a.keep_going:break
 return any(not row['passed']for row in rows)or len(rows)!=len(sizes)
if __name__=='__main__':raise SystemExit(main())

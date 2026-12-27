#!/usr/bin/env python3
"""Real local installer/reinstall/remove regression for one disposable fixture.

Only the isolated KVM guest and win95lx-setup-roundtrip-fixture are accepted.
"""
import argparse,json,os,subprocess,sys,time
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--deb',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert os.geteuid()==0 and os.uname().nodename=='win95lx-clockqa'and subprocess.check_output(['systemd-detect-virt'],text=True).strip()=='kvm'
 sys.path.insert(0,str(a.source));from win95lx.control_panel.package_service import PackageEngine,registry
 from win95lx.control_panel.local_installer import LocalInstaller
 package='win95lx-setup-roundtrip-fixture';assert subprocess.check_output(['dpkg-deb','-f',str(a.deb),'Package'],text=True).strip()==package
 assert subprocess.run(['dpkg-query','-W',package],capture_output=True).returncode!=0
 a.output.mkdir(mode=0o700,parents=True,exist_ok=False);engine=PackageEngine(registry(dict(schema=1,peer_uid=a.deb.stat().st_uid,programmes=[dict(id='fixture-anchor',label='Fixture anchor',packages=['win95lx-test-noop'])])),journal=a.output/'last-transaction.json');(a.output/'staged').mkdir(mode=0o700);local=LocalInstaller(engine,a.output/'staged',a.deb.stat().st_uid,subprocess.check_output(['dpkg','--print-architecture'],text=True).strip());rows=[]
 def wait(ident):
  start=time.monotonic()
  while time.monotonic()-start<90:
   value=engine.operation(dict(op='poll',job=ident))
   if value['state']in ('done','failed','cancelled'):return value
   time.sleep(.05)
  raise TimeoutError('Fixture installer did not finish.')
 for name in ('install','reinstall','remove'):
  start=time.monotonic()
  if name=='remove':plan=local.remove_plan(str(a.deb));job=engine.start(plan['token'])
  else:plan=local.plan(str(a.deb),reinstall=name=='reinstall');job=local.start(plan['token'])
  value=wait(job['job']);status=subprocess.run(['dpkg-query','-W','-f=${db:Status-Status}',package],capture_output=True,text=True)
  passed=value['state']=='done'and(status.stdout=='installed'if name!='remove'else status.stdout!='installed');rows.append(dict(operation=name,passed=passed,state=value['state'],message=value['message'],status=status.stdout,seconds=round(time.monotonic()-start,3)));(a.output/'result.json').write_text(json.dumps(dict(rows=rows,passed=all(r['passed']for r in rows)),indent=2));print(json.dumps(rows[-1]),flush=True);assert passed
 audit=subprocess.run(['dpkg','--audit'],capture_output=True,text=True);assert audit.returncode==0 and not audit.stdout.strip()
 print('Fixture roundtrip and package audit passed.',flush=True)
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Read-only evidence: active NM IPv4 plus independent kernel/resolver queries.

Does not change a profile, route, DNS setting or authorization policy.
"""
import argparse,hashlib,json,os,platform,subprocess,sys,time
from dataclasses import asdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT/'src');p.add_argument('--device',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 source=a.source.resolve();sys.path.insert(0,str(source))
 from win95lx.control_panel import network_runtime as runtime,network_preferences as preferences
 from win95lx.control_panel.network_preferences import NetworkManager
 runtime.device_name(a.device)
 for module in (runtime,preferences):assert Path(module.__file__).resolve().is_relative_to(source)
 assert not a.output.exists();os.umask(0o077);a.output.mkdir(parents=True,mode=0o700)
 start=time.perf_counter();manager=NetworkManager();live=profile=None;verified=False;error=None
 try:
  live=runtime.read_runtime(manager.run,a.device);state=manager.preferences();profile=next((c for c in state.connections if c.uuid==live.profile_uuid),None)
  if profile is None or not profile.active:raise preferences.NetworkError('No matching active connection profile was found.')
  runtime.verify_runtime(profile,live);verified=True
 except (preferences.NetworkError,ValueError)as failure:error=str(failure)
 def read(command,json_output=False):
  try:
   result=subprocess.run(command,check=True,capture_output=True,text=True,timeout=5,env={**os.environ,'LC_ALL':'C'})
   if len(result.stdout)>65536:raise ValueError('Readback too large')
   return dict(available=True,value=json.loads(result.stdout)if json_output else result.stdout.strip())
  except (OSError,ValueError,subprocess.SubprocessError):return dict(available=False,reason='The independent readback command is unavailable or failed.')
 kernel=read(['ip','-j','-4','address','show','dev',a.device],True)
 routes=read(['ip','-j','-4','route','show','table','all','dev',a.device],True)
 resolver=read(['resolvectl','dns',a.device])
 expected=set(live.addresses)if live else set();actual=set()
 if kernel['available']:
  for device in kernel['value']:
   for address in device.get('addr_info',[]):
    if address.get('family')=='inet':actual.add(str(address['local'])+'/'+str(address['prefixlen']))
 address_match=live is not None and kernel['available']and expected.issubset(actual)
 # This records resolver inputs, not DNS query success or Internet availability.
 result=dict(passed=verified and address_match,device=a.device,uid=os.geteuid(),runtime=asdict(live)if live else None,profile_uuid=profile.uuid if profile else None,profile_verified=verified,error=error,kernel_addresses=kernel,kernel_routes=routes,resolver=resolver,kernel_address_match=address_match,seconds=round(time.perf_counter()-start,3),python=platform.python_version(),source_sha256={str(Path(m.__file__).resolve().relative_to(source)):hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()for m in(runtime,preferences)},scope=__doc__)
 (a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k]for k in('passed','device','uid','kernel_address_match','seconds')}));return not result['passed']
if __name__=='__main__':raise SystemExit(main())

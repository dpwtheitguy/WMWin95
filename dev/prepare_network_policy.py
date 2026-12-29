#!/usr/bin/env python3
"""Prepare a protected hardware-bound policy candidate in a recognized guest.

Setup only. Does not install the policy/service or change networking. The
installer still reviews/deploys the candidate and validates normal-user effects.
"""
import argparse,hashlib,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT/'src');p.add_argument('--peer-uid',type=int,required=True);p.add_argument('--uuid',action='append',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();source=a.source.resolve();sys.path.insert(0,str(source))
 from win95lx.guest_identity import is_development_guest
 from win95lx.control_panel.network_preferences import NetworkManager
 from win95lx.control_panel import network_policy
 if os.geteuid()!=0 or not is_development_guest():p.error('Setup requires the recognized Win95LX guest.')
 assert Path(network_policy.__file__).resolve().is_relative_to(source)
 # Candidate path is explicit, fresh, private and never the live service policy.
 output=a.output.absolute()
 if '..'in output.parts:p.error('Policy candidate path cannot contain parent traversal.')
 if output==Path('/etc/win95lx/network-policy.json'):p.error('Prepare a separate candidate; live policy replacement belongs to deployment.')
 if any(parent.is_symlink()for parent in output.parents):p.error('Policy candidate path cannot contain symlinks.')
 output.parent.mkdir(parents=True,exist_ok=True,mode=0o700);parent=output.parent.stat()
 if parent.st_uid!=0 or parent.st_mode&0o022:p.error('Policy candidate needs a protected root-owned parent directory.')
 state=NetworkManager().preferences();document=network_policy.prepare_policy(state,a.uuid,a.peer_uid)
 data=(json.dumps(document,indent=2)+'\n').encode()
 descriptor=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:
  with os.fdopen(descriptor,'wb')as stream:stream.write(data);stream.flush();os.fsync(stream.fileno())
 except BaseException:
  output.unlink(missing_ok=True);raise
 print(json.dumps(dict(prepared=True,profiles=len(document['profiles']),policy_sha256=hashlib.sha256(data).hexdigest(),scope='Candidate only; not installed and no network mutation')));return 0
if __name__=='__main__':raise SystemExit(main())

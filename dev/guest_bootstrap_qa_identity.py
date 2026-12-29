#!/usr/bin/env python3
"""Bootstrap only an explicitly identified QEMU/KVM QA clone's stable marker.

Setup tool, not an applet or privilege grant. Requires root and exact expected
DMI UUID plus hostname. Does not install services/policy or change hostname.
"""
import argparse,json,os,re,socket,stat,subprocess
from pathlib import Path


def validate_target(expected_uuid,expected_hostname,*,uid,vendor,virtualization,actual_uuid,hostname,machine_id):
 if uid!=0 or vendor!='QEMU'or virtualization!='kvm':raise ValueError('Root inside the expected QEMU/KVM guest is required.')
 if re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',expected_uuid)is None or expected_uuid!=actual_uuid:raise ValueError('The QA guest UUID does not match.')
 if not expected_hostname.startswith('win95lx-')or expected_hostname!=hostname:raise ValueError('The QA guest hostname does not match.')
 if re.fullmatch(r'[0-9a-f]{32}',machine_id)is None:raise ValueError('The guest machine identity is invalid.')
 return machine_id+'\n'


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--expected-uuid',required=True);p.add_argument('--expected-hostname',required=True);a=p.parse_args()
 identity=validate_target(a.expected_uuid,a.expected_hostname,uid=os.geteuid(),vendor=Path('/sys/class/dmi/id/sys_vendor').read_text().strip(),virtualization=subprocess.check_output(['systemd-detect-virt'],text=True,timeout=5).strip(),actual_uuid=Path('/sys/class/dmi/id/product_uuid').read_text().strip(),hostname=socket.gethostname(),machine_id=Path('/etc/machine-id').read_text().strip())
 folder=Path('/etc/win95lx');marker=folder/'guest-id'
 if folder.is_symlink():raise ValueError('The identity directory must not be a symlink.')
 folder.mkdir(mode=0o755,exist_ok=True);info=folder.stat()
 if info.st_uid!=0 or info.st_mode&0o022:raise ValueError('The identity directory is not protected.')
 if marker.exists()or marker.is_symlink():
  info=marker.lstat()
  if not stat.S_ISREG(info.st_mode)or info.st_uid!=0 or info.st_mode&0o022 or marker.read_text()!=identity:raise ValueError('Existing identity requires separate recovery; refusing replacement.')
  created=False
 else:
  descriptor=os.open(marker,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
  with os.fdopen(descriptor,'w')as stream:stream.write(identity);stream.flush();os.fsync(stream.fileno())
  created=True
 print(json.dumps(dict(verified=True,created=created,scope='Stable QA identity only; no services, policies or hostname changed')))
if __name__=='__main__':main()

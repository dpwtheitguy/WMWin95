#!/usr/bin/env python3
"""Run a reviewed guest script using authenticated sudo; never sudo on the host."""
import argparse,json,subprocess,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def run(script,project_root=ROOT):
    root=Path(project_root).resolve()
    payload=Path(script).read_bytes()
    # Concurrent jobs must not replace a script while a remote shell reads it.
    remote='/home/developer/win95lx-reviewed-'+uuid.uuid4().hex+'.sh'
    ssh=['ssh','-i',str(root/'private/run/guest_ed25519'),'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+str(root/'private/run/installed_known_hosts'),'-p','22295','developer@127.0.0.1']
    password=json.loads((root/'private/run/development-credentials.json').read_text())['password']
    try:
        subprocess.run(ssh+['umask 077; cat > '+remote],input=payload,check=True)
        subprocess.run(ssh+['sudo -S -p "" /bin/sh '+remote],input=(password+'\n').encode(),check=True)
    finally:
        subprocess.run(ssh+['rm -f -- '+remote],check=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('script',type=Path)
    parser.add_argument('--project-root',type=Path,default=ROOT,help='Checkout holding the private guest connection inputs.')
    args=parser.parse_args();run(args.script,args.project_root)

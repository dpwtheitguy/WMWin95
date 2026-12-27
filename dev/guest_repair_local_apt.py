#!/usr/bin/env python3
"""Review ONLY the known pre-dpkg local-APT pathname failure in a dev guest.

No general force-clear option. Other failures require a separate repair plan.
"""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path

ERROR='Internal Error, Pathname to install is not absolute'

def verify(journal,operation,inventory,audit,apt_check):
    if journal.get('state')!='failed'or journal.get('recovery_required')is not True:raise ValueError('No failed recovery transaction to review.')
    if operation.get('phase')!='local-install'or operation.get('returncode')!=100 or ERROR not in operation.get('stderr',''):raise ValueError('Not the verified pre-dpkg local pathname failure.')
    output=operation.get('stdout','')
    if any(word in output for word in ('Preparing to unpack','Unpacking ','Setting up ','Removing ','Selecting previously unselected')):raise ValueError('A package mutation may have started.')
    if hashlib.sha256(inventory.encode()).hexdigest()!=journal.get('plan',{}).get('inventory'):raise ValueError('Installed package state changed; do not clear recovery automatically.')
    if audit.strip()or apt_check:raise ValueError('Package database or dependency checks require repair.')
    return dict(classification='apt-local-pathname-before-dpkg',inventory_sha256=hashlib.sha256(inventory.encode()).hexdigest(),dpkg_audit_empty=True,apt_check_returncode=0)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--apply',action='store_true');a=p.parse_args()
    if os.geteuid()!=0 or os.uname().nodename not in ('win95lx-dev','win95lx-clockqa')or subprocess.check_output(['systemd-detect-virt'],text=True).strip()!='kvm':raise SystemExit('Authorized development KVM guest only.')
    root=Path('/var/lib/win95lx/packages');path=root/'last-transaction.json';raw=path.read_bytes();journal=json.loads(raw)
    lines=(root/'resolver-and-transactions.log').read_text().splitlines();operation=next(json.loads(line)for line in reversed(lines)if json.loads(line).get('phase')=='local-install')
    env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C','DEBIAN_FRONTEND':'noninteractive'}
    def run(args):return subprocess.run(args,capture_output=True,text=True,timeout=30,env=env,stdin=subprocess.DEVNULL)
    def inventory():
        r=run(['/usr/bin/dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Status}\n']);r.check_returncode();return r.stdout
    audit=run(['/usr/bin/dpkg','--audit']);audit.check_returncode();check=run(['/usr/bin/apt-get','check']);receipt=verify(journal,operation,inventory(),audit.stdout,check.returncode);receipt['journal_sha256']=hashlib.sha256(raw).hexdigest()
    if not a.apply:print(json.dumps(dict(verified=True,applied=False,**receipt),indent=2));return
    subprocess.run(['systemctl','stop','win95lx-packages'],check=True,timeout=10)
    try:
        if path.read_bytes()!=raw:raise ValueError('Transaction changed during review.')
        verify(journal,operation,inventory(),run(['/usr/bin/dpkg','--audit']).stdout,run(['/usr/bin/apt-get','check']).returncode)
        backup=root/('recovery-review-'+str(time.time_ns())+'.json');backup.write_bytes(raw);backup.chmod(0o600)
        journal['recovery_required']=False;journal['recovery_review']=receipt
        temp=path.with_suffix('.review-new');temp.write_text(json.dumps(journal)+'\n');temp.chmod(0o600);temp.replace(path)
        print(json.dumps(dict(verified=True,applied=True,failed_transaction_retained=True,**receipt),indent=2),flush=True)
    finally:subprocess.run(['systemctl','start','win95lx-packages'],check=True,timeout=10)
if __name__=='__main__':main()

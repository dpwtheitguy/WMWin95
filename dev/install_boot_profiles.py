#!/usr/bin/env python3
"""Install prepared boot branding in the explicitly authorized development VM."""
import argparse,json,os,pwd,shutil,socket,subprocess,hashlib,time
from pathlib import Path,PurePosixPath


def command(args):
    result=subprocess.run(args,capture_output=True,text=True,timeout=180)
    print(json.dumps({'command':args,'returncode':result.returncode,'stdout':result.stdout[-16000:],'stderr':result.stderr[-16000:]}),flush=True)
    result.check_returncode();return result.stdout


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--code',type=Path,required=True);p.add_argument('--theme',type=Path,required=True);p.add_argument('--user',default='win95');a=p.parse_args()
    if os.geteuid()!=0 or socket.gethostname()not in('win95lx-dev','win95lx-clockqa'):
        raise SystemExit('This setup command is only for the authorized development guest.')
    if subprocess.check_output(['systemd-detect-virt'],text=True).strip()!='kvm':raise SystemExit('Expected the development KVM guest.')
    account=pwd.getpwnam(a.user)
    if account.pw_uid<1000:raise SystemExit('Expected a non-admin desktop account.')
    a.code=a.code.resolve();a.theme=a.theme.resolve();manifest=json.loads((a.theme/'profiles.json').read_text())
    if manifest['schema']!=1 or manifest['profiles']!=['classic','ie4','plus']:raise ValueError('Invalid prepared boot profiles.')
    for name,digest in manifest['files'].items():
        rel=PurePosixPath(name)
        if rel.is_absolute()or '..'in rel.parts:raise ValueError('Invalid prepared boot member.')
        file=a.theme/name
        if file.is_symlink()or not file.is_file()or hashlib.sha256(file.read_bytes()).hexdigest()!=digest:raise ValueError('Changed prepared boot artwork: '+name)
    command(['dpkg-query','-W','-f=${binary:Package} ${Version}\n','plymouth','initramfs-tools','grub-common','grub2-common'])
    plugin=Path(command(['plymouth','--get-splash-plugin-path']).strip())/'script.so'
    if not plugin.is_file():raise SystemExit('The Plymouth script plugin must be installed by setup.')
    backup=Path('/var/lib/win95lx')/('boot-setup-'+time.strftime('%Y%m%d-%H%M%S'));backup.mkdir(parents=True)
    theme=Path('/usr/share/plymouth/themes/win95lx')
    if theme.is_symlink():raise ValueError('A redirected boot theme cannot be replaced.')
    previous=command(['update-alternatives','--query','default.plymouth']);(backup/'alternatives.txt').write_text(previous)
    if theme.exists():shutil.copytree(theme,backup/'theme')
    if theme.exists():shutil.rmtree(theme)
    shutil.copytree(a.theme,theme)
    for file in theme.rglob('*'):
        if file.is_file():file.chmod(0o644)
        elif file.is_dir():file.chmod(0o755)
    root=Path('/usr/lib/win95lx/boot-branding');package=root/'win95lx/control_panel';package.mkdir(parents=True,exist_ok=True)
    for rel in('win95lx/__init__.py','win95lx/control_panel/__init__.py','win95lx/control_panel/theme_appearance.py','win95lx/control_panel/desktop_enhancements.py','win95lx/control_panel/boot_branding.py'):
        dest=root/rel;shutil.copyfile(a.code/rel,dest);dest.chmod(0o644)
    init=Path('/etc/initramfs-tools/scripts/init-top/00-win95lx-profile');init.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(a.code/'win95lx/packaging/plymouth/00-win95lx-profile',init);init.chmod(0o755)
    hook=Path('/etc/initramfs-tools/hooks/win95lx-boot-profiles')
    hook.write_text('''#!/bin/sh
PREREQ="plymouth"
case "${1:-}" in prereqs) echo "$PREREQ"; exit 0 ;; esac
set -eu
mkdir -p "$DESTDIR/usr/share/plymouth/themes"
cp -a /usr/share/plymouth/themes/win95lx "$DESTDIR/usr/share/plymouth/themes/"
''');hook.chmod(0o755)
    settings=Path(account.pw_dir)/'.config/win95lx/desktop-enhancements.json'
    for directory in(settings.parent.parent,settings.parent):
        if directory.is_symlink():raise ValueError('A redirected settings directory cannot be configured.')
        if not directory.exists():directory.mkdir();os.chown(directory,account.pw_uid,account.pw_gid)
    if settings.is_symlink():raise ValueError('A redirected desktop settings file cannot be configured.')
    if not settings.exists():
        fd=os.open(settings,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w')as f:f.write('{"schema":1,"ie4":true,"plus":true}\n');os.fchown(f.fileno(),account.pw_uid,account.pw_gid)
    config=Path('/etc/win95lx/boot-branding.json');config.parent.mkdir(parents=True,exist_ok=True)
    config.write_text(json.dumps({'schema':1,'uid':account.pw_uid,'settings':str(settings)},indent=2)+'\n');config.chmod(0o644)
    unit=Path('/etc/systemd/system/win95lx-boot-branding.service')
    unit.write_text('''[Unit]
Description=Win95LX next-boot artwork synchronization
After=local-fs.target
StartLimitIntervalSec=60
StartLimitBurst=3
[Service]
Type=oneshot
Environment=PYTHONPATH=/usr/lib/win95lx/boot-branding
ExecStart=/usr/bin/python3 -B -m win95lx.control_panel.boot_branding
TimeoutStartSec=150
Restart=on-failure
RestartPreventExitStatus=1
RestartSec=5
''')
    path=Path('/etc/systemd/system/win95lx-boot-branding.path')
    path.write_text('''[Unit]
Description=Watch Win95LX desktop component choices
[Path]
PathChanged='''+str(settings)+'''
Unit=win95lx-boot-branding.service
[Install]
WantedBy=multi-user.target
''')
    command(['update-alternatives','--install','/usr/share/plymouth/themes/default.plymouth','default.plymouth',str(theme/'win95lx.plymouth'),'50'])
    command(['update-alternatives','--set','default.plymouth',str(theme/'win95lx.plymouth')])
    command(['update-initramfs','-u','-k',os.uname().release])
    command(['systemctl','daemon-reload']);command(['systemctl','enable','--now','win95lx-boot-branding.path'])
    command(['systemctl','start','win95lx-boot-branding.service'])
    listing=command(['lsinitramfs','/boot/initrd.img-'+os.uname().release])
    for member in('scripts/init-top/00-win95lx-profile','usr/share/plymouth/themes/win95lx/classic.script','usr/share/plymouth/themes/win95lx/ie4.script','usr/share/plymouth/themes/win95lx/plus.script'):
        if member not in listing.splitlines():raise RuntimeError('Boot artifact not included in initramfs: '+member)
    print(json.dumps({'passed':True,'backup':str(backup),'status':json.loads(Path('/var/lib/win95lx/boot-branding.json').read_text())}),flush=True)


if __name__=='__main__':main()

"""Next-boot branding from the same desktop flags; privileged setup boundary.

The desktop only saves its two booleans. A setup-installed path service owns
the fixed GRUB drop-in; no applet runs update-grub or installs dependencies.
"""
from pathlib import Path
import hashlib,json,os,stat,subprocess
from win95lx.control_panel.desktop_enhancements import read
from win95lx.control_panel.theme_appearance import _replace_appearance_bytes

PROFILES=('classic','ie4','plus')

class SettingsChanged(RuntimeError):pass


def profile(settings):
    settings.validate()
    return 'plus'if settings.plus else'ie4'if settings.ie4 else'classic'


def grub_config(name):
    if name not in PROFILES:raise ValueError('Unknown startup artwork profile.')
    return ('# Managed by Win95LX Desktop Enhancements.\n'
            'GRUB_CMDLINE_LINUX_DEFAULT="${GRUB_CMDLINE_LINUX_DEFAULT} win95lx.boot='+name+'"\n').encode('ascii')


def protected(path,uid,limit):
    path=Path(path);info=path.lstat()
    if not stat.S_ISREG(info.st_mode)or info.st_uid!=uid or info.st_mode&0o022 or info.st_size>limit:
        raise ValueError('Startup settings are not a protected regular file.')
    with path.open('rb')as stream:
        opened=os.fstat(stream.fileno())
        if (info.st_dev,info.st_ino)!=(opened.st_dev,opened.st_ino):raise ValueError('Startup settings changed during inspection.')
        raw=stream.read(limit+1)
    if len(raw)>limit:raise ValueError('Startup settings are too large.')
    return raw


class BootBranding:
    def __init__(self,settings,uid,grub,status,theme,*,run=None):
        self.settings=Path(settings);self.uid=uid;self.grub=Path(grub)
        self.status=Path(status);self.theme=Path(theme);self.run=run or subprocess.run
    def save_status(self,value):
        _replace_appearance_bytes(self.status,(json.dumps(value,indent=2)+'\n').encode())
        self.status.chmod(0o644)
    def regenerate(self):
        result=self.run(['/usr/sbin/update-grub'],stdin=subprocess.DEVNULL,
                        capture_output=True,text=True,timeout=60,
                        env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C'})
        if result.returncode:raise RuntimeError('The startup menu could not be updated.')
        return (result.stdout+result.stderr)[-12000:]
    def sync(self):
        raw=protected(self.settings,self.uid,4096)
        observed,settings=read(self.settings)
        if observed!=raw:raise SettingsChanged('Desktop component settings changed during inspection.')
        name=profile(settings);digest=hashlib.sha256(raw).hexdigest()
        # Only preinstalled, root-owned curated scripts can be selected.
        protected(self.theme/(name+'.script'),0,131072)
        before=self.grub.read_bytes()if self.grub.exists()else None
        candidate=grub_config(name)
        changed=before!=candidate
        try:
            if changed:
                _replace_appearance_bytes(self.grub,candidate)
                log=self.regenerate()
            else:log='Startup menu already selects this profile.'
        except Exception as failure:
            try:
                if before is None:self.grub.unlink(missing_ok=True)
                else:_replace_appearance_bytes(self.grub,before)
                self.regenerate()
                recovery=False
            except Exception:recovery=True
            self.save_status(dict(schema=1,profile=name,settings_sha256=digest,passed=False,recovery_required=recovery,error=str(failure)))
            raise
        current=protected(self.settings,self.uid,4096)
        if current!=raw:raise SettingsChanged('Desktop settings changed again; startup synchronization will retry.')
        result=dict(schema=1,profile=name,settings_sha256=digest,passed=True,recovery_required=False,changed=changed,log=log)
        self.save_status(result)
        return result


def main():
    if os.geteuid()!=0:raise SystemExit('Startup synchronization belongs to the installed system service.')
    config=Path('/etc/win95lx/boot-branding.json')
    data=json.loads(protected(config,0,8192))
    if (set(data)!={'schema','uid','settings'}or type(data['schema'])is not int or data['schema']!=1
            or type(data['uid'])is not int or data['uid']<1000 or not isinstance(data['settings'],str)):
        raise SystemExit('Invalid installed startup settings.')
    try:
        BootBranding(data['settings'],data['uid'],'/etc/default/grub.d/95-win95lx-desktop.cfg',
                     '/var/lib/win95lx/boot-branding.json','/usr/share/plymouth/themes/win95lx').sync()
    except SettingsChanged:raise SystemExit(75)


if __name__=='__main__':main()

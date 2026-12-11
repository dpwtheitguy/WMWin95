"""Read-only APT plan for a verified service-owned DEB. Never commits changes."""
from dataclasses import dataclass,replace
import re
import subprocess
from win95lx.control_panel.deb_package import DebError

@dataclass(frozen=True)
class PackageChange:
    operation: str
    package: str
    old_version: str
    new_version: str

@dataclass(frozen=True)
class LocalDebPlan:
    package: str
    version: str
    sha256: str
    changes: tuple
    requires_download: bool
    reinstall: bool = False


def parse_plan(output):
    changes=[]
    for line in output.splitlines():
        if line.startswith(('Remv ', 'Purg ')):
            raise DebError('This installation would remove software. No programs were changed.')
        if line.startswith('Inst '):
            match=re.fullmatch(r'Inst ([a-z0-9][a-z0-9+.:_-]*) (?:\[([^\]]+)\] )?\(([^ ]+) .+\)',line)
            if not match:
                raise DebError('The dependency plan could not be read.')
            changes.append(PackageChange('update' if match[2] else 'install',match[1],match[2] or '',match[3]))
    if len(changes)>256:
        raise DebError('This installation requires too many component changes.')
    if len({c.package for c in changes})!=len(changes):
        raise DebError('The dependency plan contains conflicting changes.')
    return tuple(changes)


def resolve(staging, staged, *, architecture, run=subprocess.run, reinstall=False):
    """Use a fixed simulation command and verify the snapshot before and after."""
    if type(reinstall) is not bool:
        raise DebError('Invalid reinstall option.')
    if staged.info.architecture not in ('all',architecture):
        raise DebError('This package is for a different kind of computer.')
    path=staging.verify(staged)
    try:
        result=run(['/usr/bin/apt-get','-s','--no-remove','--no-install-recommends']+(['--reinstall'] if reinstall else [])+['install','--',str(path)],
                   capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=45,
                   env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C','DEBIAN_FRONTEND':'noninteractive'})
    except (OSError,subprocess.TimeoutExpired) as error:
        raise DebError('The dependency plan could not be prepared. Please try again.') from error
    staging.verify(staged)
    if result.returncode:
        raise DebError('The package dependencies could not be resolved. No programs were changed.')
    if len(result.stdout)>2*1024*1024:
        raise DebError('The dependency plan is too large.')
    changes=parse_plan(result.stdout)
    if reinstall:
        changes=tuple(replace(c,operation="reinstall") if c.package.split(":")[0]==staged.info.package and c.old_version==c.new_version else c for c in changes)
    # Repository components may require downloads; this is not an exact byte estimate.
    needs_download=any(c.package.split(':')[0]!=staged.info.package for c in changes)
    return LocalDebPlan(staged.info.package,staged.info.version,staged.info.sha256,changes,needs_download,reinstall)

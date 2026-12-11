"""Bounded local DEB inspection. No installation or privilege changes."""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

MAX_BYTES = 256 * 1024 * 1024
FIELDS = ('Package', 'Version', 'Architecture', 'Maintainer', 'Description')

class DebError(RuntimeError):
    pass

@dataclass(frozen=True)
class DebInfo:
    package: str
    version: str
    architecture: str
    maintainer: str
    description: str
    sha256: str
    size: int


def inspect_deb(path, *, run=subprocess.run, max_bytes=MAX_BYTES):
    """Inspect a private snapshot, so metadata and digest describe identical bytes.

    This snapshot is deliberately not an installation ticket. The privileged
    installation service must independently stage and bind its own reviewed copy.
    """
    try:
        fd = os.open(Path(path), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as source, tempfile.TemporaryDirectory(prefix='win95lx-deb-') as folder:
            before = os.fstat(source.fileno())
            if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= max_bytes:
                raise DebError('Select a regular package file smaller than 256 MB.')
            snapshot = Path(folder) / 'package.deb'
            digest = hashlib.sha256()
            size = 0
            with snapshot.open('wb') as output:
                while chunk := source.read(1024 * 1024):
                    size += len(chunk)
                    if size > max_bytes:
                        raise DebError('The package file is too large.')
                    digest.update(chunk)
                    output.write(chunk)
            after = os.fstat(source.fileno())
            if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                raise DebError('The package changed while it was being read. Please try again.')
            # Fixed field names and snapshot path; never interpolate a shell command.
            with tempfile.TemporaryFile() as captured:
                result = run(['/usr/bin/dpkg-deb', '--field', str(snapshot), *FIELDS],
                             stdout=captured, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL, timeout=10,
                             env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'})
                if result.returncode:
                    raise DebError('This file is not a readable Debian package.')
                captured.seek(0)
                raw = captured.read(65537)
                if len(raw) > 65536:
                    raise DebError('The package information is too large.')
            values = {}
            current = None
            for line in raw.decode('utf-8', errors='replace').splitlines():
                if line.startswith((' ', '\t')) and current:
                    values[current] += '\n' + line[1:]
                else:
                    key, separator, value = line.partition(':')
                    if not separator or key not in FIELDS or key in values:
                        raise DebError('The package information is invalid.')
                    values[key] = value.lstrip(); current = key
            if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*', values.get('Package', '')):
                raise DebError('The package name is invalid.')
            if not values.get('Version') or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', values.get('Architecture', '')):
                raise DebError('The package version or architecture is missing.')
            return DebInfo(*(values.get(field, '') for field in FIELDS), digest.hexdigest(), size)
    except DebError:
        raise
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DebError('The package could not be read. Check the file and try again.') from error


def installed_version(package, *, run=subprocess.run):
    """Read installed state for maintenance UI; service rechecks before committing."""
    if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*', package):
        raise DebError('Invalid package name.')
    try:
        result=run(['/usr/bin/dpkg-query','-W','-f=${Version}\t${db:Status-Status}',package],
                   capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=8,
                   env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
        if result.returncode==1:
            return None
        if result.returncode:
            raise DebError('Installed program information is unavailable.')
        version,separator,status=result.stdout.strip().partition('\t')
        if not separator:
            raise DebError('Installed program information is incomplete.')
        return version if status=='installed' else None
    except (OSError,subprocess.TimeoutExpired) as error:
        raise DebError('Installed program information could not be read.') from error

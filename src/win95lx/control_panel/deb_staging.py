"""Service-owned local-package snapshots; callers supply the authenticated UID.

No installation, command execution, or path from the client is forwarded to APT.
The service will resolve the resulting owned copy in a separate reviewed plan.
"""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import secrets
import stat
from win95lx.control_panel.deb_package import DebError, MAX_BYTES, inspect_deb

@dataclass(frozen=True)
class StagedDeb:
    path: Path
    info: object

class DebStaging:
    def __init__(self, directory, *, owner_uid=0):
        self.directory = Path(directory)
        self.owner_uid = owner_uid

    def check_directory(self):
        info = self.directory.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != self.owner_uid or info.st_mode & 0o077:
            raise DebError('The installation staging directory is not configured correctly.')

    def stage(self, source, peer_uid):
        self.check_directory()
        if type(peer_uid) is not int or peer_uid < 0:
            raise DebError('Invalid installation session.')
        destination = self.directory / (secrets.token_hex(24) + '.deb')
        created = False
        try:
            fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
            with os.fdopen(fd, 'rb') as incoming:
                before = os.fstat(incoming.fileno())
                if not stat.S_ISREG(before.st_mode) or before.st_uid != peer_uid:
                    raise DebError('Select a package file owned by your account.')
                if not 0 < before.st_size <= MAX_BYTES:
                    raise DebError('The selected package is empty or too large.')
                outfd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                created = True
                with os.fdopen(outfd, 'wb') as output:
                    total = 0
                    while chunk := incoming.read(1024 * 1024):
                        total += len(chunk)
                        if total > MAX_BYTES:
                            raise DebError('The selected package is too large.')
                        output.write(chunk)
                    output.flush(); os.fsync(output.fileno())
                after = os.fstat(incoming.fileno())
                if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                    raise DebError('The selected package changed while it was being copied.')
            return StagedDeb(destination, inspect_deb(destination))
        except Exception as error:
            if created:
                destination.unlink(missing_ok=True)
            if isinstance(error, DebError):
                raise
            raise DebError('The package could not be prepared. Check the file and available disk space.') from error

    def verify(self, staged):
        self.check_directory()
        if type(staged) is not StagedDeb or staged.path.parent != self.directory:
            raise DebError('Invalid staged installation package.')
        fd = os.open(staged.path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != self.owner_uid or info.st_mode & 0o077 or info.st_size != staged.info.size:
                raise DebError('The staged installation package changed.')
            digest = hashlib.sha256()
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
            if digest.hexdigest() != staged.info.sha256:
                raise DebError('The staged installation package changed.')
        return staged.path

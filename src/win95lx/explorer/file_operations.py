"""Explorer clipboard and filesystem operations on the presented drive."""

from dataclasses import dataclass
import ctypes
import os
from pathlib import Path
import shutil
import stat


@dataclass(frozen=True)
class EntryIdentity:
    """Entry-only metadata, not a content fingerprint or an atomicity proof."""
    kind: str
    device: int
    inode: int
    mode: int
    size: int
    mtime_ns: int
    ctime_ns: int
    link_target: str | None = None


@dataclass(frozen=True)
class PathObservation:
    state: str
    identity: EntryIdentity | None = None
    error: str = ''
    error_errno: int | None = None


@dataclass(frozen=True)
class TransferReceipt:
    """Observed entry outcome; attempted means primitive invoked, not proven writes.

    committed is not durable/content-verified or permission to perform Undo.
    """
    requested_source: Path
    verb: str
    kind: str
    source: Path | None
    target: Path | None
    before_source: PathObservation
    before_target: PathObservation
    after_source: PathObservation
    after_target: PathObservation
    status: str
    mutation_attempted: bool
    error_chain: tuple[str, ...] = ()
    error_errno: int | None = None


@dataclass(frozen=True)
class TransferResult:
    clipboard: 'FileClipboard'
    destination: Path
    failures: tuple[str, ...]
    receipts: tuple[TransferReceipt, ...]


def _observe(path):
    if path is None:
        return PathObservation('not-observed')
    try:
        info = path.lstat()
        kind = ('symlink' if stat.S_ISLNK(info.st_mode) else
                'directory' if stat.S_ISDIR(info.st_mode) else
                'file' if stat.S_ISREG(info.st_mode) else 'other')
        target = os.readlink(path) if kind == 'symlink' else None
        return PathObservation('present', EntryIdentity(kind, info.st_dev, info.st_ino,
            info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns, target))
    except FileNotFoundError:
        return PathObservation('absent')
    except (OSError, RuntimeError, ValueError) as error:
        return PathObservation('unavailable', error=str(error), error_errno=getattr(error, 'errno', None))


def _error_chain(error):
    result = []
    seen = set()
    while error is not None and id(error) not in seen and len(result) < 8:
        seen.add(id(error)); result.append(str(error))
        error = error.__cause__ or error.__context__
    return tuple(result)


def _receipt(relative, move, source, target, before_source, before_target,
             status, attempted, error=None):
    after_source, after_target = _observe(source), _observe(target)
    chain = _error_chain(error)
    if attempted:
        if error is not None:
            unchanged = (before_source == after_source and before_target == after_target
                and before_source.state in ('present', 'absent')
                and before_target.state in ('present', 'absent'))
            status = 'failed' if unchanged else 'indeterminate'
        else:
            a, b = before_source.identity, after_target.identity
            verified = (before_source.state == 'present' and before_target.state == 'absent'
                        and after_target.state == 'present' and a.kind == b.kind)
            if move:
                verified = verified and after_source.state == 'absent' and (a.device, a.inode) == (b.device, b.inode)
            else:
                verified = verified and before_source == after_source
                if verified and a.kind == 'file': verified = a.size == b.size
            if verified and a.kind == 'symlink': verified = a.link_target == b.link_target
            status = 'committed' if verified else 'indeterminate'
    if status == 'indeterminate' and not chain:
        chain = ('The transfer returned, but its result could not be verified.',)
    return TransferReceipt(relative, 'move' if move else 'copy',
        before_source.identity.kind if before_source.identity else 'unknown', source, target,
        before_source, before_target, after_source, after_target, status, attempted, chain,
        getattr(error, 'errno', None))


class _UncertainCollision(RuntimeError):
    """Do not allocate another name after an uncertain mutating attempt."""


@dataclass(frozen=True)
class FileClipboard:
    sources: tuple[Path, ...] = ()
    move: bool = False

    def transfer(self, view, folder):
        destination = view.resolve(folder)
        failures = []
        remaining = []
        for relative in self.sources:
            try:
                parent = view.resolve(relative.parent)
                source = parent/relative.name
                if self.move and source == destination/source.name:
                    source.lstat()
                    continue
                if not self.move and parent == destination:
                    copy_with_new_name(source,destination)
                else:
                    transfer = move_entry if self.move else copy_entry
                    transfer(source, destination/source.name)
            except (OSError, RuntimeError, ValueError) as error:
                message = error.strerror if isinstance(error, OSError) else None
                failures.append(f"{relative.name}: {message or error}")
                remaining.append(relative)
        clipboard = FileClipboard(tuple(remaining), True) if self.move else self
        return clipboard, failures

    def transfer_detailed(self, view, folder):
        """Opt-in entry receipts; no inverse operations or Undo capability.

        Legacy transfer() remains unchanged. Uncertain results retain cut sources
        and must be reconciled, not blindly retried. Observations are not atomic.
        """
        destination = view.resolve(folder)
        receipts, failures, remaining = [], [], []
        for relative in self.sources:
            source = target = None
            receipt = None
            try:
                parent = view.resolve(relative.parent)
                source = parent/relative.name
                target = destination/source.name
                if self.move and source == target:
                    before_source, before_target = _observe(source), _observe(target)
                    try:
                        source.lstat()
                    except (OSError, RuntimeError, ValueError) as error:
                        receipt = _receipt(relative, True, source, target,
                            before_source, before_target, 'failed', False, error)
                        raise
                    receipt = _receipt(relative, True, source, target,
                        before_source, before_target, 'noop', False)
                else:
                    def perform(actual_target):
                        nonlocal receipt, target
                        target = actual_target
                        before_source, before_target = _observe(source), _observe(target)
                        try:
                            (move_entry if self.move else copy_entry)(source, target)
                        except (OSError, RuntimeError, ValueError) as error:
                            receipt = _receipt(relative, self.move, source, target,
                                before_source, before_target, 'failed', True, error)
                            if isinstance(error, FileExistsError) and receipt.status == 'indeterminate':
                                raise _UncertainCollision(str(error)) from error
                            raise
                        receipt = _receipt(relative, self.move, source, target,
                            before_source, before_target, 'committed', True)
                    if not self.move and parent == destination:
                        target = None  # No actual name exists until allocation attempts it.
                        _copy_with_new_name(source, destination, perform)
                    else:
                        perform(target)
            except (OSError, RuntimeError, ValueError) as error:
                if receipt is None:
                    receipt = _receipt(relative, self.move, source, target,
                        _observe(source), _observe(target), 'failed', False, error)
                elif receipt.status in ('committed', 'noop'):
                    # E.g. a wrapper fails after a successful naming operation.
                    receipt = TransferReceipt(relative, receipt.verb, receipt.kind,
                        receipt.source, receipt.target, receipt.before_source,
                        receipt.before_target, _observe(source), _observe(target),
                        'indeterminate', receipt.mutation_attempted, _error_chain(error),
                        getattr(error, 'errno', None))
            if receipt.status not in ('committed', 'noop'):
                failures.append(f"{relative.name}: {receipt.error_chain[0] if receipt.error_chain else 'The transfer failed.'}")
                remaining.append(relative)
            receipts.append(receipt)
        clipboard = FileClipboard(tuple(remaining), True) if self.move else self
        return TransferResult(clipboard, destination, tuple(failures), tuple(receipts))


def copy_with_new_name(source, destination):
    return _copy_with_new_name(source, destination, lambda target: copy_entry(source, target))


def _copy_with_new_name(source, destination, copier):
    existing = {path.name.casefold() for path in destination.iterdir()}
    for index in range(1,10001):
        prefix = 'Copy of ' if index == 1 else f'Copy ({index}) of '
        name = prefix+source.name
        if name.casefold() in existing:
            continue
        try:
            copier(destination/name)
            return destination/name
        except FileExistsError:
            existing.add(name.casefold())
    raise OSError('Could not allocate a name for the copy.')


def move_entry(source, target):
    # renameat2 preserves the original on failure and never replaces a target.
    libc = ctypes.CDLL(None, use_errno=True)
    rename = libc.renameat2
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    if rename(-100, os.fsencode(source), -100, os.fsencode(target), 1):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), target.name)


def copy_entry(source, target):
    mode = source.lstat().st_mode
    if stat.S_ISLNK(mode):
        target.symlink_to(source.readlink())
    elif stat.S_ISDIR(mode):
        if target.parent.resolve().is_relative_to(source.resolve()):
            raise ValueError('A folder cannot be copied into itself.')
        target.mkdir()
        try:
            shutil.copytree(source, target, symlinks=True, dirs_exist_ok=True)
        except (OSError, RuntimeError):
            shutil.rmtree(target)
            raise
    elif stat.S_ISREG(mode):
        created = False
        try:
            with source.open('rb') as original, target.open('xb') as copied:
                created = True
                shutil.copyfileobj(original, copied)
                shutil.copystat(source, target)
        except OSError:
            if created:
                target.unlink()
            raise
    else:
        raise OSError('This file type cannot be copied.')


def child_name(name):
    if not name or name in ('.', '..') or '/' in name or chr(92) in name or chr(0) in name:
        raise ValueError('Enter a valid file or folder name.')
    return name

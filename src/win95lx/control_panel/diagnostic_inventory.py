"""Bounded, read-only Linux facts for the period System Information adapter.

No Windows version, driver, resource percentage or hardware name is invented.
Collection runs off the GTK thread; optional commands never install packages.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import platform
import shutil
import subprocess
from threading import Event

from win95lx.control_panel.system_info import memory_info, cpu_name, inventory

CATEGORIES = ('System', 'Display', 'Printing', 'Running Applications', 'Kernel Modules')
MAX_TASKS = 4096


@dataclass(frozen=True)
class Snapshot:
    collected: str
    categories: dict
    warnings: tuple = ()

    def report(self, category=None):
        names = (category,) if category is not None else CATEGORIES
        lines = ['Win95LX System Information', 'Linux session facts',
                 'Collected: ' + self.collected, '']
        for name in names:
            lines.extend((name, '=' * len(name)))
            lines.extend(f'{key}\t{value}' for key, value in self.categories[name])
            lines.append('')
        if self.warnings:
            lines.extend(('Collection notes', *self.warnings, ''))
        return '\n'.join(lines)


def bounded_text(path, limit=262144):
    with Path(path).open('rb') as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f'{path}: data exceeds the collection limit')
    return data.decode('utf-8', errors='replace').strip()


def collect(*, proc=Path('/proc'), sys=Path('/sys'), root=Path('/'), display=(),
            cancelled=None, command=subprocess.run, which=shutil.which):
    cancelled = cancelled or Event()
    warnings = []

    def check():
        if cancelled.is_set():
            raise InterruptedError('System information collection cancelled')

    def text(path, default='Unavailable'):
        try:
            return bounded_text(path)
        except (OSError, ValueError) as error:
            warnings.append(str(error))
            return default

    check()
    mem = memory_info(proc)
    os_release = {}
    for line in text(root / 'etc/os-release', '').splitlines():
        key, sep, value = line.partition('=')
        if sep:
            os_release[key] = value.strip('"')
    rows = [('Desktop', 'Win95LX'), ('Operating system', os_release.get('PRETTY_NAME', platform.system())),
            ('Kernel', platform.release()), ('Architecture', platform.machine()),
            ('Computer name', platform.node()), ('Processor', cpu_name(proc)),
            ('Logical processors', str(os.cpu_count() or 1))]
    for key, label in (('MemTotal', 'Physical memory'), ('MemAvailable', 'Available memory'),
                       ('SwapTotal', 'Swap space'), ('SwapFree', 'Free swap space')):
        rows.append((label, f'{mem[key] // 1024:,} KB' if key in mem else 'Unavailable'))
    try:
        usage = shutil.disk_usage(root)
        rows.extend((('Root filesystem capacity', f'{usage.total:,} bytes'),
                     ('Root filesystem free space', f'{usage.free:,} bytes')))
    except OSError as error:
        warnings.append(str(error))
        rows.append(('Root filesystem', 'Unavailable: ' + str(error)))
    categories = {'System': tuple(rows)}
    check()
    devices = inventory(sys)
    categories['Display'] = tuple(display) + tuple(
        (device.name, device.driver or device.status) for device in devices
        if device.category == 'Display adapters')
    if not categories['Display']:
        categories['Display'] = (('Display', 'No display information was available'),)
    check()
    lpstat = which('lpstat')
    if lpstat is None:
        categories['Printing'] = (('Printing inventory', 'Unavailable: optional cups-client (lpstat) is not installed'),)
    else:
        try:
            result = command([lpstat, '-p', '-d'], text=True, capture_output=True,
                             timeout=4, check=False, env={**os.environ, 'LC_ALL': 'C'})
            output = (result.stdout + result.stderr).strip()
            if len(output) > 65536:
                output = output[:65536] + '\n[Output truncated at 64 KB]'
            categories['Printing'] = tuple((str(index + 1), line) for index, line in enumerate(output.splitlines())) or (
                ('Printing', 'No configured printers were reported'),)
            if result.returncode:
                warnings.append('Printing inventory: lpstat returned ' + str(result.returncode))
        except (OSError, subprocess.TimeoutExpired) as error:
            categories['Printing'] = (('Printing inventory', 'Unavailable: ' + str(error)),)
            warnings.append(str(error))
    check()
    tasks = []
    for path in sorted(proc.iterdir(), key=lambda p: (not p.name.isdecimal(), int(p.name) if p.name.isdecimal() else 0)):
        if not path.name.isdecimal():
            continue
        check()
        try:
            name = bounded_text(path / 'comm', 4096)
        except FileNotFoundError:
            continue  # A task can exit between listing and reading.
        except (OSError, ValueError) as error:
            warnings.append(f'PID {path.name}: {error}')
            continue
        tasks.append((path.name, name))
        if len(tasks) == MAX_TASKS:
            warnings.append(f'Running applications limited to {MAX_TASKS} processes')
            break
    categories['Running Applications'] = tuple(tasks) or (('Processes', 'No readable processes'),)
    modules = []
    for line in text(proc / 'modules', '').splitlines():
        fields = line.split()
        if len(fields) >= 3:
            modules.append((fields[0], f'{fields[1]} bytes; {fields[2]} users'))
    categories['Kernel Modules'] = tuple(modules) or (('Kernel modules', 'No readable module inventory; built-in drivers are not listed here'),)
    check()
    return Snapshot(datetime.now(timezone.utc).isoformat(timespec='seconds'), categories, tuple(warnings))


def write_report(path, snapshot, category=None):
    """Atomically replace a report, retaining any prior file on a failed write."""
    import tempfile
    path = Path(path)
    fd, name = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(snapshot.report(category))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass

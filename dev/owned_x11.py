"""Launch a GUI check on its own Xvfb and temporary desktop configuration."""
import os
from pathlib import Path
import select
import shutil
import subprocess
import sys
import tempfile


def owns_display(display, server_pid):
    if (not server_pid or display != os.environ.get('DISPLAY')
            or os.environ.get('WAYLAND_DISPLAY') or os.environ.get('GDK_BACKEND') != 'x11'):
        return False
    try:
        process = Path('/proc') / str(server_pid)
        command = (process / 'cmdline').read_bytes().split(b'\0')
        parent = next(line.split()[1] for line in (process / 'status').read_text().splitlines()
                      if line.startswith('PPid:'))
        return (process.stat().st_uid == os.geteuid() and int(parent) == os.getppid()
                and Path(os.fsdecode(command[0])).name == 'Xvfb'
                and b'-displayfd' in command and b'-nolisten' in command and b'tcp' in command)
    except (OSError, ValueError, IndexError, StopIteration):
        return False


def run(script, arguments, size='800x600', timeout=55):
    executable = shutil.which('Xvfb')
    if executable is None:
        raise RuntimeError('Xvfb is required by the development dependency profile.')
    with tempfile.TemporaryDirectory(prefix='win95lx-owned-x11-') as fixture_home:
        read, write = os.pipe()
        server = subprocess.Popen(
            [executable, '-displayfd', str(write), '-screen', '0', size + 'x24',
             '-nolisten', 'tcp', '-noreset'], pass_fds=(write,),
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.close(write)
        try:
            if not select.select([read], [], [], 10)[0]:
                raise RuntimeError('Owned Xvfb did not provide its display number.')
            env = os.environ.copy()
            env.pop('WAYLAND_DISPLAY', None)
            env.update(DISPLAY=':' + os.read(read, 32).decode().strip(), GDK_BACKEND='x11')
            for name in ('HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_DATA_HOME'):
                folder = Path(fixture_home) / name
                folder.mkdir()
                env[name] = str(folder)
            subprocess.run([sys.executable, str(Path(script).resolve()), '--child',
                            '--display-pid', str(server.pid), *arguments],
                           env=env, check=True, timeout=timeout)
        finally:
            os.close(read)
            server.terminate()
            server.wait(timeout=5)

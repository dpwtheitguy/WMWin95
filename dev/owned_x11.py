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



def stop_fixture_wine(fixture_home):
    """Stop only Wine prefixes created inside this owned temporary fixture."""
    root=Path(fixture_home)
    if root.is_symlink()or not root.name.startswith('win95lx-owned-x11-')or root.stat().st_uid!=os.geteuid():
        raise ValueError('An owned temporary X11 fixture is required.')
    prefixes=[]
    for path in root.rglob('prefix'):
        if path.is_symlink():raise ValueError('A fixture Wine prefix cannot be redirected.')
        if path.is_dir():
            if not path.resolve().is_relative_to(root.resolve()):raise ValueError('Wine prefix escaped the fixture.')
            prefixes.append(path)
    if not prefixes:return
    server=shutil.which('wineserver')
    if server is None:raise RuntimeError('Cannot finish the fixture Wine sessions.')
    for prefix in prefixes:
        env={**os.environ,'WINEPREFIX':str(prefix),'WINEARCH':'win32','WINEDEBUG':'-all'}
        for flag in ('-k','-w'):
            try:
                subprocess.run([server,flag],env=env,check=True,timeout=8,
                               stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            except subprocess.CalledProcessError as error:
                # wineserver -k reports1 without output when no server exists.
                # The mandatory -w below must still confirm shutdown succeeds.
                if flag=='-k'and error.returncode==1 and not error.stdout and not error.stderr:continue
                error.add_note('Owned Wine prefix '+str(prefix)+': '+(error.stderr or 'No stderr was captured.').strip())
                raise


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
            try:
                stop_fixture_wine(fixture_home)
            finally:
                server.terminate()
                server.wait(timeout=5)

"""Worker-owned, non-activating Wine preview parent with per-operation IPC.

The helper must be built/staged by setup. No package installation, GTK calls or
arbitrary commands are performed here. Use through runtime.launch(companion=).
"""
import hashlib,os,re,struct,subprocess,threading,time,uuid
from pathlib import Path

class PreviewCancelled(RuntimeError):pass

def decode_ready(raw):
    if type(raw)is not bytes or not 0<len(raw)<=256:raise ValueError('Invalid preview parent response.')
    try:
        rows=[line.split('=',1)for line in raw.decode('ascii').splitlines()]
        if len(rows)!=5 or any(len(row)!=2 for row in rows):raise ValueError()
        value=dict(rows)
        if set(value)!=set(('version','hwnd','pid','width','height'))or any(not re.fullmatch('[0-9]+',v)for v in value.values()):raise ValueError()
        value={k:int(v)for k,v in value.items()}
        if value['version']!=1 or (value['width'],value['height'])!=(152,112)or any(not 0<value[k]<=0xffffffff for k in ('hwnd','pid')):raise ValueError()
        return value
    except (ValueError,UnicodeError):raise ValueError('Invalid preview parent response.')from None

class WinePreviewParent:
    def __init__(self,helper,sha256,*,wine='wine',popen=subprocess.Popen,startup_timeout=8,stop_timeout=2):
        self.helper=Path(helper);self.sha256=sha256;self.wine=wine;self._popen=popen
        if (type(startup_timeout)not in(int,float)or not 0<startup_timeout<=30 or type(stop_timeout)not in(int,float)or not 0<stop_timeout<=5):raise ValueError('Invalid preview timeout.')
        self.startup_timeout=startup_timeout;self.stop_timeout=stop_timeout
        self.token=uuid.uuid4().hex;self.process=None;self.operation=None;self.info=None;self.cleanup_error=None;self.heartbeat_error=None
        self.cancelled=threading.Event();self._heartbeat_stop=threading.Event();self._thread=None;self._ping=None
    @property
    def title(self):return 'Win95LX Preview '+self.token
    def cancel(self):self.cancelled.set()
    def _validate_helper(self):
        if not isinstance(self.sha256,str)or re.fullmatch('[0-9a-f]{64}',self.sha256)is None:raise ValueError('The preview parent identity is missing.')
        if self.helper.is_symlink()or not self.helper.is_file()or not 64<=self.helper.stat().st_size<=1024*1024:raise ValueError('The preview parent is not installed.')
        data=self.helper.read_bytes()
        if data[:2]!=b'MZ'or hashlib.sha256(data).hexdigest()!=self.sha256:raise ValueError('The preview parent has changed.')
    def _heartbeat(self):
        value=0
        try:
            while not self._heartbeat_stop.wait(.5):
                value=(value+1)&0xffffffff
                if os.pwrite(self._ping,struct.pack('<I',value),0)!=4:raise OSError('Incomplete preview heartbeat.')
        except OSError as error:self.heartbeat_error=error
    def start(self,environment):
        if self.process is not None or self.operation is not None:raise ValueError('A fresh preview parent is required.')
        if self.cancelled.is_set():raise PreviewCancelled('The preview was cancelled.')
        if not isinstance(self.token,str)or re.fullmatch('[0-9a-f]{32}',self.token)is None:raise ValueError('Invalid preview session identity.')
        self._validate_helper();prefix=Path(environment.get('WINEPREFIX',''))
        if not prefix.is_absolute()or not prefix.is_dir()or any(p.is_symlink()for p in(prefix,*prefix.parents)):raise ValueError('Invalid preview compatibility directory.')
        root=prefix/'drive_c'/'Win95LX'/'Preview'
        if any(p.is_symlink()for p in(root,*root.parents)):raise ValueError('Invalid preview IPC directory.')
        root.mkdir(parents=True,exist_ok=True,mode=0o700);operation=root/self.token;operation.mkdir(mode=0o700);self.operation=operation
        self._ping=os.open(operation/'ping',os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW,0o600);
        if os.write(self._ping,bytes(4))!=4:raise OSError('Incomplete preview heartbeat.')
        self.process=self._popen([self.wine,str(self.helper.resolve()),self.token],env=dict(environment),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        self._thread=threading.Thread(target=self._heartbeat,name='win95lx-preview-heartbeat',daemon=True);self._thread.start()
        deadline=time.monotonic()+self.startup_timeout;ready=operation/'ready'
        while True:
            if self.cancelled.is_set():raise PreviewCancelled('The preview was cancelled.')
            if self.heartbeat_error is not None:raise RuntimeError('The preview parent heartbeat failed.')from self.heartbeat_error
            if self.process.poll()is not None:raise RuntimeError('The preview parent closed before startup.')
            if ready.exists():
                if ready.is_symlink()or ready.stat().st_size>256:raise ValueError('Invalid preview parent response.')
                self.info=decode_ready(ready.read_bytes());return self.info['hwnd']
            if time.monotonic()>=deadline:raise RuntimeError('The preview parent did not respond.')
            self.cancelled.wait(.02)
    def stop(self):
        self.cancel();self._heartbeat_stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1)
            if self._thread.is_alive():raise RuntimeError('The preview heartbeat could not be stopped.')
        if self.process is not None and self.process.poll()is None:
            marked=False
            if self.operation is not None:
                try:
                    fd=os.open(self.operation/'stop',os.O_WRONLY|os.O_CREAT|os.O_NOFOLLOW,0o600);os.close(fd);marked=True
                except OSError:pass
            try:
                if not marked:self.process.terminate()
                try:self.process.wait(timeout=self.stop_timeout)
                except subprocess.TimeoutExpired:
                    self.process.terminate()
                    try:self.process.wait(timeout=self.stop_timeout)
                    except subprocess.TimeoutExpired:self.process.kill();self.process.wait(timeout=self.stop_timeout)
            except ProcessLookupError:pass
            if self.process.poll()is None:raise RuntimeError('The preview parent is still running.')
        if self._ping is not None:os.close(self._ping);self._ping=None
        if self.operation is not None and self.operation.exists():
            try:
                if self.operation.is_symlink():raise OSError('Invalid preview IPC directory.')
                for p in self.operation.iterdir():
                    if p.is_dir()and not p.is_symlink():raise OSError('Unexpected preview IPC subdirectory.')
                    p.unlink()
                self.operation.rmdir()
            except OSError as error:self.cleanup_error=error

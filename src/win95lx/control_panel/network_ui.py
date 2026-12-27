"""Small per-user network UI preference; no credentials or service policy."""
import json,os,tempfile
from pathlib import Path

def load_tray(path=None):
    path=Path(path)if path is not None else Path.home()/'.config/win95lx/network-ui.json'
    try:
        value=json.loads(path.read_text())
        return value.get('tray')is True
    except (OSError,ValueError,AttributeError):return False

def save_tray(enabled,path=None):
    if type(enabled)is not bool:raise ValueError('Invalid network icon preference.')
    path=Path(path)if path is not None else Path.home()/'.config/win95lx/network-ui.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.network-ui-',dir=path.parent)
    try:
        with os.fdopen(fd,'w')as f:json.dump({'tray':enabled},f);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)

"""Persisted taskbar options and monotonic auto-hide state."""
from dataclasses import asdict,dataclass,replace
import json
from pathlib import Path

@dataclass(frozen=True)
class TaskbarPreferences:
    always_on_top:bool=True
    auto_hide:bool=False
    small_icons:bool=False
    show_clock:bool=True
    @classmethod
    def load(cls,path):
        try:
            value=cls(**json.loads(Path(path).read_text()))
            if any(type(getattr(value,key))is not bool for key in asdict(value)):raise ValueError('Invalid taskbar settings')
            return value
        except (OSError,TypeError,ValueError):return cls()
    def save(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix('.tmp');temporary.write_text(json.dumps(asdict(self))+'\n');temporary.replace(path)

@dataclass
class AutoHide:
    visible:bool=True
    left_at:float|None=None
    def update(self,enabled,at_edge,inside,hold,now):
        before=self.visible
        if not enabled or at_edge or hold:self.visible=True;self.left_at=None
        elif not inside:
            if self.left_at is None:self.left_at=now
            if now-self.left_at>=.5:self.visible=False
        else:self.left_at=None
        return before!=self.visible

def pointer_button_held(state):
    """GDK pointer tuples can include a child window; modifier mask is last."""
    return bool(int(state[-1]) & (1 << 8))

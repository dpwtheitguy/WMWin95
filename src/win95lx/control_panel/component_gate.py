"""Private close-first lease: main-thread permit, worker consume, main-thread publish."""
from dataclasses import dataclass
from threading import current_thread,Lock
from win95lx.control_panel.component_registry import SPECS
from win95lx.control_panel.addremove_preferences import SetupError

@dataclass(frozen=True,eq=False)
class Permit:
 component:str
 install:bool

class LaunchGate:
 def __init__(self,windows):self.windows=windows;self.owner=current_thread();self.lock=Lock();self.permits={};self.changing=set()
 def check_thread(self):
  if current_thread()is not self.owner:raise RuntimeError('Component readiness/publication belongs to GTK thread.')
 def prepare(self,key,install):
  self.check_thread()
  if key not in SPECS or type(install)is not bool:raise SetupError('Invalid component change.')
  with self.lock:
   if key in self.changing:raise SetupError('Component change is already in progress.')
   if not install and self.windows.get(SPECS[key].kind)is not None:raise SetupError('Close the component window before removing it.')
   permit=Permit(key,install);self.permits[key]=permit;self.changing.add(key);return permit
 def consume(self,permit,key,install):
  with self.lock:
   if not isinstance(permit,Permit)or permit is not self.permits.get(key)or permit.component!=key or permit.install is not install:raise SetupError('A fresh close-first permit is required.')
   del self.permits[key]
 def assert_launch(self,key):
  with self.lock:
   if key in self.changing:raise SetupError('Windows Setup is still changing this component.')
 def published(self,key):
  self.check_thread()
  with self.lock:self.permits.pop(key,None);self.changing.discard(key)

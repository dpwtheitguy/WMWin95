"""Setup-adopted two-component consumer bridge; cached launch, explicit readback."""
import json
from pathlib import Path
from win95lx.control_panel.component_registry import SPECS,CALCULATOR,DIAGNOSTICS,parse_adoption,RegistryRuntime,_unique
from win95lx.control_panel.component_gate import LaunchGate
from win95lx.control_panel.component_payload import inventory_reader
from win95lx.control_panel.component_batch import ComponentBatch
from win95lx.control_panel.package_service import PackageClient,protected_json
from win95lx.control_panel.component_runtime import ComponentUnavailable

class ComponentSetActivation:
 def __init__(self,windows,*,receipt_payload=None,receipt='/etc/win95lx/components-adopted.json',reader=None,client=None,runtime=None):
  self.windows=windows;self.gate=LaunchGate(windows);self.reader=reader or inventory_reader();self.client=client or PackageClient();self.runtime=runtime or RegistryRuntime();self.runtime.gate=self.gate;self.invalid=False
  try:
   if receipt_payload is None:
    path=Path(receipt)
    if not path.exists()and not path.is_symlink():receipt_payload=None
    else:
     if path.lstat().st_size>4096:raise ValueError('Oversize receipt.')
     # Protected read retains duplicate validation in parse_adoption below.
     receipt_payload=json.dumps(protected_json(path,object_pairs_hook=_unique)).encode()
   self.adopted=parse_adoption(receipt_payload)
  except(OSError,ValueError,RecursionError):self.adopted=frozenset(SPECS);self.invalid=True
  self.managed=CALCULATOR.id in self.adopted
  if self.managed:
   try:states=ComponentBatch(self.reader,self.client,self.gate).refresh()if not self.invalid else {}
   except Exception:states={}
   self.runtime.load(states,self.adopted)
 def builtin_visible(self,kind):
  # Only an adopted, authoritatively absent built-in is hidden.
  return not(kind=='calc'and self.managed and self.runtime.snapshot[CALCULATOR.id].available is False)
 def calculator_factory(self):
  self.gate.check_thread()
  if not self.managed:raise ComponentUnavailable('Calculator migration has not completed; retain the core route.')
  try:return self.runtime.factory(CALCULATOR.id)
  except RuntimeError as error:raise ComponentUnavailable(str(error))from error
 def changed(self,states):
  self.gate.check_thread();return self.runtime.refresh(states or {},self.adopted)
 def backend(self):
  from win95lx.control_panel.component_set_backend import ComponentSetBackend
  from win95lx.apps.addremove import default_backend
  base=default_backend()
  return ComponentSetBackend(self.reader,self.client,self.windows,gate=self.gate,catalogue=base.catalogue)

def bootstrap(shell):
 manager=ComponentSetActivation(shell.accessory_windows)
 if not manager.managed:return manager
 shell.calculator_component_factory=manager.calculator_factory
 shell.component_setup_backend=manager.backend
 def changed(states):
  manager.changed(states)
  shell.component_activation.components_changed(states.get(DIAGNOSTICS.id)if states else None)
 shell.component_set_changed=changed
 old=shell.component_activation.create_viewer
 def viewer(host):manager.gate.assert_launch(DIAGNOSTICS.id);return old(host)
 shell.component_activation.create_viewer=viewer
 return manager

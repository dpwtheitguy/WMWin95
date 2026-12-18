"""Private fixed-registry payload probe for the existing authoritative reader."""
from pathlib import Path
import stat
from win95lx.control_panel.component_registry import SPECS,validate_capability
from win95lx.control_panel.component_runtime import read_manifest
from win95lx.control_panel.setup_components import Payload,InventoryReader

class RegistryPayloadProbe:
 def __init__(self,manifest_root='/usr/share/win95lx/components',module_root='/usr/lib/python3/dist-packages'):
  self.manifest_root=Path(manifest_root);self.module_root=Path(module_root)
 def inspect(self,binding):
  spec=SPECS.get(binding.component)
  if spec is None or (binding.programme,binding.packages,binding.module,binding.entry_point)!=(spec.programme,(spec.package,),spec.module,spec.entry_point):return Payload(None,'Unreviewed component binding.')
  manifest=self.manifest_root/(spec.id.split('.')[-1]+'.json');module=self.module_root/Path(*spec.module.split('.')).with_suffix('.py')
  try:
   present=tuple(p.exists()or p.is_symlink()for p in(manifest,module))
   if not any(present):return Payload(False)
   if not all(present):return Payload(None,'Component payload is incomplete.')
   for path in(manifest,module):
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode)or info.st_uid!=0 or info.st_mode&0o022:return Payload(None,'Component payload is not protected.')
   validate_capability(spec.id,read_manifest(manifest));return Payload(True)
  except(OSError,ValueError,RecursionError):return Payload(None,'Component payload could not be verified.')

def inventory_reader(*,run=None,manifest_root='/usr/share/win95lx/components',module_root='/usr/lib/python3/dist-packages'):
 return InventoryReader(run,RegistryPayloadProbe(manifest_root,module_root))

"""Private two-component contract; fixed bindings, explicit refresh, no dpkg calls."""
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
import importlib,json
from win95lx.control_panel.component_runtime import read_manifest,MAX_MANIFEST_BYTES,ComponentUnavailable
from win95lx.control_panel.setup_components import Binding,ComponentState,State

@dataclass(frozen=True)
class Spec:
 id:str
 programme:str
 package:str
 module:str
 entry_point:str
 group:str
 label:str
 kind:str
 @property
 def capability(self):return {'abi':1,'component':self.id,'programme':self.programme,'package':self.package,'module':self.module,'entry_point':self.entry_point}
 @property
 def binding(self):return Binding(self.id,self.programme,self.label,(self.package,),self.module,self.entry_point).validate()

DIAGNOSTICS=Spec('components.diagnostics','diagnostics-event-viewer','win95lx-event-viewer','win95lx_optional.diagnostics','EventViewer','diagnostics','Event Viewer','eventvwr')
CALCULATOR=Spec('components.calculator','accessories-calculator','win95lx-calculator','win95lx_optional.calculator','CalculatorAdapter','accessories','Calculator','calc')
SPECS=MappingProxyType({s.id:s for s in (DIAGNOSTICS,CALCULATOR)})

def _unique(pairs):
 result={}
 for k,v in pairs:
  if k in result:raise ValueError('Duplicate field.')
  result[k]=v
 return result

def validate_capability(component,payload):
 spec=SPECS[component]
 if not isinstance(payload,bytes)or len(payload)>MAX_MANIFEST_BYTES:raise ValueError('Invalid capability size.')
 data=json.loads(payload.decode('utf8'),object_pairs_hook=_unique)
 if (not isinstance(data,dict)or set(data)!=set(spec.capability)or type(data.get('abi'))is not int
     or any(type(data[k])is not type(v)or data[k]!=v for k,v in spec.capability.items())):raise ValueError('Unreviewed component capability.')
 return data

def parse_adoption(payload):
 """Caller verifies protected receipt ownership/mode; this parses no path."""
 if payload is None:return frozenset()
 if not isinstance(payload,bytes)or len(payload)>4096:raise ValueError('Invalid adoption receipt size.')
 data=json.loads(payload.decode('utf8'),object_pairs_hook=_unique)
 if not isinstance(data,dict)or type(data.get('schema'))is not int:raise ValueError('Invalid adoption receipt.')
 if data.get('schema')==1:
  if data!={'schema':1,'component':DIAGNOSTICS.id,'adopted':True}or type(data.get('adopted'))is not bool:raise ValueError('Invalid legacy receipt.')
  return frozenset((DIAGNOSTICS.id,))
 if data.get('schema')!=2 or set(data)!={'schema','adopted'}or not isinstance(data['adopted'],list):raise ValueError('Invalid adoption receipt.')
 ids=data['adopted']
 if any(type(v)is not str or v not in SPECS for v in ids)or len(set(ids))!=len(ids):raise ValueError('Unreviewed or duplicate adoption.')
 return frozenset(ids)

@dataclass(frozen=True)
class Capability:
 available:bool|None
 legacy_allowed:bool
 reason:str
 factory:type|None=None

class RegistryRuntime:
 def __init__(self,manifest_root='/usr/share/win95lx/components',*,reader=read_manifest,importer=importlib.import_module,gate=None):
  self.root=Path(manifest_root);self.reader=reader;self.importer=importer;self.loaded=False;self.versions={};self.gate=gate
  self.snapshot=MappingProxyType({k:Capability(None,True,'Not refreshed.') for k in SPECS})
 def load(self,states,adopted=frozenset()):
  return self.snapshot if self.loaded else self.refresh(states,adopted)
 def refresh(self,states,adopted):
  if not isinstance(adopted,frozenset)or not adopted<=SPECS.keys():raise ValueError('Invalid reviewed adoption set.')
  result={}
  for key,spec in SPECS.items():
   state=states.get(key)
   if not isinstance(state,ComponentState)or not isinstance(state.state,State):state=None
   legacy=key not in adopted;available=None;factory=None;reason='Component state is unknown or incomplete.'
   if state is not None and state.status=='absent' and state.installed is False and state.payload_complete is False:available=False;reason='Component is not installed.'
   elif state is not None and state.status=='installed' and state.installed is True and state.payload_complete is True:
    try:
     versions=[r.version for r in state.records if r.package.split(':')[0]==spec.package and r.status=='installed']
     if len(versions)!=1 or type(versions[0])is not str or not versions[0]:raise ValueError('Ambiguous component version.')
     if key in self.versions and self.versions[key]!=versions[0]:raise ValueError('Component code changed; restart the shell.')
     validate_capability(key,self.reader(self.root/(key.split('.')[-1]+'.json')))
     module=self.importer(spec.module);factory=getattr(module,spec.entry_point)
     if not isinstance(factory,type)or factory.__module__!=spec.module:raise ValueError('Invalid component class origin.')
     available=True;reason='';self.versions[key]=versions[0]
    except Exception as e:reason=str(e);factory=None
   result[key]=Capability(available,legacy,reason,factory)
  self.snapshot=MappingProxyType(result);self.loaded=True;return self.snapshot
 def factory(self,key):
  if self.gate is not None:self.gate.assert_launch(key)
  cap=self.snapshot[key]
  if cap.legacy_allowed:raise ComponentUnavailable('Keep the existing legacy route until setup adoption completes.')
  if cap.available is not True or cap.factory is None:raise ComponentUnavailable(cap.reason)
  return cap.factory
 def create(self,key,*args,**kwargs):return self.factory(key)(*args,**kwargs)

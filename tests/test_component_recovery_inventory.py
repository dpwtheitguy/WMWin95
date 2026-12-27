"""A recovery lock blocks mutation, not a stable read-only installed inventory."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.component_registry import SPECS
from win95lx.control_panel.component_set_backend import ComponentSetBackend
from win95lx.control_panel.component_batch import ComponentBatch
from win95lx.control_panel.addremove_preferences import Catalogue,SetupError
from win95lx.control_panel.setup_components import ComponentState,State,Record

class Environment:
 def __init__(self):self.recovery=True;self.active=False;self.calls=[]
 def read(self,binding):
  rows=tuple(Record(s.package,'1','installed')for s in SPECS.values())
  return ComponentState('same',State.INSTALLED,tuple(r for r in rows if r.package in binding.packages),'',True,True,rows)
 def request(self,**q):
  self.calls.append(q['op'])
  if q['op']=='status':return dict(recovery_required=self.recovery,active=[{'job':'f'*48}]if self.active else [])
  if q['op']=='catalogue':return {'programmes':[dict(id=s.programme,label=s.label,packages=list(s.binding.packages))for s in SPECS.values()]}
  raise AssertionError('A read-only load must not start a transaction.')

class RecoveryInventoryTests(unittest.TestCase):
 def test_recovery_keeps_stable_programmes_visible_but_not_writable(self):
  e=Environment();b=ComponentSetBackend(e,e,{},catalogue=Catalogue(()));v=b.preferences()
  self.assertTrue(v.programmes);self.assertFalse(b.writable);self.assertTrue(b.read_only_reason)
  self.assertTrue(all(not c.available for c in b.catalogue.components));self.assertNotIn('start',e.calls)
 def test_transaction_refresh_still_rejects_recovery(self):
  e=Environment();b=ComponentBatch(e,e)
  with self.assertRaises(SetupError):b.refresh()
  self.assertIsNone(b.actual)
 def test_active_database_operation_does_not_publish_unverified_state(self):
  e=Environment();e.active=True;b=ComponentBatch(e,e)
  with self.assertRaises(SetupError):b.refresh(allow_recovery=True)
  self.assertIsNone(b.actual)
 def test_verified_clear_restores_writability_on_refresh(self):
  e=Environment();b=ComponentSetBackend(e,e,{},catalogue=Catalogue(()));b.preferences();e.recovery=False;b.preferences(True)
  self.assertTrue(b.writable);self.assertEqual(b.read_only_reason,'')
 def test_changing_inventory_is_still_rejected(self):
  e=Environment();original=e.read;n=[0]
  def unstable(binding):
   from dataclasses import replace
   n[0]+=1;return replace(original(binding),generation=str(n[0]))
  e.read=unstable;b=ComponentBatch(e,e)
  with self.assertRaises(SetupError):b.refresh(allow_recovery=True)
  self.assertIsNone(b.actual)

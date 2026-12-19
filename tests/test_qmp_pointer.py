import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('qmp_pointer',Path(__file__).resolve().parents[1]/'tools/qmp.py');qmp=importlib.util.module_from_spec(spec);spec.loader.exec_module(qmp)
class Peer:
 def __init__(self,before,after=None):self.before=before;self.after=after;self.calls=[];self.selected=False
 def call(self,command,arguments=None):
  self.calls.append((command,arguments))
  if command=='query-mice':return self.after if self.selected else self.before
  if command=='human-monitor-command':self.selected=True;return ''
  raise AssertionError(command)
class PointerSelection(unittest.TestCase):
 def test_existing_current_absolute_needs_no_switch(self):
  row={'index':3,'absolute':True,'current':True};p=Peer([row]);self.assertEqual(qmp.select_absolute_pointer(p,3),row);self.assertEqual(len(p.calls),1)
 def test_switch_is_verified_after_acknowledgement(self):
  target={'index':3,'absolute':True,'current':True};p=Peer([{'index':8,'absolute':True,'current':True},{**target,'current':False}],[target]);self.assertEqual(qmp.select_absolute_pointer(p,3),target);self.assertEqual(p.calls[1],('human-monitor-command',{'command-line':'mouse_set 3'}))
 def test_missing_or_relative_device_never_sends_selection(self):
  for rows in [[],[{'index':3,'absolute':False,'current':True}]]:
   p=Peer(rows)
   with self.assertRaises(ValueError):qmp.select_absolute_pointer(p,3)
   self.assertEqual([name for name,args in p.calls],['query-mice'])
 def test_ack_without_actual_selection_is_rejected(self):
  p=Peer([{'index':3,'absolute':True,'current':False}],[{'index':8,'absolute':True,'current':True}])
  with self.assertRaises(RuntimeError):qmp.select_absolute_pointer(p,3)
 def test_device_losing_absolute_contract_is_rejected(self):
  p=Peer([{'index':3,'absolute':True,'current':False}],[{'index':3,'absolute':False,'current':True}])
  with self.assertRaises(RuntimeError):qmp.select_absolute_pointer(p,3)
if __name__=='__main__':unittest.main()

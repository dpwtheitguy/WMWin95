"""Scan completion, deadlines and state ordering without a real radio or sleeps."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from win95lx.control_panel.wireless import DBusWireless,NM,ROOT
from win95lx.control_panel.network_preferences import NetworkError
D=ROOT+'/Devices/3';E=ROOT+'/Devices/4'
class Signal:
 def __init__(self,backend):self.backend=backend;self.stopped=False
 def is_set(self):return self.stopped
 def wait(self,seconds):self.backend.now+=seconds;self.backend.tick+=1
class Scan(DBusWireless):
 def __init__(self,finish=2):
  self.now=0;self.tick=0;self.finish=finish;self.deadline=45;self.calls=[];self.cancel_event=Signal(self);self.radios=(D,);self.enabled=self.hardware=True;self.denied=False
  self.dbus=SimpleNamespace(Dictionary=lambda *a,**kw:{})
 def permissions(self):return {}
 def require(self,*_):
  if self.denied:raise NetworkError('Scan not permitted.')
 def devices(self):return self.radios
 def properties(self,path,interface):
  if path==ROOT:return dict(WirelessEnabled=self.enabled,WirelessHardwareEnabled=self.hardware)
  if interface==NM+'.Device':return {'Interface':'wlan-test'}
  return {'LastScan':10 if self.tick<self.finish else 11}
 def call(self,path,interface,method,*args):
  self.calls.append((method,self.tick))
  if method=='RequestScan':return
  if method=='GetAllAccessPoints':return ()
  if method=='ListConnections':return ()
class RefreshTests(unittest.TestCase):
 def use(self,b):return patch('win95lx.control_panel.wireless.time.monotonic',side_effect=lambda:b.now)
 def test_results_are_read_after_completion_not_request_ack(self):
  b=Scan()
  with self.use(b):b.snapshot(True)
  self.assertEqual(b.calls[0],('RequestScan',0));self.assertIn(('GetAllAccessPoints',2),b.calls)
  self.assertEqual(sum(name=='RequestScan'for name,_ in b.calls),1)
 def test_plain_snapshot_never_requests_or_waits_for_scan(self):
  b=Scan()
  with self.use(b):b.snapshot()
  self.assertNotIn('RequestScan',[v[0]for v in b.calls]);self.assertEqual(b.tick,0)
 def test_timeout_is_bounded_and_does_not_read_stale_results(self):
  b=Scan(1000)
  with self.use(b),self.assertRaisesRegex(NetworkError,'timed out'):b.snapshot(True)
  self.assertLessEqual(b.now,15.21);self.assertNotIn('GetAllAccessPoints',[v[0]for v in b.calls]);self.assertEqual(b.deadline,45)
 def test_cancel_exits_before_requesting_more_properties(self):
  b=Scan();b.cancel_event.stopped=True
  with self.use(b),self.assertRaisesRegex(NetworkError,'cancelled'):b.wait_for_scans({D:10})
  self.assertEqual(b.tick,0)
 def test_radio_off_never_requests_scan(self):
  b=Scan();b.enabled=False
  with self.use(b):s=b.snapshot(True)
  self.assertFalse(s.enabled);self.assertNotIn('RequestScan',[v[0]for v in b.calls])
 def test_hardware_block_never_requests_scan(self):
  b=Scan();b.hardware=False
  with self.use(b):s=b.snapshot(True)
  self.assertFalse(s.hardware_enabled);self.assertNotIn('RequestScan',[v[0]for v in b.calls])
 def test_missing_adapter_does_not_request_scan(self):
  b=Scan();b.radios=()
  with self.use(b):s=b.snapshot(True)
  self.assertEqual(s.devices,());self.assertNotIn('RequestScan',[v[0]for v in b.calls])
 def test_permission_denial_requests_nothing(self):
  b=Scan();b.denied=True
  with self.use(b),self.assertRaisesRegex(NetworkError,'permitted'):b.snapshot(True)
  self.assertEqual(b.calls,[])
 def test_adapter_removal_during_scan_is_reported(self):
  b=Scan();b.radios=()
  with self.use(b),self.assertRaisesRegex(NetworkError,'removed'):b.wait_for_scans({D:10})
 def test_radio_off_during_scan_stops_wait(self):
  b=Scan();b.enabled=False
  with self.use(b):b.wait_for_scans({D:10})
  self.assertEqual(b.tick,0)
 def test_all_requested_adapters_must_finish(self):
  b=Scan();b.radios=(D,E);original=b.properties
  def properties(path,interface):
   if path==E and interface==NM+'.Device.Wireless':return {'LastScan':10 if b.tick<4 else 11}
   return original(path,interface)
  b.properties=properties
  with self.use(b):b.snapshot(True)
  self.assertEqual([tick for name,tick in b.calls if name=='GetAllAccessPoints'],[4,4])
 def test_retry_after_timeout_can_succeed(self):
  b=Scan(1000)
  with self.use(b):
   with self.assertRaises(NetworkError):b.snapshot(True)
   b.finish=b.tick+2;b.snapshot(True)
  self.assertIn('GetAllAccessPoints',[v[0]for v in b.calls])

 def test_cancelled_snapshot_requests_no_scan(self):
  b=Scan();b.cancel_event.stopped=True
  with self.use(b),self.assertRaisesRegex(NetworkError,'cancelled'):b.snapshot(True)
  self.assertEqual(b.calls,[])
 def test_existing_shorter_deadline_is_preserved(self):
  b=Scan(1000);b.deadline=.5
  with self.use(b),self.assertRaises(NetworkError):b.snapshot(True)
  self.assertLessEqual(b.now,.81);self.assertEqual(b.deadline,.5)

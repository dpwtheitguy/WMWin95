import hashlib,json,os,struct,sys,tempfile,time,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.preview_parent import WinePreviewParent,PreviewCancelled,decode_ready
READY=b'version=1\nhwnd=1234\npid=42\nwidth=152\nheight=112\n'

class Child:
 def __init__(self):self.code=None
 def poll(self):return self.code
 def wait(self,timeout=None):self.code=0;return 0
 def terminate(self):self.code=-15
 def kill(self):self.code=-9

class ParentTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.prefix=self.root/'prefix';self.prefix.mkdir();self.helper=self.root/'host.exe';self.helper.write_bytes(b'MZ'+bytes(100));self.digest=hashlib.sha256(self.helper.read_bytes()).hexdigest();self.calls=[]
 def spawn(self,args,**options):
  self.calls.append((args,options));(self.prefix/'drive_c/Win95LX/Preview'/args[-1]/'ready').write_bytes(READY);return Child()
 def parent(self,**options):
  p=WinePreviewParent(self.helper,self.digest,popen=self.spawn,**options);self.addCleanup(p.stop);return p
 def start(self,p):return p.start({'WINEPREFIX':str(self.prefix),'DISPLAY':':owned-qa'})
 def test_ready_is_typed_and_bounded(self):self.assertEqual(decode_ready(READY)['hwnd'],1234)
 def test_invalid_ready_never_becomes_a_handle(self):
  for value in (b'',b'x'*257,READY.replace(b'version=1',b'version=2'),READY.replace(b'hwnd=1234',b'hwnd=4294967296'),READY.replace(b'pid=42',b'pid=0'),READY.replace(b'width=152',b'width=200'),READY.replace(b'version=1',b'hwnd=5'),READY.replace(b'pid=42',b'pid=-1')):
   with self.subTest(value=value),self.assertRaises(ValueError):decode_ready(value)
 def test_cancel_before_spawn_has_no_child(self):
  p=self.parent();p.cancel()
  with self.assertRaises(PreviewCancelled):self.start(p)
  self.assertEqual(self.calls,[])
 def test_tampered_helper_never_starts(self):
  p=self.parent();self.helper.write_bytes(b'MZ'+bytes(101))
  with self.assertRaises(ValueError):self.start(p)
  self.assertEqual(self.calls,[])
 def test_helper_symlink_never_starts(self):
  target=self.root/'target.exe';self.helper.rename(target);self.helper.symlink_to(target)
  with self.assertRaises(ValueError):self.start(self.parent())
  self.assertEqual(self.calls,[])
 def test_fresh_sessions_use_unique_ipc_and_title(self):
  first,second=self.parent(),self.parent();self.start(first);self.start(second);self.assertNotEqual(first.token,second.token);self.assertNotEqual(first.title,second.title);self.assertNotEqual(first.operation,second.operation)
 def test_argv_and_private_operation_modes(self):
  p=self.parent();self.assertEqual(self.start(p),1234);argv,kw=self.calls[0];self.assertEqual(argv,['wine',str(self.helper.resolve()),p.token]);self.assertEqual(kw['env']['WINEPREFIX'],str(self.prefix));self.assertNotIn('shell',kw);self.assertTrue(kw['start_new_session']);self.assertEqual(p.operation.stat().st_mode&511,0o700);self.assertEqual((p.operation/'ping').stat().st_mode&511,0o600)
 def test_heartbeat_advances_and_stops(self):
  p=self.parent();self.start(p);deadline=time.monotonic()+1.5
  while struct.unpack('<I',os.pread(p._ping,4,0))[0]==0:
   self.assertLess(time.monotonic(),deadline);time.sleep(.02)
  p.stop();self.assertFalse(p._thread.is_alive());self.assertIsNone(p._ping)
 def test_timeout_retains_child_for_runtime_cleanup(self):
  p=self.parent(startup_timeout=.01);p._popen=lambda *a,**k:Child()
  with self.assertRaises(RuntimeError):self.start(p)
  self.assertIsNone(p.process.poll());p.stop();self.assertIsNotNone(p.process.poll())
 def test_symlink_ipc_root_rejected_without_touching_target(self):
  target=self.root/'outside';target.mkdir();keep=target/'keep';keep.write_bytes(b'unchanged');root=self.prefix/'drive_c/Win95LX';root.mkdir(parents=True);(root/'Preview').symlink_to(target)
  with self.assertRaises(ValueError):self.start(self.parent())
  self.assertEqual(keep.read_bytes(),b'unchanged');self.assertEqual(self.calls,[])
 def test_ready_symlink_rejected_and_target_preserved(self):
  target=self.root/'keep';target.write_bytes(READY);p=self.parent()
  def spawn(argv,**kw):(self.prefix/'drive_c/Win95LX/Preview'/argv[-1]/'ready').symlink_to(target);return Child()
  p._popen=spawn
  with self.assertRaises(ValueError):self.start(p)
  p.stop();self.assertEqual(target.read_bytes(),READY)
 def test_stop_idempotent_preserves_other_prefix_files(self):
  keep=self.prefix/'user.reg';keep.write_bytes(b'preserve');p=self.parent();self.start(p);directory=p.operation;p.stop();p.stop();self.assertFalse(directory.exists());self.assertIsNone(p.cleanup_error);self.assertEqual(keep.read_bytes(),b'preserve')

 def test_invalid_session_identity_cannot_escape_ipc_root(self):
  p=self.parent();p.token='../outside'
  with self.assertRaises(ValueError):self.start(p)
  self.assertEqual(self.calls,[]);self.assertFalse((self.prefix/'drive_c').exists())

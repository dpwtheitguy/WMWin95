"""Real prefix leases with controlled parent/renderer lifecycle failures; no Wine."""
import subprocess,unittest
import tests.test_screensaver_runtime as fixtures
from win95lx.control_panel.screensaver_runtime import WineScreenSaverRuntime

class Parent:
 def __init__(self):self.process=None;self.starts=0;self.stops=0;self.handle=1234;self.start_error=None;self.stop_error=None;self.hook=None
 def start(self,environment):
  self.starts+=1;self.environment=environment;self.process=fixtures.Child()
  if self.hook:self.hook()
  if self.start_error:raise self.start_error
  return self.handle
 def stop(self):
  self.stops+=1
  if self.stop_error:raise self.stop_error
  if self.process is not None:self.process.terminate()

class PreviewParentTests(unittest.TestCase):
 def setUp(self):
  self.f=fixtures.RuntimeTests();self.f.setUp();self.addCleanup(self.f.doCleanups);self.runtime=self.f.runtime;self.f.prepare();self.parent=Parent()
 def other(self):
  value=WineScreenSaverRuntime(self.f.catalog,self.f.root/'state',run=self.f.run_fake,popen=self.f.spawn_fake,runner_version='fake1');self.addCleanup(value.close);return value
 def launch(self):return self.runtime.launch('nature','preview',companion=self.parent)
 def test_lease_is_held_before_parent_start(self):
  other=self.other();observed=[]
  def probe():
   with self.assertRaisesRegex(RuntimeError,'already in use'):other.launch('nature')
   observed.append(True)
  self.parent.hook=probe;self.launch();self.assertEqual(observed,[True])
 def test_callback_handle_and_same_prefix_environment(self):
  self.launch();argv,options=self.f.commands[-1];self.assertEqual(argv[-2:],['/p','1234']);self.assertEqual(options['env']['WINEPREFIX'],self.parent.environment['WINEPREFIX'])
 def test_explicit_handle_and_companion_are_ambiguous(self):
  with self.assertRaises(ValueError):self.runtime.launch('nature','preview',parent_hwnd=5,companion=self.parent)
  self.assertEqual(self.parent.starts,0)
 def test_nonpreview_companion_never_starts(self):
  with self.assertRaises(ValueError):self.runtime.launch('nature','configure',companion=self.parent)
  self.assertEqual(self.parent.starts,0)
 def test_missing_protocol_never_spawns(self):
  with self.assertRaises(ValueError):self.runtime.launch('nature','preview',companion=object())
  self.assertEqual(self.f.children,[])
 def test_start_failure_after_spawn_cleans_and_releases(self):
  self.parent.start_error=OSError('startup failed')
  with self.assertRaises(OSError):self.launch()
  self.assertIsNotNone(self.parent.process.poll());self.other().launch('nature')
 def test_invalid_callback_handle_cleans_and_releases(self):
  self.parent.handle=True
  with self.assertRaises(ValueError):self.launch()
  self.assertIsNotNone(self.parent.process.poll());self.other().launch('nature')
 def test_parent_exit_before_renderer_prevents_spawn(self):
  self.parent.hook=lambda:setattr(self.parent.process,'code',2)
  with self.assertRaises(RuntimeError):self.launch()
  self.assertEqual(self.f.children,[]);self.other().launch('nature')
 def test_renderer_spawn_failure_cleans_parent(self):
  self.runtime._popen=lambda *a,**k:(_ for _ in ()).throw(OSError('no renderer'))
  with self.assertRaises(OSError):self.launch()
  self.assertIsNotNone(self.parent.process.poll());self.other().launch('nature')
 def test_stop_closes_both_children_before_handoff(self):
  renderer=self.launch();self.runtime.stop();self.assertIsNotNone(renderer.poll());self.assertIsNotNone(self.parent.process.poll());self.other().launch('nature')
 def test_failed_parent_stop_retains_lease_until_retry(self):
  self.launch();self.parent.stop_error=OSError('parent stop failed')
  try:
   with self.assertRaises(OSError):self.runtime.stop()
   with self.assertRaisesRegex(RuntimeError,'already in use'):self.other().launch('nature')
  finally:self.parent.stop_error=None;self.runtime.stop()
  self.other().launch('nature')
 def test_failed_server_cleanup_retains_lease_after_parent_exit(self):
  self.launch();run=self.runtime._run;self.runtime._run=lambda *a,**k:subprocess.CompletedProcess(a,1)
  try:
   with self.assertRaises(RuntimeError):self.runtime.stop()
   with self.assertRaisesRegex(RuntimeError,'already in use'):self.other().launch('nature')
  finally:self.runtime._run=run;self.runtime.stop()
 def test_start_and_cleanup_failure_retains_parent_without_renderer(self):
  self.parent.start_error=OSError('startup failed');self.parent.stop_error=OSError('still live')
  try:
   with self.assertRaises(OSError):self.launch()
   with self.assertRaisesRegex(RuntimeError,'already in use'):self.other().launch('nature')
  finally:self.parent.stop_error=None;self.runtime.stop()
  self.other().launch('nature')
 def test_live_parent_is_not_adopted(self):
  self.parent.process=fixtures.Child()
  with self.assertRaises(ValueError):self.launch()
  self.assertEqual(self.parent.starts,0);self.parent.process.terminate()
 def test_dead_renderer_does_not_abandon_live_parent(self):
  renderer=self.launch();renderer.code=0
  with self.assertRaises(RuntimeError):self.launch()
  self.assertEqual(self.parent.starts,1);self.assertIsNone(self.parent.process.poll())
 def test_parent_environment_mutation_does_not_redirect_renderer(self):
  self.parent.hook=lambda:self.parent.environment.update(WINEPREFIX='/not-the-owned-prefix')
  self.launch();self.assertEqual(self.f.commands[-1][1]['env']['WINEPREFIX'],str(self.runtime.prefix('nature')))
 def test_close_releases_parent_and_prevents_new_launch(self):
  self.launch();self.runtime.close();self.assertIsNotNone(self.parent.process.poll())
  with self.assertRaises(RuntimeError):self.launch()

 def test_silent_parent_stop_keeps_lease(self):
  self.launch();original=self.parent.stop;self.parent.stop=lambda:None
  try:
   with self.assertRaisesRegex(RuntimeError,'still running'):self.runtime.stop()
   with self.assertRaisesRegex(RuntimeError,'already in use'):self.other().launch('nature')
  finally:self.parent.stop=original;self.runtime.stop()
 def test_win32_parent_rejects_wide_handles(self):
  for value in (2**32,2**64-1):
   parent=Parent();parent.handle=value
   with self.assertRaises(ValueError):self.runtime.launch('nature','preview',companion=parent)
   self.assertIsNotNone(parent.process.poll())
 def test_explicit_win32_parent_rejects_wide_handles_before_spawn(self):
  for value in (2**32,2**64-1):
   with self.assertRaises(ValueError):self.runtime.launch('nature','preview',parent_hwnd=value)
  self.assertEqual(self.f.children,[])
 def test_changed_prepared_media_never_starts_parent(self):
  file=self.runtime._destination('nature')/'Nature.scr';original=file.read_bytes();file.write_bytes(b'changed')
  with self.assertRaises(ValueError):self.launch()
  self.assertEqual(self.parent.starts,0);file.write_bytes(original);self.other().launch('nature')
 def test_unprepared_parent_never_starts(self):
  other=WineScreenSaverRuntime(self.f.catalog,self.f.root/'unprepared',run=self.f.run_fake,popen=self.f.spawn_fake);self.addCleanup(other.close)
  with self.assertRaisesRegex(RuntimeError,'Prepare'):other.launch('nature','preview',companion=self.parent)
  self.assertEqual(self.parent.starts,0)

 def test_failure_before_parent_spawn_does_not_kill_server(self):
  def fail(_env):raise OSError('before spawn')
  self.parent.start=fail;count=len(self.f.commands)
  with self.assertRaises(OSError):self.launch()
  self.assertEqual(len(self.f.commands),count);self.other().launch('nature')

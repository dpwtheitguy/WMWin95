"""Regression oracles for the real-audio UI fixture; no licensed media required."""
import ctypes,importlib.util,math,struct,sys,tempfile,unittest,wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
spec=importlib.util.spec_from_file_location('theme_audio_fixture_test',ROOT/'dev/theme_audio_fixture.py');fixture=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixture)
class PortPlan(unittest.TestCase):
 def setUp(self):
  self.outputs=['win95lx_qa_sink:monitor_FL','win95lx_qa_sink:monitor_FR','win95lx_qa_play:output_FL','win95lx_qa_play:output_FR'];self.inputs=['win95lx_qa_capture:input_FL','win95lx_qa_capture:input_FR','win95lx_qa_sink:playback_FL','win95lx_qa_sink:playback_FR']
 def test_both_recording_channels_are_connected_before_playback(self):
  monitors,playback=fixture.ordered_audio_links(self.outputs,self.inputs)
  self.assertEqual(len(monitors),2);self.assertEqual(len(playback),2)
  self.assertTrue(all(a.startswith('win95lx_qa_sink:monitor_')and b.startswith('win95lx_qa_capture:input_')for a,b in monitors))
  self.assertTrue(all(a.startswith('win95lx_qa_play:output_')and b.startswith('win95lx_qa_sink:playback_')for a,b in playback))
 def test_missing_channel_is_rejected(self):
  with self.assertRaises(ValueError):fixture.ordered_audio_links(self.outputs[:-1],self.inputs)
 def test_duplicate_channel_is_rejected(self):
  with self.assertRaises(ValueError):fixture.ordered_audio_links(self.outputs+[self.outputs[0]],self.inputs)
class PrimaryPlayerPreflight(unittest.TestCase):
 def test_missing_primary_cannot_fall_back_or_create_fixture(self):
  from unittest.mock import patch
  with tempfile.TemporaryDirectory()as folder:
   root=Path(folder)/'not-created'
   with patch.object(fixture.shutil,'which',return_value=None),self.assertRaises(RuntimeError):fixture.AudioGraph(root).__enter__()
   self.assertFalse(root.exists())
 def test_shadowed_player_is_rejected(self):
  from unittest.mock import patch
  with patch.object(fixture.shutil,'which',return_value='/bin/sh'),self.assertRaises(RuntimeError):fixture.require_primary_player()
class CaptureIdentity(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  try:ctypes.CDLL('libsndfile.so.1')
  except OSError:raise unittest.SkipTest('Declared optional QA audio decoder is unavailable.')
 def setUp(self):self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
 def wav(self,name,hz=440,padding=0,silent=False,trailing=0):
  p=self.root/name;values=[0]*padding+[0 if silent else int(10000*math.sin(2*math.pi*hz*i/44100))for i in range(8820)]+[0]*trailing
  with wave.open(str(p),'wb')as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes(b''.join(struct.pack('<hh',v,v)for v in values))
  return p
 def test_aligned_source_identity_survives_leading_capture_silence(self):
  result=fixture.compare_capture(self.wav('source.wav'),self.wav('recorded.wav',padding=96))
  self.assertGreater(result['sample_correlation'],.99);self.assertEqual(result['alignment_frames'],96)
 def test_periodic_signal_alignment_with_both_silence_margins(self):
  result=fixture.compare_capture(self.wav('source.wav'),self.wav('recorded.wav',padding=96,trailing=200))
  self.assertGreater(result['sample_correlation'],.999);self.assertEqual(result['alignment_frames'],96)
 def test_wrong_recording_fails_identity_gate(self):
  result=fixture.compare_capture(self.wav('source.wav'),self.wav('wrong.wav',hz=660,padding=96))
  self.assertLess(result['sample_correlation'],.85)
 def test_silent_reference_cannot_prove_playback(self):
  with self.assertRaises(AssertionError):fixture.compare_capture(self.wav('silent.wav',silent=True),self.wav('recorded.wav'))
if __name__=='__main__':unittest.main()

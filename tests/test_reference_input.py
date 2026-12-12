"""The native VM helper must emit valid QEMU keycodes for named QA input."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('reference_capture',Path(__file__).resolve().parents[1]/'dev/capture_control_panel.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Receiver:
 def __init__(self):self.text=''
 def call(self,command,arguments):
  keys=[r['data']for r in arguments['keys']];key=keys[-1]
  if len(key)==1 and key.isalpha():
   if key!=key.lower():raise ValueError('QEMU rejects uppercase keycodes')
   self.text+=key.upper()if 'shift'in keys else key
  elif len(key)==1 and key.isdigit():self.text+=key
  elif key=='spc':self.text+=' '
  elif key=='dot':self.text+='.'
class InputTests(unittest.TestCase):
 def test_mixed_case_program_and_label(self):
  receiver=Receiver()
  with patch.object(module.time,'sleep'):module.type_command(receiver,'Win95LX QA.exe')
  self.assertEqual(receiver.text,'Win95LX QA.exe')
 def test_lowercase_unchanged(self):
  receiver=Receiver()
  with patch.object(module.time,'sleep'):module.type_command(receiver,'calc.exe')
  self.assertEqual(receiver.text,'calc.exe')

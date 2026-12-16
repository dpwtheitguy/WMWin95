"""Arithmetic regressions for the independently captured native error case."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.apps.calculator import Calculator
class CalculatorErrorTests(unittest.TestCase):
 def test_division_and_reciprocal_zero_have_native_message(self):
  for keys in (('1','/','0','='),('0','1/x')):
   with self.subTest(keys=keys):
    calc=Calculator()
    for key in keys:calc.press(key)
    self.assertEqual(calc.display,'Cannot divide by zero.');self.assertIsNone(calc.operation);self.assertIsNone(calc.repeat)
 def test_error_recovery_and_memory_are_independent(self):
  calc=Calculator();calc.press('8');calc.press('MS');calc.press('C')
  for key in ('1','/','0','='):calc.press(key)
  self.assertTrue(calc.memory_active);calc.press('CE');calc.press('3');self.assertEqual(calc.display,'3.');calc.press('MR');self.assertEqual(calc.display,'8.')
 def test_invalid_operation_wording_not_inferred_from_division_case(self):
  calc=Calculator()
  for key in ('0','/','0','='):calc.press(key)
  self.assertEqual(calc.error,'Error')
 def test_clear_and_digit_recover_after_failure(self):
  for recovery in ('C','5'):
   calc=Calculator()
   for key in ('0','1/x'):calc.press(key)
   calc.press(recovery);self.assertIsNone(calc.error);self.assertEqual(calc.display,'0.' if recovery=='C' else '5.')

"""Number and Currency list values exercise the existing per-user formatter."""
from dataclasses import replace
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from win95lx.control_panel.regional_preferences import RegionalPreferences


class NumericPreferences(unittest.TestCase):
    def test_fractional_digits(self):
        samples=('1','1.1','1.12','1.123','1.1235','1.12346','1.123457',
                 '1.1234568','1.12345679','1.123456789')
        for n,expected in enumerate(samples):
            with self.subTest(n=n):
                p=RegionalPreferences(digits=n,currency_digits=9-n).validate()
                self.assertEqual(p.number('1.123456789'),expected)
                self.assertEqual(p.number('1.123456789',True),'$'+samples[9-n])

    def test_group_sizes(self):
        samples=('1234567890','1,2,3,4,5,6,7,8,9,0','12,34,56,78,90','1,234,567,890',
                 '12,3456,7890','12345,67890','1234,567890','123,4567890','12,34567890','1,234567890')
        for n,expected in enumerate(samples):
            with self.subTest(n=n):
                p=RegionalPreferences(group_size=n,currency_group_size=9-n).validate()
                self.assertEqual(p.number(-1234567890),'-'+expected+'.00')
                self.assertEqual(p.number(-1234567890,True),'($'+samples[9-n]+'.00)')

    def test_invalid_types_and_ranges(self):
        for name in ('digits','currency_digits','group_size','currency_group_size'):
            for value in (-1,10,True,False,None,'2',3.0):
                with self.subTest(name=name,value=value):
                    with self.assertRaises(ValueError):
                        replace(RegionalPreferences(),**{name:value}).validate()

    def test_existing_partial_preferences(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'regional.json'
            p.write_text(json.dumps(dict(digits=0,group_size=4,currency_digits=1,currency_group_size=2)))
            prefs=RegionalPreferences.load(p)
            self.assertEqual(prefs.number(123456789),'1,2345,6789')
            self.assertEqual(prefs.number('123456789.25',True),'$1,23,45,67,89.3')
            self.assertEqual(prefs.short_date,'M/d/yy')


if __name__=='__main__': unittest.main()

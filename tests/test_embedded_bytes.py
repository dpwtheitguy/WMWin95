from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from check_embedded_bytes import check


class EmbeddedBytesTests(unittest.TestCase):
    def setUp(self):
        self.payload = bytes((40,0,0,0,192,192,192,0,128,128,128,0))
        self.source = 'static unsigned char icon[]={'+','.join(map(str,self.payload))+'};\nCreateWindow(192,144);\n'

    def test_window_size_edit_outside_payload_preserves_original(self):
        source = self.source.replace('CreateWindow(192,144)', 'CreateWindow(192,240)')
        self.assertEqual(check(source, {'icon': self.payload})['arrays']['icon']['bytes'], len(self.payload))

    def test_broad_palette_replacement_is_detected_even_with_same_byte_count(self):
        source = self.source.replace('192,192', '192,240')
        with self.assertRaisesRegex(ValueError, 'payload changed'):
            check(source, {'icon': self.payload})

    def test_missing_duplicate_and_invalid_values_are_rejected(self):
        for source in ('', self.source+self.source, 'static unsigned char icon[]={256};',
                       'static unsigned char icon[]={-1};', 'static unsigned char icon[]={1.0};'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                check(source, {'icon': self.payload})

    def test_resource_swaps_and_ambiguous_expectations_are_rejected(self):
        source = 'static unsigned char small[]={1,2};\nstatic unsigned char large[]={3,4};\n'
        with self.assertRaisesRegex(ValueError, 'payload changed'):
            check(source, {'small': b'\x03\x04', 'large': b'\x01\x02'})
        for expected in ({}, {'bad name': b'1'}, {'icon': bytearray(self.payload)}):
            with self.subTest(expected=expected), self.assertRaises(ValueError):check(self.source, expected)

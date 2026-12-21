from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from check_embedded_bytes import check, check_runtime_payload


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


class RuntimePayloadTests(unittest.TestCase):
    def test_independent_source_matches_before_and_after_native_call(self):
        source = bytes((0, 191, 192, 255))
        result = check_runtime_payload('00bfc0ff', '00bfc0ff', source)
        self.assertEqual(result['bytes'], 4)
        self.assertTrue(result['unchanged'])

    def test_equal_before_and_after_corruption_does_not_accept_itself(self):
        source = bytes((0, 191, 192, 255))
        for before, after in (('00bfc0ff','00bff0ff'),('00bff0ff','00bfc0ff'),('00bff0ff','00bff0ff')):
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                check_runtime_payload(before, after, source)

    def test_rejects_noncanonical_truncated_and_vacuous_traces(self):
        for before, after, expected in (('BF','bf',b'\xbf'),('bf ','bf',b'\xbf'),('b','bf',b'\xbf'),
                                        (b'bf','bf',b'\xbf'),('','',b''),('bf','bf',bytearray(b'\xbf'))):
            with self.subTest(before=before), self.assertRaises(ValueError):
                check_runtime_payload(before, after, expected)

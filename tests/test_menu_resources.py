import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from menu_resources import decode_menu


class MenuResourceTests(unittest.TestCase):
    def test_pe_nested_popup_shortcut_and_separator(self):
        text = lambda value: (value + '\0').encode('utf-16le')
        word = lambda *values: struct.pack('<' + 'H' * len(values), *values)
        raw = (word(0, 0, 0x90) + text('&Edit') + word(0, 12) +
               text('&Copy\tCtrl+C') + word(0x80, 0) + text(''))
        menu = decode_menu(raw, 'PE')
        self.assertEqual(menu[0]['items'][0]['label'], '&Copy\tCtrl+C')
        self.assertEqual(menu[0]['items'][0]['command_id'], 12)
        self.assertTrue(menu[0]['items'][1]['separator'])

    def test_ne_ansi(self):
        raw = struct.pack('<HHHH', 0, 0, 0x80, 7) + b'&New\tF2\0'
        self.assertEqual(decode_menu(raw, 'NE')[0]['label'], '&New\tF2')

    def test_truncation_and_extended_format_fail_explicitly(self):
        for raw in (b'', b'\0\0\0\0', struct.pack('<HHHH', 0, 0, 0x80, 7) + b'bad',
                    struct.pack('<HH', 1, 0), struct.pack('<HH', 0, 100)):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                decode_menu(raw, 'NE')

    def test_header_offset_and_unknown_encoding(self):
        raw = struct.pack('<HH', 0, 2) + b'xx' + struct.pack('<HH', 0x80, 9) + b'Go\0'
        self.assertEqual(decode_menu(raw, 'NE')[0]['command_id'], 9)
        with self.assertRaises(ValueError):
            decode_menu(raw, 'unknown')

    def test_explicit_separator_flag(self):
        raw = struct.pack('<HHHH', 0, 0, 0x880, 9) + b'\0'
        self.assertTrue(decode_menu(raw, 'NE')[0]['separator'])

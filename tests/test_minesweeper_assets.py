import struct
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from stage_minesweeper_assets import decode_dib, stage


def dib(bits,rows):
    header=struct.pack('<IiiHHIIiiII',40,2,len(rows),1,bits,0,0,0,0,2,0)
    palette=bytes((0,0,0,0,255,255,255,0))
    return header+palette+b''.join(bytes((v,0,0,0))for v in reversed(rows))


class OriginalSpriteTests(unittest.TestCase):
    def test_mono_orientation_and_msb_first(self):
        w,h,p=decode_dib(dib(1,[0x80,0x40]))
        self.assertEqual((w,h),(2,2))
        self.assertEqual([v[0]for v in p],[255,0,0,255])

    def test_four_bit_nibble_order(self):
        self.assertEqual([p[0]for p in decode_dib(dib(4,[0x10]))[2]],[255,0])

    def test_corrupt_or_unsupported_input(self):
        raw=dib(1,[0x80])
        for bad in (b'',raw[:-1],raw[:14]+b'\x08\0'+raw[16:],dib(4,[0x20])):
            with self.subTest(bad=bad),self.assertRaises(ValueError):decode_dib(bad)

    def test_original_art_cannot_be_staged_outside_private(self):
        with self.assertRaises(ValueError):stage('/tmp/win95lx-must-not-export-art')

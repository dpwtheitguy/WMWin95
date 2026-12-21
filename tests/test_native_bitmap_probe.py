from pathlib import Path
import struct
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from native_bitmap_probe import read_packet


def fixture():
    palette = bytearray(1024)
    palette[4:8] = bytes((139, 101, 92, 0))
    palette[8:12] = bytes((255, 0, 0, 0))
    # Two distinct top-down rows, each followed by two padding bytes.
    return struct.pack('<6I', 2, 2, 4, 8, 256, 8) + palette + bytes((1, 2, 90, 91, 2, 1, 92, 93))


class DeviceBitmapTests(unittest.TestCase):
    def test_preserves_device_indices_row_orientation_and_excludes_padding(self):
        value = read_packet(bytes(fixture()))
        self.assertEqual((value.width, value.height), (2, 2))
        self.assertEqual(value.indices, bytes((1, 2, 2, 1)))
        self.assertEqual(value.palette[1], (139, 101, 92))
        self.assertEqual(value.rgb(tuple(range(256))), bytes((139,101,92,255,0,0,255,0,0,139,101,92)))

    def test_requires_explicit_component_conversion(self):
        value = read_packet(bytes(fixture()))
        mapping = list(range(256)); mapping[139] = 136; mapping[101] = 103; mapping[92] = 95
        self.assertEqual(value.rgb(tuple(mapping))[:3], bytes((136,103,95)))
        for bad in (None, mapping, (), tuple([256] * 256), tuple([True] * 256)):
            with self.subTest(mapping=bad), self.assertRaises(ValueError): value.rgb(bad)

    def test_rejects_truncated_trailing_and_mutable_packets(self):
        b = bytes(fixture())
        for bad in (b[:20], b[:-1], b + b'\0', bytearray(b)):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError): read_packet(bad)

    def test_rejects_unsupported_depth_dimensions_stride_and_counts(self):
        b = bytes(fixture())
        for offset, number in ((0,0),(0,33),(4,0),(8,1),(8,65),(12,24),(16,16),(20,9)):
            changed = bytearray(b); struct.pack_into('<I', changed, offset, number)
            with self.subTest(offset=offset, number=number), self.assertRaises(ValueError): read_packet(bytes(changed))

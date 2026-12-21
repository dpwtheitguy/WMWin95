"""Read the bounded private GetBitmapBits8 capture packet.

Packet contract: six little-endian DWORDs (width,height,stride,depth,palette
entries,byte count),256 PALETTEENTRY records,then top-down device scanlines.
The top-down contract was measured for these Win95 probe DDBs; this is not a
BMP reader or an assertion about arbitrary GDI bitmap orientations. Bind the
packet/source and native framebuffer separately before treating it as evidence.
"""
from dataclasses import dataclass
import struct


@dataclass(frozen=True)
class DeviceBitmap:
    width: int
    height: int
    palette: tuple
    indices: bytes

    def rgb(self, component_map):
        """Apply the caller's independently qualified physical DAC conversion."""
        if (type(component_map) is not tuple or len(component_map) != 256 or
                any(type(v) is not int or not 0 <= v <= 255 for v in component_map)):
            raise ValueError('A qualified immutable 256-entry component map is required.')
        return bytes(component_map[channel] for index in self.indices
                     for channel in self.palette[index])


def read_packet(data):
    if type(data) is not bytes or len(data) < 1048:
        raise ValueError('Incomplete immutable device bitmap packet.')
    width, height, stride, depth, count, size = struct.unpack_from('<6I', data)
    if (not 1 <= width <= 32 or not 1 <= height <= 32 or
            not width <= stride <= 64 or depth != 8 or count != 256 or
            size != stride * height or len(data) != 1048 + size):
        raise ValueError('Unsupported or inconsistent device bitmap packet.')
    palette = tuple(tuple(data[24 + i * 4:27 + i * 4]) for i in range(256))
    bits = data[1048:]
    indices = b''.join(bits[y * stride:y * stride + width] for y in range(height))
    return DeviceBitmap(width, height, palette, indices)

#!/usr/bin/env python3
"""Read standard Windows MENU resources as data; never execute their source."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from resources import extract


def decode_menu(data, executable_format):
    if executable_format not in ('PE', 'NE'):
        raise ValueError('Unknown executable resource encoding')
    position = 0

    def word():
        nonlocal position
        if position + 2 > len(data):
            raise ValueError('Truncated menu word')
        value = struct.unpack_from('<H', data, position)[0]
        position += 2
        return value

    version, offset = word(), word()
    if version != 0:
        raise ValueError('Extended menu templates require a separate decoder')
    position += offset
    count = 0

    def items(depth=0):
        nonlocal position, count
        if depth > 16:
            raise ValueError('Menu nesting exceeds limit')
        result = []
        while True:
            count += 1
            if count > 4096:
                raise ValueError('Menu item count exceeds limit')
            flags = word()
            popup = bool(flags & 0x10)
            command = None if popup else word()
            start = position
            stride = 2 if executable_format == 'PE' else 1
            while True:
                if position + stride > len(data):
                    raise ValueError('Unterminated menu label')
                if data[position:position + stride] == bytes(stride):
                    break
                position += stride
            label = data[start:position].decode('utf-16le' if stride == 2 else 'cp1252')
            position += stride
            item = {'label': label, 'command_id': command,
                    'flags': flags, 'separator': not popup and
                    (bool(flags & 0x800) or (not label and command == 0))}
            if popup:
                item['items'] = items(depth + 1)
            result.append(item)
            if flags & 0x80:
                return result

    return items()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    private = Path(__file__).resolve().parents[1] / 'private'
    if not args.output.resolve().is_relative_to(private.resolve()):
        parser.error('Original menu inventories must remain inside private/')
    if args.output.exists():
        parser.error('Preserve existing evidence; choose a fresh output')
    data = args.source.read_bytes()
    menus = [{'resource_id': identity, 'language': language, 'format': fmt,
              'resource_sha256': hashlib.sha256(raw).hexdigest(),
              'items': decode_menu(raw, fmt)}
             for kind, identity, language, raw, fmt in extract(data) if kind == 4]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({'source': str(args.source),
        'source_sha256': hashlib.sha256(data).hexdigest(), 'menus': menus,
        'scope': 'Static resource inventory; runtime enabled/checked state requires native observation.'}, indent=2) + '\n')


if __name__ == '__main__':
    main()

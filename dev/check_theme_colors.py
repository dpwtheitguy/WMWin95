#!/usr/bin/env python3
"""Compare actual shared painters with pinned, independently captured native colors.

Offline rendering only: this does not accept popup input or Theme Apply workflows.
Original captures stay private. A mismatch never updates a reference.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(record):
    path = ROOT / record['path']
    if digest(path) != record['sha256']:
        raise ValueError('Changed reference input: ' + str(path))
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--src', type=Path, default=ROOT / 'src')
    parser.add_argument('--references', type=Path, default=ROOT / 'config/theme-color-reference.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source = args.src.resolve()
    output = args.output.resolve()
    if not output.is_relative_to((ROOT / 'private').resolve()):
        parser.error('Keep captures inside private/.')
    spec = json.loads(args.references.read_text())
    if spec['schema'] != 1 or len(spec['native_roles']) != 25 or len(spec['cases']) != 27:
        raise ValueError('Unexpected calibration inventory.')
    # Verify every independent input before rendering anything.
    font_path = verified(spec['font'])
    art = {name: verified(record) for name, record in spec['art'].items()}
    states = [(case, verified(case['metadata']), verified(case['capture'])) for case in spec['cases']]
    if output.exists():
        parser.error('Output already exists; preserve evidence with a new name.')
    output.mkdir(parents=True)
    # -B alone still permits reading adjacent, potentially stale bytecode.
    cache_prefix = output / 'empty-import-cache'
    cache_prefix.mkdir(mode=0o700)
    sys.pycache_prefix = str(cache_prefix)
    sys.dont_write_bytecode = True
    source_before = {str(p.relative_to(source)): digest(p) for p in source.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts
                     and p.suffix not in ('.pyc', '.pyo')}
    sys.path[:0] = [str(source), str(ROOT / 'tools')]
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_foreign('cairo')
    import cairo
    from win95lx.assets.bitmap import BitmapFont
    from win95lx.control_panel.theme_appearance import appearance
    from win95lx.explorer.edit_commands import EditContext, edit_rows
    from win95lx.shell.app import Shell
    from win95lx.shell.explorer_edit_menu import draw as draw_edit
    from win95lx.shell.widgets import Painter
    font = BitmapFont(font_path.read_bytes())
    shell = SimpleNamespace(images={name: cairo.ImageSurface.create_from_png(str(path))
                                   for name, path in art.items()}, small_images={},
                            state=SimpleNamespace(start_open=False))
    original = appearance.values['colors']
    results = []
    try:
        for case, meta_path, capture in states:
            meta = json.loads(meta_path.read_text())
            if meta['colors'] != meta['requested']:
                raise ValueError('Native color readback does not match the requested state.')
            appearance.update('colors', {role: list(color.to_bytes(4, 'little')[:3])
                                        for role, color in zip(spec['native_roles'], meta['colors'], strict=True)})
            surface = cairo.ImageSurface(cairo.FORMAT_RGB24, 800, 600)
            painter = Painter(cairo.Context(surface), font)
            x, y, w, h = case['rect']
            if case['control'] == 'edit':
                if list(meta['popup']) != case['rect']:
                    raise ValueError('Native popup geometry changed.')
                draw_edit(painter, x, y, edit_rows(EditContext(0, 1, False)),
                          'undo', lambda *args: None, None)
            else:
                shell.state.start_open = case['control'] == 'start-down'
                Shell.draw_start_button(shell, painter, 572)
            target = output / (case['id'] + '.png')
            surface.create_for_rectangle(x, y, w, h).write_to_png(str(target))
            actual_surface = cairo.ImageSurface.create_from_png(str(target))
            reference_surface = cairo.ImageSurface.create_from_png(str(capture))
            aw, ah = actual_surface.get_width(), actual_surface.get_height()
            rw, rh = reference_surface.get_width(), reference_surface.get_height()
            if (aw, ah) != (w, h) or (rw, rh) != (800, 600):
                raise ValueError('Native/actual geometry mismatch.')
            if any(image.get_format() not in (cairo.FORMAT_RGB24, cairo.FORMAT_ARGB32)
                   for image in (actual_surface, reference_surface)):
                raise ValueError('Unsupported decoded pixel format.')
            actual = actual_surface.get_data().cast('I')
            expected = reference_surface.get_data().cast('I')
            a_stride = actual_surface.get_stride() // 4
            r_stride = reference_surface.get_stride() // 4
            count = sum((actual[yy*a_stride+xx] & 0xffffff) !=
                        (expected[(y+yy)*r_stride+x+xx] & 0xffffff)
                        for yy in range(h) for xx in range(w))
            results.append(dict(id=case['id'], profile=case['profile'], rect=case['rect'],
                                different_pixels=count, actual_sha256=digest(target),
                                reference_sha256=digest(capture)))
    finally:
        appearance.update('colors', original)
    loaded = {}
    for name, module in tuple(sys.modules.items()):
        if name.startswith('win95lx') and getattr(module, '__file__', None):
            path = Path(module.__file__).resolve()
            if not path.is_relative_to(source):
                raise RuntimeError('Imported the wrong candidate: ' + name)
            loaded[path.relative_to(source).as_posix()] = digest(path)
    source_after = {str(p.relative_to(source)): digest(p) for p in source.rglob('*')
                    if p.is_file() and '__pycache__' not in p.parts
                    and p.suffix not in ('.pyc', '.pyo')}
    if source_before != source_after or any(cache_prefix.rglob('*')):
        raise RuntimeError('Source changed or isolated bytecode cache was written.')
    report = dict(source_sha256=source_before, source_unchanged=True,
                  bytecode_reads='fresh empty prefix', bytecode_writes=False,
                  scope='Offline Start up/down and disabled-Undo Edit colors only',
                  references_sha256=digest(args.references), source=str(source),
                  imported_source_sha256=loaded, cases=results,
                  passed=all(row['different_pixels'] == 0 for row in results))
    (output / 'receipt.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f"{sum(row['different_pixels'] == 0 for row in results)}/{len(results)} exact native regions")
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Exact original-VM gates for the shared WordPad chrome primitives.

Prepared primitive pixels only. Composed guest windows, input, all-preset/font
metrics and applet completeness require their independent acceptance evidence.
"""
import argparse
from array import array
import hashlib
import json
from pathlib import Path
import sys
import cairo
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tools')]
from pixels import read
from check_asset_bundle import validate_bundle
from win95lx.assets.bitmap import BitmapFont
from win95lx.apps.theme_frame import SYSTEM_COLORS
from win95lx.control_panel.theme_appearance import appearance, FontLibrary, parse_metrics
from win95lx.control_panel.menu_typography import draw_heading, heading_geometry, draw_band_edge
from win95lx.control_panel.status_bar import draw_wordpad_status
from win95lx.control_panel.wordpad_colors import draw_editor_bottom
from win95lx.shell.widgets import Painter
from win95lx.shell.window_caption import draw_frame_edges, draw_text


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(project_root, assets, asset_manifest, reference, output):
    project_root, assets = Path(project_root).resolve(), Path(assets).resolve()
    reference, output = Path(reference).resolve(), Path(output).resolve()
    if not output.is_relative_to(project_root / 'private'):
        raise ValueError('Preserve original-derived evidence under private/.')
    spec = json.loads(reference.read_bytes())
    if spec.get('schema') != 1:
        raise ValueError('Unknown WordPad typography reference schema.')
    for name, expected in spec['pins'].items():
        path = (project_root / name).resolve()
        if not path.is_relative_to(project_root) or digest(path) != expected:
            raise ValueError('Native WordPad evidence changed: ' + name)
    bundle = validate_bundle(assets, json.loads(Path(asset_manifest).read_bytes()))
    font = BitmapFont((assets / 'ms-sans-serif-8.fnt').read_bytes())
    appearance.font_resolver = FontLibrary(assets / 'font-library')
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    for case in spec['cases']:
        meta = json.loads((project_root / case['metadata']).read_bytes())
        for key, expected in spec['conditions'].items():
            if meta[key] != expected:
                raise ValueError('Mismatched native WordPad ' + key)
        sw, sh, native = read(project_root / case['image'])
        if [sw, sh] != spec['conditions']['screen']:
            raise ValueError('Native framebuffer size differs from metadata.')
        appearance.values['fonts'], appearance.values['metrics'] = parse_metrics(
            bytes.fromhex(meta['ncm_hex']), bytes.fromhex(meta['icon_metrics_hex']))
        appearance.color_state = None
        appearance.update('colors', {role: tuple((value >> shift) & 255 for shift in (0, 8, 16))
                                    for role, value in zip(SYSTEM_COLORS, meta['colors'])})
        appearance.set_stock_display(True)
        folder = output / case['profile'] / case['group'] / case['state']
        folder.mkdir(parents=True)
        for kind, descriptor in spec['regions'].items():
            x, y, w, h = descriptor['rect'] if isinstance(descriptor, dict) else descriptor
            surface = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
            context = cairo.Context(surface)
            painter = Painter(context, font)
            if kind == 'caption_text':
                painter.fill(0, 0, w, h, 'ActiveTitle')
                draw_text(painter, 'Document - WordPad', (0, 0, w, h))
            elif kind == 'menu_band':
                painter.fill(0, 0, w, h, 'Menu')
                left = 0
                for i, label in enumerate(spec['labels']):
                    _, _, width, _ = heading_geometry(appearance.font('menu', font), label, h - 2)
                    if 'menu_rectangles' in meta:
                        if meta['menu_rectangles'][i]['rect'] != [x + left, y, width, h - 2]:
                            raise ValueError('Native menu geometry does not match the font plan.')
                    context.save()
                    context.translate(left, 0)
                    draw_heading(painter, label, width, h - 2)
                    context.restore()
                    left += width
                draw_band_edge(painter,w,h)
            elif kind == 'status_band':
                draw_wordpad_status(painter, 'For Help, press F1', w, h)
            elif kind == 'editor_bottom':
                draw_editor_bottom(painter,w,0)
            elif kind == 'restored_frame':
                draw_frame_edges(painter, w, h)
            else:
                raise ValueError('Unknown native WordPad chrome region.')
            surface.write_to_png(str(folder / (kind + '.png')))
            surface.flush()
            actual = array('I')
            actual.frombytes(surface.get_data())
            if surface.get_stride() != w * 4:
                raise ValueError('Unexpected Cairo stride.')
            count = different = 0
            for yy in range(h):
                for xx in range(w):
                    if kind == 'restored_frame' and not (xx < 4 or yy < 4 or xx >= w - 4 or yy >= h - 4):
                        continue
                    value = actual[yy * w + xx]
                    rgb = (value >> 16 & 255, value >> 8 & 255, value & 255, 255)
                    different += rgb != native[(y + yy) * sw + x + xx]
                    count += 1
            rows.append(dict(profile=case['profile'], group=case['group'], state=case['state'],
                             region=kind, pixels=count, different_pixels=different))
    source_names = ('src/win95lx/shell/window_caption.py', 'src/win95lx/shell/widgets.py',
                    'src/win95lx/control_panel/menu_typography.py', 'src/win95lx/control_panel/status_bar.py',
                    'src/win95lx/assets/live_regions.py','src/win95lx/control_panel/wordpad_colors.py')
    result = dict(passed=not any(row['different_pixels'] for row in rows), comparisons=len(rows),
                  pixels=sum(row['pixels'] for row in rows),
                  different_pixels=sum(row['different_pixels'] for row in rows), rows=rows,
                  native_reference_sha256=digest(reference), assets=bundle,
                  source_sha256={name: digest(ROOT / name) for name in source_names},
                  validator_sha256=digest(Path(__file__)), scope=__doc__)
    (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, default=ROOT)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--asset-manifest', type=Path, required=True)
    parser.add_argument('--reference', type=Path, default=ROOT / 'config/wordpad-typography-reference.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = run(args.project_root, args.assets, args.asset_manifest, args.reference, args.output)
    print(json.dumps({key: result[key] for key in ('passed', 'comparisons', 'pixels', 'different_pixels')}))
    return int(not result['passed'])


if __name__ == '__main__':
    raise SystemExit(main())

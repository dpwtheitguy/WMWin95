#!/usr/bin/env python3
"""Compare executed Explorer client clipping with sealed native DefView bounds.

This is a geometry gate, not a pixel or whole-window acceptance test. A failing
case stays failing; it must not be hidden by a crop derived from our renderer.
"""
import argparse
import hashlib
import json
import sys
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--reference-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--references', type=Path,
                        default=ROOT/'config/explorer-client-allocations.json')
    args = parser.parse_args()
    source, assets, references = (p.resolve() for p in
                                 (args.source, args.assets, args.reference_root))
    output = args.output.resolve()
    if output.exists() or not output.is_relative_to(references/'private'):
        parser.error('Use a fresh private output directory below the reference root.')
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(source), str(ROOT/'tools')]
    import cairo
    from copy import deepcopy
    from types import SimpleNamespace as NS
    from unittest.mock import patch
    from candidate_scope import inventory
    from win95lx.shell import computer_view
    from win95lx.shell.model import Window
    from win95lx.shell.widgets import Painter
    from win95lx.assets.bitmap import BitmapFont
    from win95lx.control_panel.theme_appearance import (
        appearance, DEFAULTS, FONT_ROLES, FontLibrary, _logfont, validate_metrics)
    assert Path(computer_view.__file__).resolve().is_relative_to(source)
    config = json.loads(args.references.read_text())
    if config.get('schema') != 1 or not config.get('cases'):
        raise ValueError('A nonempty allocation manifest is required.')
    initial = inventory(source)
    inputs = {}

    def verify(base, entry):
        path = base/entry['path']
        if path.is_symlink() or not path.resolve().is_relative_to(base):
            raise ValueError('Invalid input path.')
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != entry['sha256']:
            raise ValueError('Changed sealed input: '+str(path))
        inputs[str(path)] = digest
        return raw

    tree_hashes = {}

    def tree_digest(entry):
        folder = assets/entry['path']
        if folder.is_symlink() or not folder.resolve().is_relative_to(assets):
            raise ValueError('Invalid asset tree.')
        files = {}
        for path in sorted(folder.rglob('*')):
            if path.is_symlink():
                raise ValueError('Symlink in sealed asset tree.')
            if path.is_file():
                files[str(path.relative_to(folder))] = hashlib.sha256(path.read_bytes()).hexdigest()
        if len(files) != entry['files']:
            raise ValueError('Changed asset-tree file count.')
        return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()

    for entry in config['asset_trees']:
        digest = tree_digest(entry)
        if digest != entry['sha256']:
            raise ValueError('Changed asset tree.')
        tree_hashes[entry['path']] = digest
    for entry in config['assets']:
        verify(assets, entry)
    font = BitmapFont((assets/'ms-sans-serif-8.fnt').read_bytes())
    results = []
    saved = appearance.values
    resolver = appearance.font_resolver
    appearance.font_resolver = FontLibrary(assets/'font-library')
    try:
        for case in config['cases']:
            meta = json.loads(verify(references, case['metadata']))
            receipt = json.loads(verify(references, case['receipt']))
            restore = json.loads(verify(references, case['restore']))
            status = json.loads(verify(references, case['final_status']))
            if (not receipt['done']['complete'] or not restore['loaded'] or
                    not restore['dimensions_match'] or restore['different_pixels'] or
                    not restore['media_equal'] or not status['running']):
                raise ValueError('Native capture or checkpoint restoration was not accepted.')
            verify(references, case['framebuffer'])
            if (meta['dpi'], meta['bpp'], meta['lcid']) != (96, 8, 1033):
                raise ValueError('Unsupported native display conditions.')
            bounds = meta['window']
            native = [c['rect'] for c in meta['controls']
                      if c['class'] == 'SHELLDLL_DefView' and c['visible']]
            if len(native) != 1 or bounds != case['window']:
                raise ValueError('Ambiguous native viewport or changed window.')
            # The two-pixel sunken edge belongs to DefView; capture includes it.
            # Independently pinned HWND data determines the expected interior.
            x, y, w, h = native[0]
            expected = [x+2, y+2, w-4, h-4]
            appearance.values = deepcopy(DEFAULTS)
            ncm = bytes.fromhex(meta['ncm_hex'])
            if len(ncm) != 340 or struct.unpack_from('<I', ncm)[0] != 340:
                raise ValueError('Invalid native NONCLIENTMETRICS.')
            offsets = dict(border_width=4, scroll_width=8, scroll_height=12,
                           caption_width=16, caption_height=20,
                           small_caption_width=84, small_caption_height=88,
                           menu_width=152, menu_height=156)
            metrics = appearance.values['metrics']
            metrics.update({key: struct.unpack_from('<i', ncm, offset)[0]
                            for key, offset in offsets.items()})
            appearance.values['metrics'] = validate_metrics(metrics)
            for role, offset in zip(FONT_ROLES[:5], (24, 92, 160, 220, 280)):
                appearance.values['fonts'][role] = _logfont(ncm, offset)
            image = cairo.ImageSurface(cairo.FORMAT_RGB24, *meta['screen'])
            shell = NS(assets=assets, images={'mouse': None}, small_images={},
                       popup=None, address_window=None, item_selection=None,
                       hit=lambda *a: None)
            win = Window('computer', 'My Computer', *bounds, web_view=False)
            clips = []

            def observe(_shell, painter, *_args, **_kwargs):
                l, t, r, b = painter.cr.clip_extents()
                clips.append([int(l), int(t), int(r-l), int(b-t)])

            with patch('win95lx.shell.namespace_view.draw', side_effect=observe):
                computer_view.draw(shell, Painter(cairo.Context(image), font), win)
            if len(clips) != 1:
                raise ValueError('The runtime did not draw exactly one namespace viewport.')
            actual = clips[0]
            results.append(dict(case=case['name'], expected=expected, actual=actual,
                                delta=[a-b for a,b in zip(actual, expected)],
                                passed=actual == expected))
    finally:
        appearance.values = saved
        appearance.font_resolver = resolver
    if inventory(source) != initial:
        raise ValueError('Source changed during allocation check.')
    if any(hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest
           for path, digest in inputs.items()):
        raise ValueError('Input changed during allocation check.')
    if any(tree_digest(entry) != entry['sha256'] for entry in config['asset_trees']):
        raise ValueError('Asset tree changed during allocation check.')
    output.mkdir(parents=True)
    report = dict(passed=all(row['passed'] for row in results), cases=results,
                  inputs=inputs, asset_trees=tree_hashes, scope=config['scope'],
                  source_inventory_sha256=hashlib.sha256(
                      json.dumps(initial, sort_keys=True).encode()).hexdigest())
    (output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

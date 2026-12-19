#!/usr/bin/env python3
"""Replay prepared Explorer font ownership against sealed original control records.

API font identity, cell/label metrics and toolbar button plans only. This does
not accept full control pixels, live Apply, focus, input or guest delivery.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROLES = ('header', 'menu', 'toolbar', 'address', 'status')


def verify(base, entry):
    relative = Path(entry['path'])
    path = base / relative
    if relative.is_absolute() or path.is_symlink() or not path.resolve().is_relative_to(base.resolve()):
        raise ValueError('Invalid sealed native input path.')
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry['sha256']:
        raise ValueError('Changed native input: ' + str(relative))
    return raw


def control_roles(meta):
    """Only visible controls; the hidden Favorites toolbar also has ID zero."""
    result = {}
    for control in meta['controls']:
        if not control['visible'] or not control.get('font_hex'):
            continue
        kind = control['class']
        role = {'ReBarWindow32': 'header', 'ComboBoxEx32': 'address',
                'msctls_statusbar32': 'status'}.get(kind)
        if kind == 'ToolbarWindow32':
            role = {0: 'menu', 40960: 'toolbar'}.get(control['id'])
        if role is not None:
            if role in result:
                raise ValueError('Ambiguous native font owner: ' + role)
            result[role] = control
    if set(result) != set(ROLES):
        raise ValueError('Incomplete native font owners.')
    return result


def capture_is_restored(receipt, restore, status):
    if (not receipt['done'].get('complete') or not restore['loaded']
            or not restore['dimensions_match'] or restore['different_pixels'] != 0
            or not restore['media_equal'] or not status['running']
            or status['status'] != 'running'):
        raise ValueError('Native run or checkpoint restoration is incomplete.')


def validate_cases(config):
    expected={(i, state) for i in range(13) for state in ('existing', 'reopened')}
    if (config['schema'] != 1 or config['expected_states'] != 26
            or len(config['cases']) != 26
            or {(r['preset'], r['lifetime']) for r in config['cases']} != expected):
        raise ValueError('Complete thirteen-preset lifetime coverage is required.')


def validate_state(meta, case, versions):
    if ((meta['dpi'], meta['bpp'], meta['lcid']) != (96, 8, 1033)
            or meta['os'] != [4, 0, 1111] or meta['screen'] != [800, 600]
            or meta['versions'] != versions):
        raise ValueError('Native profile or display conditions changed.')
    # Native CPL label can change after Apply: the two independently queried
    # pre-Apply labels bind the action, while later label readback is retained.
    if (meta['requested'] != case['name'] or meta['before_apply_selected'] != case['name']
            or case['lifetime'] == 'existing' and meta['checks'] != [0, 0, 0, 0, 0, 0, 1, 1]):
        raise ValueError('Native preset or selected component mask changed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'assets', 'reference-root', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--references', type=Path,
                        default=ROOT/'config/explorer-font-ownership-reference.json')
    args = parser.parse_args()
    source, assets, reference_root, output = (p.resolve() for p in
        (args.source, args.assets, args.reference_root, args.output))
    if output.exists() or not output.is_relative_to(reference_root/'private'):
        parser.error('Use a fresh private output directory.')
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(source), str(ROOT/'tools')]
    from copy import deepcopy
    from types import SimpleNamespace
    from unittest.mock import patch
    from candidate_scope import inventory
    from win95lx.shell.explorer_fonts import prepare
    from win95lx.control_panel.theme_appearance import DEFAULTS, FontLibrary, _logfont, parse_metrics
    from win95lx.assets.bitmap import BitmapFont
    assert Path(sys.modules[prepare.__module__].__file__).resolve().is_relative_to(source)
    source_before, assets_before = inventory(source), inventory(assets)
    config = json.loads(args.references.read_text())
    validate_cases(config)
    run_receipts = {}
    for run in config['runs']:
        documents = {k: json.loads(verify(reference_root, run[k]))
                     for k in ('receipt', 'restore', 'status')}
        capture_is_restored(**documents)
        receipt = documents['receipt']
        if run['id'] in run_receipts:
            raise ValueError('Duplicate native run identity.')
        run_receipts[run['id']] = receipt
        for key, name in (('source', 'probe'), ('binary', 'binary'), ('capture', 'capture')):
            raw = verify(reference_root, run[name])
            if hashlib.sha256(raw).hexdigest() != receipt[key]:
                raise ValueError('Capture and compiled probe identity disagree.')
    fallback = BitmapFont((assets/'ms-sans-serif-8.fnt').read_bytes())
    library = FontLibrary(assets/'font-library')
    rows = []; layout_diagnostics = []
    for case in config['cases']:
        meta = json.loads(verify(reference_root, case['metadata']))
        verify(reference_root, case['framebuffer'])
        state = run_receipts[case['run']]['states'][case['state']]
        if (state['meta_sha256'] != case['metadata']['sha256']
                or state['png_sha256'] != case['framebuffer']['sha256']):
            raise ValueError('State is not bound to its completed capture receipt.')
        validate_state(meta, case, config['versions'])
        fonts, metrics = parse_metrics(bytes.fromhex(meta['ncm_hex']),
                                       bytes.fromhex(meta['icon_metrics_hex']))
        runtime = SimpleNamespace(values=deepcopy(DEFAULTS), font_resolver=library)
        runtime.values.update(fonts=fonts, metrics=metrics)
        prepared = prepare(runtime, fallback)
        controls = control_roles(meta)
        for role in ROLES:
            control = controls[role]
            identity = json.dumps(dict(prepared.records[role]), sort_keys=True)
            if library.native_fonts is None or identity not in library.native_fonts.fonts:
                raise ValueError('Unqualified native font request for ' + role)
            font = getattr(prepared, role)
            expected_record = _logfont(bytes.fromhex(control['font_hex']), 0)
            # Verify warmed operation uses memory. Native whole-string raster
            # qualification belongs to the separately pinned font atlas gate.
            with patch.object(Path, 'open', side_effect=AssertionError('Warm font metrics performed file I/O.')):
                actual_extent = [font.width('Address'), font.height]
            row = dict(preset=case['name'], lifetime=case['lifetime'], role=role,
                       record_equal=dict(prepared.records[role]) == expected_record,
                       native_extent=control['address_extent'], actual_extent=actual_extent,
                       native_height=control['font_metrics'][0], actual_height=font.height)
            row['passed'] = (row['record_equal'] and row['native_extent'] == actual_extent
                             and row['native_height'] == font.height)
            rows.append(row)
        actual_size = list(prepared.toolbar_size())
        rows.append(dict(preset=case['name'], lifetime=case['lifetime'], role='toolbar-size',
                         native=controls['toolbar']['button_size'], actual=actual_size,
                         passed=controls['toolbar']['button_size'] == actual_size))
        # Keep the next migration's failures visible. This diagnostic supplies
        # measured caption sizes; it is not an accepted live metric producer.
        from win95lx.shell.window_caption import CaptionMetrics
        sm=meta['system_metrics']
        caption=CaptionMetrics(frame_x=sm[0],frame_y=sm[1],width=sm[4],height=sm[5],
                               icon_width=sm[11],icon_height=sm[12])
        plan=prepared.metrics(caption,toolbar_button_height=actual_size[1]).layout(*meta['window'])
        native_view=next(c['rect'] for c in meta['controls'] if c['class']=='SHELLDLL_DefView')
        layout_diagnostics.append(dict(preset=case['name'],lifetime=case['lifetime'],
                                       actual=list(plan.view),native=native_view,
                                       matched=list(plan.view)==native_view))
    assert inventory(source) == source_before and inventory(assets) == assets_before
    report = dict(layout_diagnostics=layout_diagnostics, scope=__doc__, passed=all(row['passed'] for row in rows), rows=rows,
                  source_inventory_sha256=hashlib.sha256(json.dumps(source_before,sort_keys=True).encode()).hexdigest(),
                  asset_inventory_sha256=hashlib.sha256(json.dumps(assets_before,sort_keys=True).encode()).hexdigest())
    output.mkdir()
    (output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(states=len(config['cases']), checks=len(rows), provisional_layout_matches=sum(r['matched']for r in layout_diagnostics),
                          passing=sum(row['passed'] for row in rows), passed=report['passed'])))
    return int(not report['passed'])


if __name__ == '__main__':
    raise SystemExit(main())

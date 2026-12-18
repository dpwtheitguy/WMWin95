#!/usr/bin/env python3
"""Compare formatters with independently captured native Windows locale API output."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from candidate_scope import inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'src')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    if output.is_relative_to(source):
        parser.error('Evidence must be outside the source tree.')
    output.mkdir(parents=True, exist_ok=False)
    before = inventory(source)
    sys.path.insert(0, str(source))
    from win95lx.control_panel import regional_preferences as preferences
    assert Path(preferences.__file__).resolve().is_relative_to(source)
    config = json.loads((ROOT / 'config/regional-format-reference.json').read_text())

    def read(reference):
        path = ROOT / reference['path']
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == reference['sha256'], path
        return data

    roster = json.loads(read(config['roster']))
    assert list(preferences.REGIONS) == [row['label'] for row in roster]
    presets = {row['lcid']: preferences.regional_preset(row['label']) for row in roster}
    amounts = ('123456789.25', '-123456789.25', '-0.75', '0', '-0.001', '2.5', '123456789.125')
    results = []
    for profile, references in config['profiles'].items():
        for group, reference in references.items():
            signature, *records = read(reference).decode('ascii').splitlines()
            assert len(records) == reference['records']
            seen, differences = set(), []
            for record in records:
                raw_lcid, kind, raw_index, count, error, raw = record.split('\t')
                index = int(raw_index)
                key = (raw_lcid, kind, index)
                assert key not in seen and error == '0'
                seen.add(key)
                assert int(count) == len(raw) // 2 + 1
                expected = bytes.fromhex(raw).decode('cp1252')
                preset = presets[int(raw_lcid, 16)]
                if group == 'styles':
                    pattern = getattr(preferences.LOCALES[preset.region], kind)[index]
                    actual = (preset.time if kind == 'time_style' else preset.date)(
                        datetime(2001, 2, 3, 17, 5, 7), pattern)
                elif kind in ('number', 'currency'):
                    actual = preset.number(amounts[index], kind == 'currency')
                elif kind in ('time', 'clock'):
                    stamp = datetime(2001, 2, 3, (9, 17, 0)[index], 5, 7)
                    actual = (preset.short_time if kind == 'clock' else preset.time)(stamp)
                else:
                    pattern = {'short': preset.short_date, 'long': preset.long_date,
                               'abbr': 'ddd dd MMM yyyy'}[kind]
                    actual = preset.date(datetime(2001, index + 1, 3), pattern)
                if actual != expected:
                    differences.append({'lcid': raw_lcid, 'kind': kind, 'index': index,
                                        'expected': expected, 'actual': actual})
            results.append({'profile': profile, 'group': group, 'signature': signature,
                            'comparisons': len(seen), 'differences': differences,
                            'reference_sha256': reference['sha256']})
    assert before == inventory(source), 'Source changed during comparisons.'
    passed = not any(row['differences'] for row in results)
    report = {'passed': passed, 'source': str(source), 'source_inventory': before,
              'scope': config['scope'], 'results': results,
              'comparisons': sum(row['comparisons'] for row in results)}
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    assert passed, output / 'report.json'
    print(f"PASS: {report['comparisons']} independent native formatting comparisons")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Print compact verdicts from existing regression receipts; never rerun tests."""
import argparse
import json
from pathlib import Path


def summarize(value):
    if 'input_sha256' in value and 'total' in value:
        failed = list(value.get('failed', [])) + list(value.get('errors', []))
        skipped = value.get('skipped', [])
        passed = not failed and not skipped and value['total'] > 0
        return dict(status='passed' if passed else 'failed', kind='unit',
                    checks=value['total'], failed=failed, skipped=len(skipped),
                    seconds=value.get('seconds'), scope=value.get('scope'))
    if 'complete' in value and 'rows' in value:
        rows = value['rows']
        failed = [row['size'] for row in rows if row.get('passed') is not True]
        passed = value['complete'] is True and bool(rows) and not failed
        return dict(status='passed' if passed else 'failed', kind='virtual-display',
                    complete=value['complete'], cases=len(rows),
                    checks=sum(row.get('checks', 0) for row in rows), failed=failed,
                    seconds=round(sum(row.get('seconds', 0) for row in rows), 3),
                    scope='Recorded virtual-display checks only; no physical hardware or full-window pixel acceptance.')
    raise ValueError('Unsupported receipt schema')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipts', nargs='+', type=Path)
    args = parser.parse_args()
    failed = False
    for path in args.receipts:
        try:
            row = summarize(json.loads(path.read_text()))
        except (OSError, ValueError, KeyError, TypeError) as error:
            row = dict(status='failed', error=str(error))
        failed |= row['status'] != 'passed'
        print(json.dumps(dict(receipt=str(path), **row)))
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())

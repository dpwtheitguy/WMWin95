#!/usr/bin/env python3
"""Check observed external-window transitions, not an implementation's intent.

This validates actor receipts only. It sends no X11 commands and never grants
managed-session evidence to an unmanaged session or to another application.
"""
import argparse
import json
from pathlib import Path


def evaluate(record):
    if record.get('schema') != 1 or record.get('session') not in ('managed', 'no-wm'):
        raise ValueError('Require schema1 and an explicit managed/no-wm session')
    stages = record['stages']
    before, minimized, restored = (stages[key] for key in ('before', 'minimized', 'restored'))
    checks = []

    def check(name, ok):
        checks.append(dict(name=name, passed=bool(ok)))

    identity = before['process_identity']
    check('process-identity-present', all(identity.get(k) is not None for k in ('pid', 'start_ticks', 'exe_device', 'exe_inode')))
    check('same-live-process', all(s['process_identity'] == identity and s['alive'] is True for s in (before, minimized, restored)))
    check('same-client', before['xid'] == minimized['xid'] == restored['xid'])
    check('initially-visible', before['map_state'] == 'IsViewable')
    check('minimized-not-visible', minimized['map_state'] == 'IsUnMapped')
    check('minimized-iconic', minimized['wm_state'] == 'Iconic')
    check('task-retained', minimized['task_present'] is True)
    check('one-physical-restore-click', record.get('restore_clicks') == 1 and record.get('input_kind') in ('physical', 'xtest'))
    check('restored-visible-normal', restored['map_state'] == 'IsViewable' and restored['wm_state'] == 'Normal')
    check('restored-focused', restored['focus_in_client'] is True)
    check('bounds-preserved', restored['bounds'] == before['bounds'])
    check('maximize-state-preserved', restored['maximized'] == before['maximized'])
    check('work-area-preserved', restored['work_area'] == before['work_area'])
    if 'content_token' in before:
        check('content-preserved', restored.get('content_token') == before['content_token'])
    check('source-bound', bool(record.get('source_sha256')) and bool(record.get('artifacts')))
    check('wm-observed', record.get('wm_observation', {}).get('session') == record['session'])
    return dict(status='passed' if all(c['passed'] for c in checks) else 'failed',
                session=record['session'], checks=checks,
                scope='One recorded minimize/restore transition only; not generic WM, visual, coverage, or performance acceptance.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.receipt.read_text()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = dict(status='failed', error=str(error))
    print(json.dumps(result))
    return int(result['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())

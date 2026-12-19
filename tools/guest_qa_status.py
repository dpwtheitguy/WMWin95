"""Verify actual service-exit evidence; collected-unit defaults prove nothing."""
import argparse
import json
from pathlib import Path


def parse_properties(text):
    result = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        key, separator, value = line.partition('=')
        if not separator or not key or key in result:
            raise ValueError('Invalid or duplicate service property.')
        result[key] = value
    return result


def service_exit_evidence(properties, expected_unit):
    required = {'Id': expected_unit, 'LoadState': 'loaded', 'Result': 'success',
                'ExecMainCode': '1', 'ExecMainStatus': '0', 'MainPID': '0'}
    missing = [key for key, value in required.items() if properties.get(key) != value]
    if (properties.get('ActiveState'), properties.get('SubState')) not in {
            ('active', 'exited'), ('inactive', 'dead')}:
        missing.append('terminal_state')
    for key in ('ExecMainStartTimestamp', 'ExecMainExitTimestamp'):
        if properties.get(key) in (None, '', 'n/a'):
            missing.append(key)
    return {'unit': expected_unit, 'verified_service_success': not missing,
            'missing_or_inconsistent': missing}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--properties', type=Path, required=True)
    parser.add_argument('--unit', required=True)
    args = parser.parse_args()
    result = service_exit_evidence(parse_properties(args.properties.read_text()), args.unit)
    print(json.dumps(result))
    return 0 if result['verified_service_success'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

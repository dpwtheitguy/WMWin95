#!/usr/bin/env python3
"""Read-only host storage gate before a guest test or snapshot allocates space."""
import argparse
import json
import os
from pathlib import Path

MIB=1024*1024


def inspect_storage(path,required_bytes,*,statvfs=None):
    if type(required_bytes)is not int or required_bytes<=0:
        raise ValueError('Required free space must be a positive integer number of bytes.')
    path=Path(path).resolve(strict=True)
    data=(statvfs or os.statvfs)(path)
    # f_bfree includes reserved blocks that this unprivileged QEMU cannot use.
    available=data.f_bavail*data.f_frsize
    return {'path':str(path),'available_bytes':available,
            'required_bytes':required_bytes,'passed':available>=required_bytes,
            'scope':'Host filesystem at inspection time;does not reserve space or prove guest filesystem capacity.'}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',type=Path,help='Existing VM disk or containing directory')
    parser.add_argument('--required-free-mib',type=int,default=2048,
                        help='Operation-specific minimum;default2048. Include RAM/checkpoint growth for snapshots.')
    args=parser.parse_args(argv)
    try:report=inspect_storage(args.path,args.required_free_mib*MIB)
    except (OSError,ValueError)as exc:
        parser.error(str(exc))
    print(json.dumps(report,indent=2))
    return 0 if report['passed']else 1


if __name__=='__main__':raise SystemExit(main())

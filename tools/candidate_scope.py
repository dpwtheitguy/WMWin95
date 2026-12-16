#!/usr/bin/env python3
"""Verify a complete candidate tree against its exact baseline, not selected files."""
import argparse
import hashlib
import json
import stat
from pathlib import Path, PurePosixPath


def inventory(root):
    root=Path(root).resolve()
    if not root.is_dir():raise ValueError('Source root is not a directory')
    result={}
    for path in sorted(root.rglob('*')):
        relative=path.relative_to(root)
        if '__pycache__'in relative.parts or path.suffix in ('.pyc','.pyo'):continue
        if path.is_symlink():raise ValueError('Source inventory refuses symlinks: '+relative.as_posix())
        if not path.is_file():continue
        before=path.stat();data=path.read_bytes();after=path.stat()
        if (before.st_size,before.st_mtime_ns,before.st_mode)!=(after.st_size,after.st_mtime_ns,after.st_mode):
            raise ValueError('Source changed during inventory: '+relative.as_posix())
        result[relative.as_posix()]={'sha256':hashlib.sha256(data).hexdigest(),'mode':stat.S_IMODE(after.st_mode)}
    return result


def compare(baseline,candidate,allowed):
    allowed=set(allowed)
    for name in allowed:
        path=PurePosixPath(name)
        if path.is_absolute()or '..'in path.parts or str(path)!=name or name in ('','.'):raise ValueError('Allow exact relative file paths only')
    changed=sorted(name for name in baseline.keys()|candidate.keys() if baseline.get(name)!=candidate.get(name))
    unexpected=[name for name in changed if name not in allowed]
    return {'status':'fail'if unexpected else'pass','changed':changed,'unexpected':unexpected,
            'allowed':sorted(allowed),'baseline':baseline,'candidate':candidate,
            'scope':'Complete source-tree identity/scope audit only; no functional or visual acceptance.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True)
    p.add_argument('--allow',nargs='+',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    private=Path(__file__).resolve().parents[1]/'private';output=a.output.resolve()
    if not output.is_relative_to(private.resolve()):p.error('Keep source receipts under private/')
    if output.exists():p.error('Preserve existing receipts; choose a fresh output')
    if any(output.is_relative_to(path.resolve())for path in (a.baseline,a.candidate)):p.error('Receipt must not alter either source tree')
    before,candidate=inventory(a.baseline),inventory(a.candidate);report=compare(before,candidate,a.allow)
    if inventory(a.baseline)!=before or inventory(a.candidate)!=candidate:raise ValueError('Source tree changed during scope audit')
    report.update(baseline_root=str(a.baseline.resolve()),candidate_root=str(a.candidate.resolve()))
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({key:report[key]for key in ('status','changed','unexpected')}))
    return int(report['status']!='pass')


if __name__=='__main__':raise SystemExit(main())

#!/usr/bin/env python3
"""Apply an explicit offline QCOW2 retention plan; never delete guest images.

The plan must contain exact before-info and retained snapshot IDs. Each changed
image gets a verified current-disk backup before pruning. Snapshot history being
removed is intentionally not backed up. QEMU's image locks remain enabled.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time


def retained_ids(before, keep):
    snapshots = before.get('snapshots', [])
    ids = [s['id'] for s in snapshots]
    if len(ids) != len(set(ids)) or not keep or len(keep) != len(set(keep)):
        raise ValueError('Use a nonempty unambiguous retained ID set.')
    if len(keep) > 3 or not set(keep).issubset(ids):
        raise ValueError('Keep one to three existing snapshots.')
    return [s for s in snapshots if s['id'] not in keep]


def command(args, log):
    with log.open('x') as stream:
        result = subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, timeout=1800)
    if result.returncode:
        raise RuntimeError(f'Command failed ({result.returncode}); inspect {log}')
    return log.read_text()


def info(path):
    return json.loads(subprocess.check_output(['qemu-img', 'info', '--output=json', str(path)], text=True, timeout=30))


def save(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    os.replace(temporary, path)


def apply(row, output):
    path = Path(row['path'])
    if path.is_symlink() or path.resolve() != path or not path.is_file() or ',' in str(path):
        raise ValueError('Use an existing nonredirected absolute image path without commas.')
    before = info(path)
    if before != row['before'] or before['format'] != 'qcow2' or before.get('backing-filename'):
        raise ValueError('Image changed since planning, or unsupported backing chain.')
    remove = retained_ids(before, row['keep_ids'])
    if not remove:
        return {'path': str(path), 'removed': 0}
    output.mkdir(mode=0o700)
    save(output/'before.json', before)
    expected = [s for s in before['snapshots'] if s['id'] in row['keep_ids']]
    measure = json.loads(subprocess.check_output(['qemu-img','measure','--output=json','-O','qcow2',str(path)], text=True))
    if shutil.disk_usage(output).free < measure['required'] + 4 * 2**30:
        raise RuntimeError('Insufficient space for current-state safety copy plus reserve.')
    print(f'{path.name}: checking and backing up current disk; retaining {len(expected)}, removing {len(remove)}', flush=True)
    command(['qemu-img','check','--output=json',str(path)], output/'check-before.json')
    backup = output/'current-state-safety-copy.qcow2'
    command(['qemu-img','convert','-f','qcow2','-O','qcow2',str(path),str(backup)], output/'backup-convert.log')
    command(['qemu-img','compare','-f','qcow2','-F','qcow2',str(path),str(backup)], output/'compare-before.log')
    # Recheck snapshot history after the copy; a running VM also conflicts with
    # the exclusive image lock taken by each snapshot mutation below.
    if info(path).get('snapshots',[]) != before['snapshots']:
        raise RuntimeError('Snapshot history changed during backup.')
    options = 'driver=qcow2,file.driver=file,file.filename='+str(path)+',discard=unmap,pass-discard-snapshot=on'
    journal = {'path':str(path),'retained':expected,'removed':[], 'verified':False}
    save(output/'journal.json', journal)
    for number, snapshot in enumerate(remove, 1):
        command(['qemu-img','snapshot','--image-opts','-d',snapshot['id'],options], output/f'delete-{number:04d}.log')
        journal['removed'].append(snapshot)
        save(output/'journal.json', journal)
        if number % 50 == 0:
            print(f'{path.name}: removed {number}/{len(remove)}', flush=True)
    after = info(path)
    if after.get('snapshots',[]) != expected or after['virtual-size'] != before['virtual-size']:
        raise RuntimeError('Unexpected retained snapshot metadata or virtual disk size; keep safety copy.')
    command(['qemu-img','check','--output=json',str(path)], output/'check-after.json')
    command(['qemu-img','compare','-f','qcow2','-F','qcow2',str(path),str(backup)], output/'compare-after.log')
    save(output/'after.json', after)
    journal.update(verified=True, before_bytes=before['actual-size'], after_bytes=after['actual-size'])
    save(output/'journal.json', journal)
    # Delete only this run's generated current-state copy after both content
    # comparisons, retained metadata and structural checks pass.
    backup.unlink()
    print(f'{path.name}: verified; {before["actual-size"]/2**30:.2f} → {after["actual-size"]/2**30:.2f} GiB', flush=True)
    return journal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args(); plan=json.loads(args.plan.read_text())
    rows=plan['images']; paths=[row['path']for row in rows]
    if len(paths)!=len(set(paths)):raise ValueError('Duplicate image paths.')
    for row in rows:retained_ids(row['before'],row['keep_ids'])
    if not args.apply:
        print(json.dumps([{'path':r['path'],'remove':len(retained_ids(r['before'],r['keep_ids'])),'keep':len(r['keep_ids'])}for r in rows],indent=2));return
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    save(args.output/'plan.json',plan)
    results=[]; started=time.monotonic()
    for index,row in enumerate(rows):
        results.append(apply(row,args.output/f'image-{index:02d}'))
        save(args.output/'summary.json',{'complete':False,'images':results,'seconds':time.monotonic()-started})
    save(args.output/'summary.json',{'complete':True,'images':results,'seconds':time.monotonic()-started})


if __name__=='__main__':main()

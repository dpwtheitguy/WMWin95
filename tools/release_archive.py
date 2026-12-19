#!/usr/bin/env python3
"""Publish a source-only release archive from an exact reviewed inventory."""
import argparse,hashlib,io,json,os,tarfile,tempfile
from pathlib import Path
from candidate_scope import inventory


def build_source_archive(source,manifest_path,output):
    if Path(output).is_symlink():raise ValueError('Do not publish through an output symlink.')
    source=Path(source).resolve();manifest_path=Path(manifest_path).resolve();output=Path(output).resolve()
    if output.is_relative_to(source):raise ValueError('Keep release archives outside source trees.')
    if output.exists():raise FileExistsError(output)
    raw=manifest_path.read_bytes();expected=json.loads(raw)
    if not expected or inventory(source)!=expected:raise ValueError('Source does not match its reviewed inventory.')
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.release-archive-',dir=output.parent)
    temporary=Path(name)
    try:
        with os.fdopen(fd,'w+b') as stream,tarfile.open(fileobj=stream,mode='w') as archive:
            for relative,row in sorted(expected.items()):
                path=source/relative;data=path.read_bytes()
                if len(data)>=32000000 or hashlib.sha256(data).hexdigest()!=row['sha256']:
                    raise ValueError('Source changed while packaging: '+relative)
                item=tarfile.TarInfo('src/'+relative);item.size=len(data);item.mode=row['mode'];item.mtime=int(path.stat().st_mtime)
                archive.addfile(item,io.BytesIO(data))
            item=tarfile.TarInfo('source-manifest.json');item.size=len(raw);item.mode=0o644
            archive.addfile(item,io.BytesIO(raw))
        if inventory(source)!=expected or manifest_path.read_bytes()!=raw:
            raise ValueError('Release inputs changed while packaging.')
        with tarfile.open(temporary,'r') as archive:
            members=archive.getmembers();names=[m.name for m in members]
            if len(names)!=len(set(names)) or set(names)!={'source-manifest.json'}|{'src/'+p for p in expected}:
                raise ValueError('Unexpected release archive members.')
            for member in members:
                data=archive.extractfile(member).read()
                if member.name=='source-manifest.json':
                    if data!=raw:raise ValueError('Release manifest verification failed.')
                else:
                    row=expected[member.name[4:]]
                    if member.mode!=row['mode'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
                        raise ValueError('Release archive verification failed: '+member.name)
        # link is an atomic, no-overwrite publication even if another writer
        # creates the requested destination after the initial existence check.
        os.link(temporary,output)
    finally:
        temporary.unlink(missing_ok=True)
    return {'source_files':len(expected),'archive_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
            'manifest_sha256':hashlib.sha256(raw).hexdigest(),'bytecode_included':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True);parser.add_argument('--manifest',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();print(json.dumps(build_source_archive(args.source,args.manifest,args.output)))

if __name__=='__main__':main()

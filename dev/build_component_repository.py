#!/usr/bin/env python3
"""Prepare a private, flat APT source from a reviewed local component build."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]


def build(manifest_path,output):
    manifest_path=Path(manifest_path);record=json.loads(manifest_path.read_text())
    source=Path(record['path'])
    if not source.is_absolute():source=ROOT/source
    payload=source.read_bytes()
    if record.get('package')!='win95lx-event-viewer' or record.get('architecture')!='all' or hashlib.sha256(payload).hexdigest()!=record.get('deb_sha256'):
        raise ValueError('The reviewed optional package content does not match its manifest.')
    version=record.get('version')
    if (not isinstance(version,str) or re.fullmatch(r'[0-9][a-z0-9.+~]*',version) is None
            or source.name!=f"{record['package']}_{version}_all.deb"):
        raise ValueError('The component package filename or version is invalid.')
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    pool=output/'pool';pool.mkdir()
    copied=pool/source.name;copied.write_bytes(payload);copied.chmod(0o644)
    fields=subprocess.check_output(['dpkg-deb','-f',str(copied),'Package','Version','Architecture'],text=True)
    expected=f"Package: {record['package']}\nVersion: {version}\nArchitecture: all\n"
    if fields!=expected:raise ValueError('The package identity changed after review.')
    control=subprocess.check_output(['dpkg-deb','-f',str(copied)],text=True).rstrip()
    text=(control+f"\nFilename: pool/{source.name}\nSize: {len(payload)}\nSHA256: {record['deb_sha256']}\n\n").encode()
    (output/'Packages').write_bytes(text)
    (output/'Packages.gz').write_bytes(gzip.compress(text,mtime=0))
    result={'schema':1,'package':record['package'],'version':record['version'],'architecture':'all',
            'deb_sha256':record['deb_sha256'],'packages_sha256':hashlib.sha256(text).hexdigest(),
            'input_manifest_sha256':hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            'host_install_performed':False,'source_registered':False,
            'setup_source':f'deb [trusted=yes] copy:/opt/win95lx/components/repository-{version} ./',
            'setup_contract':'Installer places the reviewed repository in the versioned root-owned directory and registers the copy: source. Unlike file:, copy: caches binary packages for the later --no-download commit. Never configure sources in an applet click handler.'}
    (output/'repository.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-manifest',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not args.output.resolve().is_relative_to((ROOT/'private').resolve()):parser.error('Keep component sources under private/.')
    print(json.dumps(build(args.build_manifest,args.output),indent=2))

if __name__=='__main__':main()

#!/usr/bin/env python3
"""Build the optional Event Viewer package privately; never install or remove it."""
import argparse
import ast
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
VERSION='2026.12.17.1'
PACKAGE='win95lx-event-viewer'
CAPABILITY={'abi':1,'component':'components.diagnostics','programme':'diagnostics-event-viewer',
            'package':PACKAGE,'module':'win95lx_optional.diagnostics','entry_point':'EventViewer'}
EPOCH=1797465600


def build(source_root,output,version=VERSION):
    if not isinstance(version,str) or re.fullmatch(r'[0-9][a-z0-9.+~]*',version) is None:
        raise ValueError('Invalid local component version.')
    source=Path(source_root)/'win95lx/apps/event_viewer.py'
    payload=source.read_bytes()
    tree=ast.parse(payload)
    if not any(isinstance(n,ast.ClassDef) and n.name=='EventViewer' for n in tree.body):
        raise ValueError('The reviewed EventViewer class is missing.')
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    stage=output/'stage';control=stage/'DEBIAN';control.mkdir(parents=True)
    (control/'control').write_text(f'''Package: {PACKAGE}
Version: {version}
Section: utils
Priority: optional
Architecture: all
Maintainer: Win95LX Local Development <local@localhost>
Depends: python3, python3-gi, python3-cairo
Description: Optional Win95LX diagnostic event viewer
 Requires the Win95LX core runtime and its read-only log interface.
 Removing this viewer does not remove event logging or stored event data.
''')
    module=stage/'usr/lib/python3/dist-packages/win95lx_optional'
    module.mkdir(parents=True)
    (module/'__init__.py').write_text('"""Optional Win95LX components; imported only after capability refresh."""\n')
    (module/'diagnostics.py').write_bytes(payload)
    manifest=stage/'usr/share/win95lx/components/diagnostics.json';manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps(CAPABILITY,sort_keys=True,indent=2)+'\n')
    notes=stage/'usr/share/doc'/PACKAGE/'README';notes.parent.mkdir(parents=True)
    notes.write_text('Local Win95LX component build. No Windows assets are included.\n'
                     'Core event collection, log-reader service, rotation and /var/log/win95lx\n'
                     'are not owned by this package and are preserved on removal.\n')
    for path in sorted(stage.rglob('*'),reverse=True):
        path.chmod(0o755 if path.is_dir() else 0o644);os.utime(path,(EPOCH,EPOCH))
    stage.chmod(0o755);os.utime(stage,(EPOCH,EPOCH))
    deb=output/f'{PACKAGE}_{version}_all.deb'
    env=os.environ.copy();env.update(SOURCE_DATE_EPOCH=str(EPOCH),LC_ALL='C')
    subprocess.run(['dpkg-deb','--root-owner-group','--build',str(stage),str(deb)],
                   check=True,capture_output=True,text=True,env=env)
    result={'package':PACKAGE,'version':version,'architecture':'all','capability':CAPABILITY,
            'source_sha256':hashlib.sha256(payload).hexdigest(),
            'deb_sha256':hashlib.sha256(deb.read_bytes()).hexdigest(),
            'path':str(deb),'host_install_performed':False,'maintainer_scripts':[],
            'core_logging_owned':False,'original_assets_included':False,
            'builder':subprocess.check_output(['dpkg-deb','--version'],text=True).splitlines()[0]}
    (output/'build.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root',type=Path,default=ROOT/'src')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--version',default=VERSION)
    args=p.parse_args()
    if not args.output.resolve().is_relative_to((ROOT/'private').resolve()):
        p.error('Keep optional package artifacts under private/.')
    print(json.dumps(build(args.source_root,args.output,args.version),indent=2))

if __name__=='__main__':main()

#!/usr/bin/env python3
"""Build the reproducible optional Calculator package; never installs."""
import argparse,ast,hashlib,json,os,re,subprocess
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'WIN95LX_PLAN.md').is_file())
PACKAGE='win95lx-calculator'
VERSION='2026.12.18.1'
CAPABILITY={'abi':1,'component':'components.calculator','programme':'accessories-calculator','package':PACKAGE,'module':'win95lx_optional.calculator','entry_point':'CalculatorAdapter'}
EPOCH=1797552000

def build(source_root,output,version=VERSION):
 if not isinstance(version,str)or re.fullmatch(r'[0-9][a-z0-9.+~]*',version)is None:raise ValueError('Invalid component version.')
 source=Path(source_root)/'win95lx/apps/calculator.py';payload=source.read_bytes();tree=ast.parse(payload)
 if not any(isinstance(n,ast.FunctionDef)and n.name=='build_window'for n in tree.body):raise ValueError('Reviewed Calculator factory missing.')
 payload+=b'\n\nclass CalculatorAdapter:\n    """Fixed optional factory returning the original Standard window."""\n    def __new__(cls):\n        return build_window()\n'
 output=Path(output);output.mkdir(parents=True,exist_ok=False);stage=output/'stage';control=stage/'DEBIAN';control.mkdir(parents=True)
 (control/'control').write_text(f'''Package: {PACKAGE}
Version: {version}
Section: utils
Priority: optional
Architecture: all
Maintainer: Win95LX Local Development <local@localhost>
Depends: python3, python3-gi, python3-cairo
Description: Optional Win95LX Standard Calculator
 Requires the reviewed Win95LX core runtime and its original private assets.
 Scientific mode remains unavailable. Removal preserves core data and logging.
''')
 module=stage/'usr/lib/python3/dist-packages/win95lx_optional/calculator.py';module.parent.mkdir(parents=True);module.write_bytes(payload)
 # Do not co-own diagnostics' __init__.py; Python supports namespace packages.
 manifest=stage/'usr/share/win95lx/components/calculator.json';manifest.parent.mkdir(parents=True);manifest.write_text(json.dumps(CAPABILITY,sort_keys=True,indent=2)+'\n')
 for p in sorted(stage.rglob('*'),reverse=True):p.chmod(0o755 if p.is_dir()else 0o644);os.utime(p,(EPOCH,EPOCH))
 stage.chmod(0o755);os.utime(stage,(EPOCH,EPOCH));deb=output/f'{PACKAGE}_{version}_all.deb';env=dict(os.environ,SOURCE_DATE_EPOCH=str(EPOCH),LC_ALL='C')
 subprocess.run(['dpkg-deb','--root-owner-group','--build',str(stage),str(deb)],check=True,capture_output=True,text=True,env=env)
 result={'package':PACKAGE,'version':version,'architecture':'all','capability':CAPABILITY,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'module_sha256':hashlib.sha256(payload).hexdigest(),'deb_sha256':hashlib.sha256(deb.read_bytes()).hexdigest(),'path':str(deb.resolve()),'host_install_performed':False,'maintainer_scripts':[],'original_assets_included':False,'builder':subprocess.check_output(['dpkg-deb','--version'],text=True).splitlines()[0]}
 (output/'build.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert a.output.resolve().is_relative_to(ROOT/'private');print(json.dumps(build(a.source_root,a.output),indent=2))

#!/usr/bin/env python3
"""Read-only SSH inventory; never imports guest Mouse or changes its X session."""
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FILES=('apps/mouse.py','control_panel/mouse_preferences.py','apps/dialogs.py','apps/property_sheet.py','shell/command_button.py','shell/widgets.py','assets/cursors.py')
REMOTE=r'''
import ctypes.util,hashlib,json,os,subprocess
from pathlib import Path
root=Path('/opt/win95lx/current').resolve()
if subprocess.check_output(['hostname'],text=True).strip()!='win95lx-dev':raise RuntimeError('Unexpected guest')
files=FILES
result={'release':str(root),'source':{},'assets':{},'libraries':{n:ctypes.util.find_library(n)for n in ('X11','Xcursor')},'packages':{},'scope':'read-only files and package inventory; no application imports, session calls or preference reads'}
for name in files:
 p=root/'src/win95lx'/name;result['source'][name]=hashlib.sha256(p.read_bytes()).hexdigest()if p.is_file()else None
for p in (root/'assets').rglob('*'):
 if p.is_file() and (p.name.startswith(('mouse-','pointer','cursor','font','ms-sans-serif')) or p.suffix.lower()in('.cur','.ani')):result['assets'][str(p.relative_to(root/'assets'))]=hashlib.sha256(p.read_bytes()).hexdigest()
for package in ('python3-gi','python3-gi-cairo','python3-cairo','gir1.2-gtk-3.0','libx11-6','libxcursor1','fontconfig'):
 p=subprocess.run(['dpkg-query','-W','-f=${binary:Package} ${Status} ${Version}\n',package],text=True,capture_output=True);result['packages'][package]=p.stdout.strip()if p.returncode==0 else None
print(json.dumps(result))
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():p.error('Refusing to overwrite evidence')
 command=['ssh','-i',str(ROOT/'private/run/guest_ed25519'),'-o','IdentitiesOnly=yes','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile='+str(ROOT/'private/run/installed_known_hosts'),'-p','22295','developer@127.0.0.1','python3 -']
 probe='FILES='+repr(FILES)+'\n'+REMOTE
 completed=subprocess.run(command,input=probe,text=True,capture_output=True,timeout=30,check=True);result=json.loads(completed.stdout)
 result['local_source']={name:hashlib.sha256((ROOT/'src/win95lx'/name).read_bytes()).hexdigest()for name in FILES}
 result['different_source']=[name for name in FILES if result['source'][name]!=result['local_source'][name]]
 result['local_asset_differences']=[name for name,digest in result['assets'].items()if (ROOT/'private/shell-assets'/name).is_file()and hashlib.sha256((ROOT/'private/shell-assets'/name).read_bytes()).hexdigest()!=digest]
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'release':result['release'],'different_source':result['different_source'],'asset_count':len(result['assets']),'local_asset_differences':result['local_asset_differences']}))
if __name__=='__main__':main()

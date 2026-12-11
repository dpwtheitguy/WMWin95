#!/usr/bin/env python3
"""Stage original setup artwork privately; never redistribute source media."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from resources import extract
from win95lx.assets.bitmap import icon_dib
from pixels import write

def stage(output):
 source=ROOT/'private/cabsets/windows95/setupx.dll'
 rows=[r for r in extract(source.read_bytes())if r[0]==3 and r[1]==9]
 if len(rows)!=1:raise ValueError('Expected the reviewed setup icon resource.')
 data=rows[0][3];w,h,p=icon_dib(data)
 if (w,h)!=(32,32):raise ValueError('Unexpected setup icon dimensions.')
 output.mkdir(parents=True,exist_ok=True);write(output/'setup-package-32.png',w,h,p)
 write(output/'setup-package-16.png',16,16,[p[(y*2)*32+x*2]for y in range(16)for x in range(16)])
 record={'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'resource_type':'ICON','resource_id':9,'resource_sha256':hashlib.sha256(data).hexdigest(),'output':'setup-package-32.png','size':[32,32],'review':'Computer/software box/floppies; matched user reference visually.'}
 (output/'setup-package-provenance.json').write_text(json.dumps(record,indent=2)+'\n')
 small={**record,'output':'setup-package-16.png','size':[16,16],'conversion':'nearest-neighbor2:1 from original32px resource; not independently native16px artwork'}
 return [record,small]
if __name__=='__main__':print(json.dumps(stage(ROOT/'private/shell-assets')))

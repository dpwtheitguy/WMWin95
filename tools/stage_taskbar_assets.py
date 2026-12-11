#!/usr/bin/env python3
"""Private native Taskbar Options preview assets; whole-sheet parity pending."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools')]
from pixels import read,write

def stage(output):
 output.mkdir(parents=True,exist_ok=True);records=[]
 for profile in ('classic','ie4'):
  source=ROOT/f'private/setup-wizard-qa/{profile}-taskbar-interior.png';w,h,p=read(source);x,y,sw,sh=63,242,276,132
  dest=f'taskbar-preview-{profile}.png';write(output/dest,sw,sh,[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)])
  records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':dest,'rectangle':[x,y,sw,sh],'profile':profile,'scope':'Preview only; frame and controls require separate comparisons.'})
 source=ROOT/'private/setup-wizard-qa/classic-taskbar-before.png';w,h,p=read(source);x,y,sw,sh=11,218,324,310
 write(output/'taskbar-programs-body.png',sw,sh,[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)])
 records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':'taskbar-programs-body.png','rectangle':[x,y,sw,sh],'profile':'classic','scope':'Classic static group artwork; no IE4/full-sheet acceptance inheritance.'})
 (output/'taskbar-preview-provenance.json').write_text(json.dumps(records,indent=2)+'\n');return records
if __name__=='__main__':print(json.dumps(stage(ROOT/'private/shell-assets')))

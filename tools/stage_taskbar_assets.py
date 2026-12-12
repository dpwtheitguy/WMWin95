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
 for page in ('options','programs'):
  source=ROOT/f'private/taskbar-fidelity-20261211/ie4/synced-{page}-normal/window.png'
  w,h,p=read(source);dest=f'taskbar-{page}-frame.png';write(output/dest,w,h,p)
  records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':dest,'rectangle':[0,0,w,h],'profile':'osr2.5-ie4','scope':'Static sheet artwork; dynamic controls cleared and repainted, interaction accepted separately.'})
 # Native tab strips contain only fixed labels, edges and tab focus states.
 # Page controls remain live; no checkbox or button focus is baked into them.
 for tab,page in enumerate(('options','programs')):
  for state in ('normal','focus'):
   source=ROOT/f'private/taskbar-fidelity-20261211/ie4/synced-{page}-{state}/window.png'
   w,h,p=read(source);x,y,sw,sh=9,27,326,26
   dest=f'taskbar-tabs-ie4-{tab}-{state}.png'
   write(output/dest,sw,sh,[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)])
   records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':dest,'rectangle':[x,y,sw,sh],'profile':'osr2.5-ie4','scope':'Native selected/unselected tabs and keyboard focus; no page-control acceptance.'})
 source=ROOT/'private/taskbar-fidelity-20261211/ie4-small-start-confirmed.png'
 w,h,p=read(source);x,y,sw,sh=36,242,276,132
 write(output/'taskbar-preview-ie4-small.png',sw,sh,[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)])
 records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output':'taskbar-preview-ie4-small.png','rectangle':[x,y,sw,sh],'profile':'osr2.5-ie4','scope':'Native small-menu preview; clock/auto-hide combinations separately pending.'})
 # Resolve transparency from independent normal/selected compact menu captures.
 source=ROOT/'private/taskbar-fidelity-20261211/ie4-small-start-confirmed.png'
 width,height,normal=read(source)
 for row in range(9):
  selected_path=ROOT/f'private/taskbar-fidelity-20261211/ie4-small-selected/row-{row}.png'
  sw,sh,selected=read(selected_path);x,y=10,386+row*20+(8 if row>=7 else 0)
  if selected[(y+8)*sw+5][:3]!=(0,0,128):raise ValueError(f'Wrong selected compact menu row: {row}')
  pixels=[]
  for dy in range(16):
   for dx in range(16):
    before=normal[(y+dy)*width+x+dx];after=selected[(y+dy)*sw+x+dx]
    if before!=after:
     if before[:3]!=(192,192,192) or after[:3]!=(0,0,128):raise ValueError('Unexpected compact icon state change')
     before=(0,0,0,0)
    pixels.append(before)
  dest=f'start-small-{row}.png';write(output/dest,16,16,pixels)
  records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'selected_source':str(selected_path.relative_to(ROOT)),'selected_sha256':hashlib.sha256(selected_path.read_bytes()).hexdigest(),'output':dest,'rectangle':[x,y,16,16],'profile':'osr2.5-ie4','scope':'Native compact root-menu icon and transparency only.'})
 (output/'taskbar-preview-provenance.json').write_text(json.dumps(records,indent=2)+'\n');return records
if __name__=='__main__':print(json.dumps(stage(ROOT/'private/shell-assets')))

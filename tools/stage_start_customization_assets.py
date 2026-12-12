#!/usr/bin/env python3
"""Stage private authorized native Start-menu workflow frames and provenance."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from pixels import read,write

def stage(output):
 output.mkdir(parents=True,exist_ok=True);records=[]
 for state,filename,rect in [('command','native-create-shortcut-open.png',(30,235,442,323)),('folder','native-shortcut-folder.png',(30,235,442,323)),('name','native-shortcut-title.png',(30,235,442,323)),('remove','native-shortcut-remove.png',(35,218,324,350))]:
  source=ROOT/'private/taskbar-followup-20261211'/filename;w,h,p=read(source);x,y,sw,sh=rect;dest=f'start-customization-{state}.png'
  if x+sw>w or y+sh>h:raise ValueError('Native crop exceeds source')
  write(output/dest,sw,sh,[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)])
  records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rectangle':rect,'output':dest,'profile':'OSR2.5 IE4','scope':'Native static layout/artwork; live fields, tree and commands overpainted. Classic/Plus workflow not yet tested.'})
 source=ROOT/'private/taskbar-followup-20261211/native-shortcut-folder.png';w,h,p=read(source)
 for key,rect in [('desktop',(185,290,16,16)),('start-root',(185,306,16,16)),('programs',(205,322,16,16)),('folder',(225,338,16,16))]:
  x,y,sw,sh=rect;x-=1;sw+=1;rect=(x,y,sw,sh);dest=f'start-customization-icon-{key}.png';pixels=[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)];write(output/dest,sw,sh,pixels)
  records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rectangle':rect,'output':dest,'profile':'OSR2.5 IE4','scope':'Native16px tree item icon on white TreeView background.'})
 source=ROOT/'private/taskbar-followup-20261211/native-shortcut-remove.png';w,h,p=read(source);x,y,sw,sh=93,326,18,16;dest='start-customization-icon-remove-folder.png'
 write(output/dest,sw,sh,[p[(y+dy)*w+x+dx]for dy in range(sh)for dx in range(sw)])
 records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rectangle':[x,y,sw,sh],'output':dest,'profile':'OSR2.5 IE4','scope':'Native Remove tree folder glyph with18px shadow footprint.'})
 (output/'start-customization-provenance.json').write_text(json.dumps(records,indent=2)+'\n')
 return records
if __name__=='__main__':stage(ROOT/'private/shell-assets')

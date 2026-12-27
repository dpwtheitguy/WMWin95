"""Stage original16px Display art rather than resizing its32px variant."""
import hashlib
from pathlib import Path
from resources import extract
from pixels import write
from win95lx.assets.bitmap import word,icon_dib

def stage(output,source):
    source=Path(source);raw=source.read_bytes();resources=list(extract(raw))
    group=next(data for kind,ident,lang,data,fmt in resources if kind==14 and ident==100)
    entries=[group[6+i*14:20+i*14]for i in range(word(group,4))]
    entry=next(e for e in entries if e[:2]==bytes((16,16))and word(e,6)==4)
    ident=word(entry,12);dib=next(data for kind,key,lang,data,fmt in resources if kind==3 and key==ident);w,h,pixels=icon_dib(dib)
    if(w,h)!=(16,16):raise ValueError('Original Display resource dimensions disagree.')
    output=Path(output);output.mkdir(parents=True,exist_ok=True);dest='cpl-display-16.png';write(output/dest,w,h,pixels)
    return dict(source=str(source),source_sha256=hashlib.sha256(raw).hexdigest(),type='GROUP_ICON',id=100,image_id=ident,dimensions=[16,16],output=dest,sha256=hashlib.sha256((output/dest).read_bytes()).hexdigest())

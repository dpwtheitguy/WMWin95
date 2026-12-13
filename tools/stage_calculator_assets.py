#!/usr/bin/env python3
"""Prepare the original System keypad font, preserving all reusable glyphs."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'src')]
from resources import extract
from win95lx.assets.bitmap import BitmapFont


def stage(output):
    output=Path(output)
    if not output.resolve().is_relative_to((ROOT/'private').resolve()):
        raise ValueError('Original fonts must remain inside private/')
    source=ROOT/'private/cabsets/windows95/vgasys.fon';data=source.read_bytes()
    fonts=[raw for kind,ident,lang,raw,fmt in extract(data) if kind==8 and ident==31]
    if len(fonts)!=1:raise ValueError('Original System FONT31 missing or ambiguous')
    raw=fonts[0];font=BitmapFont(raw)
    if (font.face,font.points,font.height,font.ascent)!=('System',10,16,13):
        raise ValueError('Original System font metrics changed')
    output.mkdir(parents=True,exist_ok=True);name='calculator-system-10.fnt'
    (output/name).write_bytes(raw)
    records=[{'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(data).hexdigest(),
        'type':'FONT','resource_id':31,'output':name,'sha256':hashlib.sha256(raw).hexdigest(),
        'face':font.face,'points':font.points,'height':font.height,'ascent':font.ascent,
        'scope':'Original System glyphs used by native Calculator keypad; no substitution or raster rescaling'}]
    (output/'calculator-art-provenance.json').write_text(json.dumps(records,indent=2)+'\n')
    return records


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'private/shell-assets')
    stage(p.parse_args().output)

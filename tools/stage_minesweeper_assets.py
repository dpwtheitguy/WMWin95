#!/usr/bin/env python3
"""Stage original Win95 WINMINE color/mono sprite strips without resampling."""
import hashlib
import json
import struct
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from resources import extract
from pixels import write

SPRITES={410:('cells-color',16,16),411:('cells-mono',16,16),
         420:('digits-color',13,23),421:('digits-mono',13,23),
         430:('faces-color',24,24),431:('faces-mono',24,24)}


def decode_dib(data):
    if len(data)<40:raise ValueError('Truncated bitmap header')
    header,width,height,planes,bits,compression=struct.unpack_from('<IiiHHI',data)
    if header!=40 or width<1 or height<1 or max(width,height)>4096 or planes!=1 or bits not in (1,4) or compression:
        raise ValueError('Unsupported original sprite DIB')
    colors=struct.unpack_from('<I',data,32)[0] or (1<<bits)
    if not 1<=colors<=1<<bits:raise ValueError('Invalid palette size')
    start=40+4*colors;stride=((width*bits+31)//32)*4
    if start+height*stride>len(data):raise ValueError('Truncated bitmap pixels')
    palette=[tuple(data[40+4*i+j]for j in(2,1,0))+(255,)for i in range(colors)]
    pixels=[]
    for y in range(height):
        offset=start+(height-1-y)*stride
        for x in range(width):
            value=data[offset+x*bits//8]>>(8-bits-x*bits%8)&((1<<bits)-1)
            if value>=colors:raise ValueError('Pixel outside palette')
            pixels.append(palette[value])
    return width,height,pixels


def stage(output):
    output=Path(output)
    if not output.resolve().is_relative_to((ROOT/'private').resolve()):
        raise ValueError('Original sprite artwork must remain inside private/')
    output.mkdir(parents=True,exist_ok=True)
    source=ROOT/'private/cabsets/windows95/winmine.exe';data=source.read_bytes();records=[]
    for kind,ident,language,raw,fmt in extract(data):
        if kind!=2 or ident not in SPRITES:continue
        name,sw,sh=SPRITES[ident];width,height,pixels=decode_dib(raw)
        if width!=sw or height%sh:raise ValueError('Original sprite strip geometry changed')
        filename=f'winmine-{name}.png';write(output/filename,width,height,pixels)
        records.append({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(data).hexdigest(),
            'type':'BITMAP','resource_id':ident,'resource_sha256':hashlib.sha256(raw).hexdigest(),
            'output':filename,'sha256':hashlib.sha256((output/filename).read_bytes()).hexdigest(),
            'dimensions':[width,height],'sprite_size':[sw,sh],'count':height//sh,
            'ordering':'top-to-bottom original resource order, no scaling or recoloring'})
    if len(records)!=6:raise ValueError('Incomplete original sprite resource set')
    (output/'winmine-art-provenance.json').write_text(json.dumps(records,indent=2)+'\n')
    return records


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'private/shell-assets')
    stage(p.parse_args().output)

#!/usr/bin/env python3
"""Native framebuffer gate for icon ROP planes and complete themed caption bands."""
import argparse,hashlib,json,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in('source','assets','reference-root','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--references',type=Path,default=ROOT/'config/icon-stretch-reference.json');a=parser.parse_args()
    for name in('source','assets','reference_root','output'):setattr(a,name,getattr(a,name).resolve())
    if a.output.exists()or not any(a.output.is_relative_to(p/'private')for p in(ROOT,a.reference_root)):parser.error('Use a new private output directory.')
    a.output.mkdir(parents=True);sys.dont_write_bytecode=True;sys.pycache_prefix=str(a.output.with_name('absent-'+uuid.uuid4().hex));sys.path[:0]=[str(a.source),str(ROOT/'tools')]
    from candidate_scope import inventory
    from pixels import read,write
    from icon_stretch_cases import verified,source,palette,metadata,setup_appearance,caption,bitmap24
    from win95lx.assets import icon_stretch
    assert Path(icon_stretch.__file__).resolve().is_relative_to(a.source)
    before=inventory(a.source);inputs={};config=json.loads(a.references.read_text());rows=[]
    if config.get('schema')!=1 or not config.get('grids')or not config.get('captions')or not config.get('patterns'):raise ValueError('A nonempty native icon/caption manifest is required.')
    for record in config['assets']:verified(a.assets,record,inputs)
    for record in config['evidence']:verified(a.reference_root,record,inputs)
    for case in config['grids']:
        metadata(case,a.reference_root,inputs);prepared=source(case,a.reference_root,inputs);colors=palette(case,a.reference_root,inputs)
        verified(a.reference_root,case['reference'],inputs);rw,rh,rp=read(a.reference_root/case['reference']['path'])
        if len(config['grid_rects'])!=20 or len(config['background_indices'])!=20:raise ValueError('Missing native grid cases.')
        for number,(rect,bg)in enumerate(zip(config['grid_rects'],config['background_indices'])):
            x,y,w,h=rect
            if(w,h)!=(20,20):raise ValueError('Changed native icon dimensions.')
            rgb=prepared.rgb(bg,colors);actual=[tuple(rgb[n:n+3])+(255,)for n in range(0,len(rgb),3)];count=sum(actual[j*w+i]!=rp[(y+j)*rw+x+i]for j in range(h)for i in range(w))
            write(a.output/(case['name']+'-%02d.png'%number),w,h,actual);rows.append({'case':case['name'],'background_index':bg,'rect':rect,'different_pixels':count})
    for case in config['patterns']:
        expected={f'{mode}{axis}{bit}{sz}'for mode in 'CM'for axis in 'XY'for bit in range(4)for sz in range(2)}
        if set(case['planes'])!=expected:raise ValueError('Missing synthetic plane cases.')
        for name,record in case['planes'].items():
            mode,axis,bit,sz=name[0],name[1],int(name[2]),int(name[3]);size=20 if sz else 16
            pixels=[]
            for y in range(16):
                for x in range(16):
                    set_bit=((y if axis=='Y'else x)>>bit)&1
                    color=(255,255,255)if mode=='C'and set_bit else(0,0,0)
                    alpha=0 if mode=='M'and set_bit else 255
                    pixels.append((*color,alpha))
            prepared=icon_stretch.prepare(pixels,size=size);colors=[(0,0,0)]*256;colors[255]=(255,255,255)
            actual=prepared.rgb(255,colors);expected=bitmap24(verified(a.reference_root,record,inputs),size)
            if set(expected)-{(0,0,0),(255,255,255)}:raise ValueError('Synthetic plane unexpectedly depends on color conversion.')
            count=sum(tuple(actual[n*3:n*3+3])!=rgb for n,rgb in enumerate(expected))
            rows.append({'case':case['name']+'-'+name,'rect':[0,0,size,size],'different_pixels':count})
    first=metadata(config['captions'][0],a.reference_root,inputs);font,glyphs=setup_appearance(first,a.assets)
    for case in config['captions']:
        meta=metadata(case,a.reference_root,inputs)
        if(meta['colors'],meta['ncm_hex'])!=(first['colors'],first['ncm_hex']):raise ValueError('A different caption appearance needs explicit setup.')
        actual=caption(case,a.reference_root,inputs,font,glyphs);path=a.output/(case['name']+'.png');actual.write_to_png(str(path));verified(a.reference_root,case['reference'],inputs);rw,rh,rp=read(a.reference_root/case['reference']['path']);aw,ah,ap=read(path);x,y,w,h=case['rect'];count=sum(rp[(y+j)*rw+x+i]!=ap[(y+j)*aw+x+i]for j in range(h)for i in range(w));rows.append({'case':case['name'],'rect':case['rect'],'different_pixels':count})
    assert before==inventory(a.source)and not Path(sys.pycache_prefix).exists()
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in inputs.items())
    if len(rows)!=config['expected_regions']:raise ValueError('Incomplete native icon region matrix.')
    passed=not any(r['different_pixels']for r in rows);report={'passed':passed,'regions':rows,'inputs':inputs,'source_inventory_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),'scope':config['scope']}
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'regions':len(rows),'passing':sum(r['different_pixels']==0 for r in rows),'scope':config['scope']}));return 0 if passed else 1

if __name__=='__main__':raise SystemExit(main())

"""Stage original Fonts folder/preview frames and font-type icons privately."""
import hashlib
from pathlib import Path
from resources import extract
from pixels import read,write
from win95lx.assets.bitmap import icon_dib,word
ROOT=Path(__file__).resolve().parents[1]
def stage(output):
    output.mkdir(parents=True,exist_ok=True);rows=[];base=ROOT/'private/screenshots/fonts-20261126'
    for source_name,dest,rect,clear in (
        ('classic-fonts-default.png','fonts-folder-frame.png',(66,66,600,411),(6,44,588,342)),
        ('classic-font-preview-attempt2.png','fonts-preview-frame.png',(215,79,371,414),(6,62,342,345)),
    ):
        source=base/source_name;sw,sh,pixels=read(source);x,y,w,h=rect
        if x+w>sw or y+h>sh:raise ValueError('Font reference crop exceeds the framebuffer.')
        image=[pixels[(y+yy)*sw+x+xx] for yy in range(h) for xx in range(w)]
        cx,cy,cw,ch=clear
        for yy in range(cy,cy+ch):image[yy*w+cx:yy*w+cx+cw]=[(255,255,255,255)]*cw
        if dest=='fonts-folder-frame.png':
            for yy in range(393,406):image[yy*w+6:yy*w+580]=[(192,192,192,255)]*574
        write(output/dest,w,h,image)
        rows.append({'source':str(source.relative_to(ROOT)),'type':'SCREEN_CAPTURE_CONTROL','profile':'classic','rectangle':list(rect),'dynamic_content_removed':[list(clear)]+([[6,393,574,13]] if dest=='fonts-folder-frame.png' else []),'output':dest,'reference_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
    source=ROOT/'private/cabsets/windows95/fontext.dll';resources=list(extract(source.read_bytes()))
    for ident,name in ((1,'folder'),(2,'truetype'),(3,'bitmap'),(4,'opentype')):
        group=next(data for kind,key,lang,data,fmt in resources if kind==14 and key==ident)
        entries=[group[6+i*14:20+i*14] for i in range(word(group,4))]
        for size in (16,32):
            entry=next(e for e in entries if e[:2]==bytes((size,size)));image_id=word(entry,12)
            raw=next(data for kind,key,lang,data,fmt in resources if kind==3 and key==image_id)
            w,h,pixels=icon_dib(raw);filename=f'fonts-{name}-{size}.png';write(output/filename,w,h,pixels)
            rows.append({'source':'fontext.dll','type':'GROUP_ICON','id':ident,'image_id':image_id,'output':filename,'dimensions':[w,h],'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
    for original,name in (('times.ttf','fonts-preview-serif.ttf'),('arial.ttf','fonts-source-arial.ttf'),('arialbd.ttf','fonts-source-arial-bold.ttf')):
        source=ROOT/'private/cabsets/windows95'/original;dest=output/name;dest.write_bytes(source.read_bytes())
        rows.append({'source':original,'type':'FONT','output':dest.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
    return rows+stage_add_fonts(output)


def stage_add_fonts(output):
    """Only add 16px originals. Color-key masks come from paired states."""
    import json
    sprites=[];cells=[];inputs=set()
    def sha(data):return hashlib.sha256(data).hexdigest()
    def icon(name,file,ident):
        data=(ROOT/'private/cabsets/windows95'/file).read_bytes()
        raw=next(data for kind,key,_,data,_ in extract(data) if (kind,key)==(3,ident))
        w,h,pixels=icon_dib(raw)
        if (w,h)!=(16,16):raise ValueError('Unexpected Add Fonts icon dimensions')
        cells.append(dict(name=name,source=file,sha=sha(data),resource=[3,ident],resource_sha=sha(raw),mask='AND plane',depth=4))
        sprites.append(pixels)
    def crop(src):
        file,x,y=src;path=ROOT/'private/fonts-add-20261218/native'/(file+'.png')
        inputs.add(str(path.relative_to(ROOT)))
        meta=json.loads(path.with_suffix('.json').read_text())
        ox,oy,w,h=meta['rect'];width,height,pixels=read(path)
        if (ox,oy,w,h,width,height,meta['dpi'],meta['bpp'])!=(80,103,402,314,800,600,96,8):
            raise ValueError('The Add Fonts reference configuration changed.')
        patch=[pixels[(oy+y+row)*width+ox+x+col][:3] for row in range(16) for col in range(16)]
        return patch,dict(frame=file,sha=sha(path.read_bytes()),rect=[x,y,16,16],state=meta['name'],dpi=meta['dpi'],depth=meta['bpp'])
    def pair(name,normal,selected):
        n,a=crop(normal);s,b=crop(selected)
        mask={(bytes(x).hex(),bytes(y).hex()) for x,y in zip(n,s) if x!=y}
        if not mask or not mask<={('ffffff','000080'),('ffffff','ffff00'),('ffffff','000000'),('808080','c0c0c0')}:
            raise ValueError('Unexpected Add Fonts paired pixels')
        pixels=[x+(255,) if x==y or x==(128,128,128) else (0,0,0,0) for x,y in zip(n,s)]
        cells.append(dict(name=name,normal=a,selected=b,mask='white pixels proven by differing selected background, retaining 5 CD gray focus-inversion pixels',pairs=sorted(mask)))
        sprites.append(pixels)
    icon('caption','user.exe',5);icon('open','shell32.dll',15)
    empty='classic-a1/s';populated='selected/classic-a1/s';hover='hover/classic-a1/s'
    pair('current',(empty+'00',22,217),(empty+'09',22,217))
    pair('closed',(empty+'00',26,233),(empty+'10',26,233))
    pair('fixed',(empty+'00',168,201),(empty+'12',168,201))
    pair('floppy',(populated+'04',166,221),(populated+'05',168,201))
    pair('cd',(hover+'01',166,253),(hover+'03',166,253))
    dest=output/'fonts-add-icons.png'
    write(dest,16*len(sprites),16,[sprite[y*16+x] for y in range(16) for sprite in sprites for x in range(16)])
    digest=sha(dest.read_bytes())
    if digest!='47cdea08ab5b29f9375aec879e32c35bddc5a92747ff50af4a61139a2211d99a':
        raise ValueError('Add Fonts icon strip differs from the measured original states.')
    metadata=dest.with_suffix('.json')
    metadata.write_text(json.dumps(dict(file=dest.name,sha=digest,cells=cells),indent=2)+'\n')
    return [dict(output=dest.name,type='ICON_ATLAS',source='user.exe, shell32.dll and paired Add Fonts captures',profile='classic',dimensions=[112,16],source_sha256=digest,provenance=metadata.name),
            dict(output=metadata.name,type='ICON_ATLAS_PROVENANCE',source=sorted(inputs),source_sha256=sha(metadata.read_bytes()))]

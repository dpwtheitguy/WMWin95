#!/usr/bin/env python3
"""Qualify original control fonts and stage one extended private atlas.

No VM execution or package installation. Original glyphs and captured images
remain private. Existing catalog entries are preserved, including unqualified
legacy entries. Native control ownership and live Themes Apply are separate.
"""
import argparse,hashlib,json,shutil,sys,tempfile,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from win95lx.assets.gdi_font import GDIAtlasFont
from win95lx.control_panel.theme_appearance import FONT_DEFAULT,_logfont
from pixels import read
from candidate_scope import inventory


def digest(raw):return hashlib.sha256(raw).hexdigest()


def placement_vector(modes,labels):
    if [m['bpp']for m in modes]!=[1,32]:raise ValueError('Both native DIB contexts are required.')
    vectors=[]
    for mode in modes:
        table={}
        if len(mode['strings'])!=32:raise ValueError('Incomplete native placement evidence.')
        for index,(item,label)in enumerate(zip(mode['strings'],labels)):
            if (item['index']!=index or item['glyphs']!=len(label) or len(item['dx'])!=len(label)
                    or not item['gcp'] or item['extent'][0]!=sum(item['dx'])):
                raise ValueError('Invalid native string placement.')
            for char,width in zip(label,item['dx']):
                if type(width)is not int or not 0<=width<=128:raise ValueError('Invalid native advance.')
                if char in table and table[char]!=width:raise ValueError('Context-dependent native advances.')
                table[char]=width
        if set(table)!=set(map(chr,range(32,127))):raise ValueError('Incomplete native ASCII coverage.')
        vectors.append([table[chr(code)]for code in range(32,127)])
    if vectors[0]!=vectors[1]:raise ValueError('Native device contexts disagree.')
    return vectors[0]


def compose(font,label,width,height,origin):
    result=bytearray(width*height);x,y=origin
    for char in label:
        advance,points=font.glyph(char)
        for dx,dy in points:
            xx,yy=x+dx,y+dy
            if 0<=xx<width and 0<=yy<height:result[yy*width+xx]=1
        x+=advance
    return result


def qualification_shape(config):
    if config.get('kind')not in(None,'explorer-italic-header'):raise ValueError('Unknown control-font qualification kind.')
    italic=config.get('kind')=='explorer-italic-header'
    count=1 if italic else 12
    profiles=['plus'] if italic else ['classic','ie4','plus']
    if (config.get('schema')!=1 or len(config['fonts'])!=count or len(config['labels'])!=32
            or [p['name']for p in config['profiles']]!=profiles):
        raise ValueError('Incomplete control-font manifest.')
    if italic and dict(FONT_DEFAULT,**config['fonts'][0]['font'])!=dict(
            FONT_DEFAULT,family='News Gothic MT',height=-16,italic=True):
        raise ValueError('Unexpected italic header identity.')
    return count,italic


def qualify(config,reference_root):
    count,italic=qualification_shape(config)
    labels=config['labels'];report=[];new=[];inputs={};canonical_ms=None
    for profile in config['profiles']:
        folder=reference_root/profile['folder'];folder=folder.resolve()
        if not folder.is_relative_to(reference_root):raise ValueError('Invalid capture folder.')
        raw={}
        for name,expected in profile['files'].items():
            path=folder/name
            if Path(name).name!=name or path.is_symlink():raise ValueError('Invalid native input.')
            if path.stat().st_size>2*1024*1024:raise ValueError('Oversized native reference input.')
            with path.open('rb')as stream:data=stream.read(2*1024*1024+1)
            if len(data)>2*1024*1024:raise ValueError('Oversized native reference input.')
            if digest(data)!=expected:raise ValueError('Changed native input: '+str(path))
            inputs[str(path)]=expected;raw[name]=data
        load=lambda name:json.loads(raw[name])
        meta=load('before.json');receipt=load('receipt.json');restore=load('restore-diff.json')
        versions={v['name']:v for v in meta['versions']}
        if (receipt['source']!=digest(raw['probe.c']) or receipt['binary']!=digest(raw['APPR.EXE'])
                or receipt['states']['BEFORE']['meta_sha256']!=digest(raw['before.json'])
                or receipt['states']['SCREEN']['meta_sha256']!=digest(raw['screen.json'])
                or receipt['states']['SCREEN']['png_sha256']!=digest(raw['state-screen.png'])):
            raise ValueError('Native font capture identity differs.')
        if ((meta['dpi'],meta['bpp'],meta['lcid'],meta['os'],meta['font_count'],meta['label_count'])
                !=(96,8,1033,[4,0,1111],count,32) or not meta['no_setting_writes']
                or any(not versions[n]['available']or versions[n]['file_version']!=[4,0,0,950]
                       for n in ('GDI32.DLL','USER32.DLL'))
                or not receipt['done']['complete'] or set(receipt['states'])!={'BEFORE','SCREEN'}
                or not restore['loaded'] or not restore['dimensions_match'] or restore['different_pixels']
                or not restore['media_equal'] or not load('final-status.json')['running']):
            raise ValueError('Unqualified native environment or incomplete restoration.')
        if profile['accepted']!=(list(range(count))if profile['name']=='plus'else[11]):
            raise ValueError('Native profile coverage must remain explicit.')
        for name,expected in load('exports.json').items():
            if digest(raw[name])!=expected:raise ValueError('Native export receipt differs.')
        positions=load('POSITION.JSN')['fonts'];whole=load('FONT.JSN');mask=raw['FONT.BIN'];scene=load('screen.json')
        if (len(positions)!=count or len(whole['fonts'])!=count or len(mask)!=count*32*2400
                or len(scene['regions'])!=count*3 or whole['width']!=400 or whole['height']!=48
                or whole['mask_bytes_per_string']!=2400):raise ValueError('Incomplete native raster evidence.')
        sw,sh,pixels=read(folder/'state-screen.png')
        if (sw,sh)!=(800,600)or scene['window']!=[8,32,780,480]:raise ValueError('Changed native screen bounds.')
        for index in profile['accepted']:
            if positions[index]['index']!=index:raise ValueError('Native font identity changed.')
            advances=placement_vector(positions[index]['modes'],labels)
            data=raw['F%03d.BIN'%index];font=GDIAtlasFont(data,advances=advances)
            if not font.glyph('M')[1]or font.width('Address')<10:raise ValueError('Empty native font raster.')
            requested=dict(FONT_DEFAULT,**config['fonts'][index]['font'])
            if _logfont(font.logfont,0)!=requested or font.face.casefold()!=requested['family'].casefold():
                raise ValueError('Substituted or misallocated original font.')
            metadata=whole['fonts'][index]
            if (metadata['tag']!=str(index) or metadata['face'].casefold()!=font.face.casefold()
                    or metadata['height']!=font.height or len(metadata['strings'])!=32):
                raise ValueError('Whole-label font identity changed.')
            differences=[]
            for j,label in enumerate(labels):
                item=metadata['strings'][j]
                if item['label']!=label or item['extent']!=[font.width(label),font.height]:
                    raise ValueError('Native string extent differs.')
                expected=compose(font,label,400,48,(16,8));native=mask[(index*32+j)*2400:(index*32+j+1)*2400]
                diff=sum(expected[y*400+x]!=bool(native[y*50+x//8]&(128>>(x%8)))for y in range(48)for x in range(400))
                differences.append(diff)
            selected=[r for r in scene['regions']if r['font']==index]
            if [r['label']for r in selected]!=[12,9,22]:raise ValueError('Missing native framebuffer labels.')
            for r in selected:
                x,y,w,h=r['rect']
                if r['origin']!=[4,4]or(w,h)!=(252,28)or not(0<=x<=sw-w and 0<=y<=sh-h):
                    raise ValueError('Invalid native framebuffer region.')
                expected=compose(font,labels[r['label']],w,h,(4,4))
                differences.append(sum(tuple(pixels[(y+j)*sw+x+k][:3])!=((0,0,0)if expected[j*w+k]else(255,255,255))for j in range(h)for k in range(w)))
            if any(differences):raise ValueError('Native whole-label/framebuffer raster differs.')
            if index==11:
                glyphs=[font.glyph(chr(c))for c in range(32,127)]
                if canonical_ms is not None and glyphs!=canonical_ms:raise ValueError('MS Sans Serif profiles disagree.')
                canonical_ms=glyphs
            report.append({'profile':profile['name'],'font':requested,'labels_exact':32,'framebuffer_regions_exact':3,'different_pixels':0,'cell_height':font.height,'address_width':font.width('Address')})
            if profile['name']=='plus':
                new.append((data,{'font':requested,'file':('I%03d.BIN'if italic else'E%03d.BIN')%index,'sha256':digest(data),'realized_face':font.face,'cell_height':font.height,'ascent':font.ascent,'internal_leading':font.internal_leading,'source':str((folder/('F%03d.BIN'%index)).relative_to(reference_root)),'generic_positioning_qualified':True,'advances':advances,'font_data_size':metadata['font_data_size'],'font_data_crc32':metadata['font_data_crc32'],'profile':'prepared-plus-osr2_5-96dpi-8bpp-en-US'}))
    if len(new)!=count or len(report)!=(1 if italic else 14):raise ValueError('Incomplete accepted font matrix.')
    if any(digest(Path(p).read_bytes())!=v for p,v in inputs.items()):raise ValueError('Input changed during qualification.')
    return new,{'cases':report,'inputs':inputs,'whole_labels_exact':len(report)*32,'framebuffer_regions_exact':len(report)*3,'different_pixels':0,'scope':config['scope']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--assets',type=Path,required=True);p.add_argument('--reference-root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--references',type=Path,default=ROOT/'config/explorer-control-fonts-reference.json')
    a=p.parse_args();a.reference_root=a.reference_root.resolve();a.output=a.output.resolve();a.assets=a.assets.resolve()
    if a.output.exists()or not a.output.is_relative_to(a.reference_root/'private'):p.error('Use a new private output directory.')
    config=json.loads(a.references.read_text());catalog_raw=(a.assets/'theme-font-atlas/catalog.json').read_bytes()
    if digest(catalog_raw)!=config['base_catalog_sha256']:raise ValueError('Wrong base atlas; do not inherit cached records.')
    base_tree=inventory(a.assets/'theme-font-atlas')
    if digest(json.dumps(base_tree,sort_keys=True).encode())!=config['base_tree_sha256']:raise ValueError('Changed base atlas files or modes.')
    new,report=qualify(config,a.reference_root);catalog=json.loads(catalog_raw)
    identities={json.dumps(r['font'],sort_keys=True)for r in catalog['fonts']if 'font'in r}
    for data,row in new:
        key=json.dumps(row['font'],sort_keys=True)
        if key in identities:raise ValueError('Duplicate staged font identity.')
        identities.add(key)
    with tempfile.TemporaryDirectory(prefix='font-stage-',dir=a.output.parent)as temporary:
        pending=Path(temporary)/'output';pending.mkdir();target=pending/'theme-font-atlas'
        shutil.copytree(a.assets/'theme-font-atlas',target)
        for data,row in new:
            if(target/row['file']).exists():raise ValueError('Staged filename collision.')
            (target/row['file']).write_bytes(data);catalog['fonts'].append(row)
        count,italic=qualification_shape(config)
        catalog['explorer_italic_header_extension'if italic else'explorer_control_extension']={'records':count,'scope':config['scope'],'reference_manifest_sha256':digest(a.references.read_bytes()),'evidence_profiles':['Plus italic header']if italic else['classic MS Sans Serif','IE4 MS Sans Serif','Plus twelve faces']}
        raw=(json.dumps(catalog,indent=2)+'\n').encode();(target/'catalog.json').write_bytes(raw)
        if inventory(a.assets/'theme-font-atlas')!=base_tree:raise ValueError('Base atlas changed while staging.')
        report.update(catalog_sha256=digest(raw),records=len(catalog['fonts']),generic_records=sum(r.get('generic_positioning_qualified')is True for r in catalog['fonts']),requestable_font_records=sum(r.get('generic_positioning_qualified')is True and 'font'in r for r in catalog['fonts']))
        (pending/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        if a.output.exists():raise FileExistsError(a.output)
        os.rename(pending,a.output)
    print(json.dumps({k:report[k]for k in ('catalog_sha256','records','requestable_font_records','whole_labels_exact','framebuffer_regions_exact')}))

if __name__=='__main__':main()

"""Original Plus95 icon variants and .THM CLSID associations, kept private."""
import configparser,hashlib,json,struct,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from win95lx.control_panel.theme_preferences import installed_names
from win95lx.assets.bitmap import icon_dib
from pixels import write
from resources import extract
from win95lx.assets.bitmap import word

ROLES={'computer':('20D04FE0-3AEA-1069-A2D8-08002B30309D','DefaultValue'),
       'network':('208D2C60-3AEA-1069-A2D7-08002B30309D','DefaultValue'),
       'recycle-empty':('645FF040-5081-101B-9F08-00AA002F954E','empty'),
       'recycle-full':('645FF040-5081-101B-9F08-00AA002F954E','full')}


def decode_variant(data,size,depth=8):
    if len(data)<6 or struct.unpack_from('<HH',data)!=(0,1):raise ValueError('Not an icon file.')
    count=struct.unpack_from('<H',data,4)[0];choices=[]
    if count>128 or len(data)<6+16*count:raise ValueError('The icon directory is incomplete.')
    for i in range(count):
        w,h,colors,reserved,planes,bits,length,offset=struct.unpack_from('<BBBBHHII',data,6+16*i)
        if (w,h)!=(size,size):continue
        if offset<6+16*count or offset+length>len(data)or length<40:raise ValueError('The icon image is incomplete.')
        raw=data[offset:offset+length];actual_depth=struct.unpack_from('<H',raw,14)[0]
        choices.append((actual_depth,raw,i))
    matching=next((v for v in choices if v[0]==depth),None)
    if matching is None:raise ValueError('The original icon variant is unavailable.')
    bits,raw,index=matching;w,h,pixels=icon_dib(raw)
    if (w,h)!=(size,size):raise ValueError('Icon image geometry changed.')
    return w,h,pixels,index,bits


def stage(output):
    output=Path(output);source=ROOT/'private/cabsets/plus95';inf=ROOT/'private/reference/media/plus/PLUS.INF'
    text=inf.read_text(encoding='cp1252');labels={short.casefold():Path(long).stem for short,long in re.findall(r'([\w~]+\.THM)<([^>]+)>',text,re.I)}
    names=installed_names(text);catalog=json.loads((output/'themes-library.json').read_text());records=[]
    for row in catalog['provenance']:
        if 'wallpaper_source'not in row:continue
        definition=ROOT/row['source'];parser=configparser.ConfigParser(interpolation=None,strict=False,allow_no_value=True)
        parser.read_string(definition.read_text(encoding='cp1252'));sections={s.casefold():parser[s]for s in parser.sections()}
        label=labels[definition.name.casefold()];theme=catalog['themes'][label];theme['icons']={}
        for role,(clsid,key)in ROLES.items():
            value=sections['clsid\\{'+clsid.casefold()+'}\\defaulticon'][key]
            location,separator,index=value.rpartition(',')
            if not separator:location,index=value,'0'
            if index.strip()!='0'or not location.casefold().startswith('%themedir%'):raise ValueError('Unsupported original theme icon association.')
            original=source/names[location[len('%ThemeDir%'):].casefold()];raw=original.read_bytes();pair={}
            for size,kind in ((32,'large'),(16,'small')):
                # Preserve both original color variants for later profile work.
                for depth in (8,4):
                    try:w,h,pixels,entry,bpp=decode_variant(raw,size,depth)
                    except ValueError as error:
                        if str(error)=='The original icon variant is unavailable.':continue
                        raise
                    dest=f'theme-icon-{original.stem.lower()}-{size}-{depth}.png';write(output/dest,w,h,pixels)
                    records.append({'source':str(original.relative_to(ROOT)),'source_sha256':hashlib.sha256(raw).hexdigest(),'definition':row['source'],'definition_sha256':row['sha256'],'type':'ICO_VARIANT','role':role,'entry':entry,'bpp':bpp,'dimensions':[w,h],'output':dest,'scope':'Original icon resource, not whole native-renderer pixel acceptance.'})
                    pair.setdefault(kind,dest)
            if set(pair)!={'large','small'}:raise ValueError('The original theme icon lacks a usable size.')
            theme['icons'][role]=pair
    catalog['icon_provenance']=records;(output/'themes-library.json').write_text(json.dumps(catalog,indent=2)+'\n');return records


def default_associations(raw):
    """Read the original reset theme; DLL ordinals are zero-based icon indices."""
    parser=configparser.ConfigParser(interpolation=None,strict=False)
    parser.read_string(raw.decode('cp1252'))
    sections={name.casefold():parser[name]for name in parser.sections()}
    result={}
    for role,(clsid,key)in ROLES.items():
        section=sections['clsid\\{'+clsid.casefold()+'}\\defaulticon']
        location,separator,index=section[key].rpartition(',')
        if not separator or location.casefold()!='%windir%system\\cool.dll' or not index.isdecimal():
            raise ValueError('Unsupported original default icon association.')
        result[role]=int(index)
    return result


def stage_default(output):
    """Retain DEFAULT.THM's real COOL.DLL resources instead of erasing them."""
    output=Path(output);definition=ROOT/'private/cabsets/plus95/DEFAULT.THM';library=ROOT/'private/cabsets/plus95/COOL.DLL'
    raw=definition.read_bytes();dll=library.read_bytes();associations=default_associations(raw)
    resources=list(extract(dll));groups=[(ident,data)for kind,ident,lang,data,fmt in resources if kind==14]
    images={ident:data for kind,ident,lang,data,fmt in resources if kind==3};icons={};records=[];prepared=[]
    for role,index in associations.items():
        if index>=len(groups):raise ValueError('Original default icon index is unavailable.')
        group_id,group=groups[index];entries=[group[6+i*14:20+i*14]for i in range(word(group,4))];pair={}
        for size,kind in ((32,'large'),(16,'small')):
            # Prepared Plus95 800x600x8 stock defaults select the original4bpp
            # variant. Other native display conditions require their own gate.
            entry=next((e for e in entries if len(e)==14 and e[:2]==bytes((size,size))and word(e,6)==4),None)
            if entry is None:raise ValueError('Original default icon size/depth is unavailable.')
            image_id=word(entry,12);dib=images[image_id];w,h,pixels=icon_dib(dib)
            if(w,h)!=(size,size):raise ValueError('Original default icon dimensions disagree.')
            name=f'theme-icon-windows-default-{role}-{size}-4.png';prepared.append((name,w,h,pixels));pair[kind]=name
            records.append(dict(source=str(library.relative_to(ROOT)),source_sha256=hashlib.sha256(dll).hexdigest(),definition=str(definition.relative_to(ROOT)),definition_sha256=hashlib.sha256(raw).hexdigest(),type='DEFAULT_THEME_ICON',role=role,extract_index=index,group_id=group_id,image_id=image_id,image_sha256=hashlib.sha256(dib).hexdigest(),bpp=4,dimensions=[w,h],output=name,scope='Original Plus95 default icon resource;native800x600x8 qualification recorded separately.'))
        icons[role]=pair
    for name,w,h,pixels in prepared:write(output/name,w,h,pixels)
    return icons,records

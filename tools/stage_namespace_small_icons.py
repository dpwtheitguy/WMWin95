"""Prepare profile-specific original16px namespace art; never scale32px art."""
import hashlib,json,shutil
from pathlib import Path
from pixels import write
from win95lx.assets.bitmap import icon_dib,word
ROOT=Path(__file__).resolve().parents[1]
PROFILES=('classic','ie4','plus')

def decode_small_group_icon(data,icons):
    entries=[data[6+i*14:20+i*14]for i in range(word(data,4))]
    entry=next((e for e in entries if e[:2]==bytes((16,16))and word(e,6)==4),None)
    if entry is None:return None
    image_id=word(entry,12);image=icons[image_id];w,h,pixels=icon_dib(image)
    if (w,h)!=(16,16):raise ValueError('Small icon dimensions disagree with the group resource.')
    return image_id,pixels

def stage_small_group_icon(data,icons,output,ident):
    decoded=decode_small_group_icon(data,icons)
    if decoded is None:return None
    image_id,pixels=decoded;name=f'shell32-small-{ident}.png';write(Path(output)/name,16,16,pixels)
    return {'source':'shell32.dll','type':'GROUP_ICON','id':ident,'image_id':image_id,
            'output':name,'sha256':hashlib.sha256(icons[image_id]).hexdigest(),'dimensions':[16,16]}


def verified(root,record):
    path=root/record['path'];data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=record['sha256']:raise ValueError('Namespace reference input changed: '+str(path))
    return data

def profile(root,row):
    values={}
    for line in verified(root,row['info']).decode('ascii').splitlines():
        key,sep,value=line.partition('=')
        if sep:values[key]=value
    expected={'version':row['version'],'width':'800','height':'600','dpi':'96','bpp':'8','locale':'1033','color.width':'16','color.height':'16','mask.width':'16','mask.height':'16'}
    if any(values.get(k)!=v for k,v in expected.items()):raise ValueError('Namespace native profile conditions disagree.')
    restored=json.loads(verified(root,row['restored']))
    if restored.get('different_pixels')!=0 or restored.get('media_equal')is not True or restored.get('final_status',{}).get('running')is not True:raise ValueError('Namespace reference restoration is incomplete.')
    verified(root,row['capture'])
    group=verified(root,row['group']);icon=verified(root,row['icon'])
    try:decoded=decode_small_group_icon(group,{int(values.get('small.resource','-1')):icon})
    except KeyError as exc:raise ValueError('Namespace group/image identity disagrees.')from exc
    if decoded is None:raise ValueError('Namespace group has no original16px variant.')
    return decoded[1]

def stage(output,reference_profile='ie4',root=ROOT,catalog=None):
    if reference_profile not in PROFILES:raise ValueError('Unknown namespace reference profile.')
    root=Path(root);catalog=Path(catalog)if catalog else ROOT/'config/namespace-small-reference-profiles.json'
    data=json.loads(catalog.read_bytes())
    if data.get('schema')!=1 or set(data.get('profiles',{}))!=set(PROFILES):raise ValueError('Namespace profile inventory is incomplete.')
    # Validate every source before publishing any consumer file.
    decoded={name:profile(root,data['profiles'][name])for name in PROFILES}
    output=Path(output);output.mkdir(parents=True,exist_ok=True);records=[];index={'schema':1,'selected':reference_profile,'profiles':{}}
    for name in PROFILES:
        filename='namespace-network-small-'+name+'.png';write(output/filename,16,16,decoded[name]);row=data['profiles'][name]
        index['profiles'][name]={'file':filename,'version':row['version'],'image_sha256':row['icon']['sha256']}
        records.append({'type':'ORIGINAL_NAMESPACE_ICON','profile':name,'source':row['icon']['path'],'sha256':row['icon']['sha256'],'output':filename,'dimensions':[16,16],'native_capture':row['capture']})
    filename='shell32-small-18.png';shutil.copyfile(output/index['profiles'][reference_profile]['file'],output/filename)
    records.append({'type':'ORIGINAL_NAMESPACE_ICON_DEFAULT','profile':reference_profile,'output':filename,'source':index['profiles'][reference_profile]['file'],'sha256':hashlib.sha256((output/filename).read_bytes()).hexdigest()})
    filename='namespace-network-small.json';(output/filename).write_text(json.dumps(index,indent=2)+'\n');records.append({'type':'ORIGINAL_NAMESPACE_ICON_INDEX','source':str(catalog),'sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),'output':filename})
    return records

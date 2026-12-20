"""Bind default resource labels to pinned original preview readback during setup."""
import hashlib,json
from pathlib import Path
from stage_theme_icons import default_associations
ROOT=Path(__file__).resolve().parents[1]

def fields(data):
    return dict(line.split('=',1)for line in data.decode('cp1252').splitlines()if'='in line)

def prepare_names(root,catalog):
    root=Path(root)
    if catalog.get('schema')!=1 or catalog.get('roles')!={'computer':1,'network':2,'recycle-full':3,'recycle-empty':4}:raise ValueError('Incomplete default icon reference profile.')
    inputs={}
    for name,row in catalog['inputs'].items():
        data=(root/row['path']).read_bytes()
        if hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError('Default icon reference input changed: '+name)
        inputs[name]=data
    for name in ['native-preview','native2-plus']:
        restored=json.loads(inputs[name+'/restored.json'])
        if restored.get('different_pixels')!=0 or restored.get('media_equal')is not True or restored.get('final_status',{}).get('running')is not True:raise ValueError('Original default icon reference was not restored.')
    if hashlib.sha256(inputs['native2-plus/COOL.DLL']).hexdigest()!=catalog['source_dll_sha256']:raise ValueError('Installed original DLL differs from the preparation source.')
    info=fields(inputs['native2-plus/NINFO.TXT'])
    if any(info.get(k)!=v for k,v in {'width':'800','height':'600','bpp':'8','dpi':'96','locale':'1033'}.items()):raise ValueError('Original default icon capture conditions changed.')
    selector=fields(inputs['native-preview/VINFO.TXT'])
    if selector.get('theme')!='Windows Default' or selector.get('preview')!='120,76,464,476,Preview Windows Default':raise ValueError('Original default theme selection is not verified.')
    associations=default_associations(inputs['definition']);names={}
    for role,row in catalog['roles'].items():
        sample=fields(inputs['native-preview/FS'+str(row)+'.TXT'])
        if any(sample.get(k)!=v for k,v in {'foreground_is_preview':'1','focus_class':'ListBox','focus_id':'614','list_selection':str(row),'list_count':'6'}.items()):raise ValueError('Original default icon row selection changed.')
        filename=sample.get('filename','');location,sep,index=filename.rpartition(',')
        if not sep or not location.casefold().endswith('\\windows\\system\\cool.dll')or not index.isdecimal()or int(index)!=associations[role]:raise ValueError('Original default icon filename association changed.')
        names[role]=filename
    return names

def stage(output,*,root=None,catalog_path=None):
    root=Path(root or ROOT);path=Path(catalog_path)if catalog_path else root/'config/theme-default-icon-reference.json';raw=path.read_bytes();catalog=json.loads(raw);names=prepare_names(root,catalog)
    output=Path(output);dest=output/'theme-previews.json';metadata=json.loads(dest.read_bytes());current=metadata['names']['Windows Default']
    if any(current.get(role,'').casefold()!=name.casefold()for role,name in names.items()):raise ValueError('Default resource labels do not match the original assignments.')
    records=[dict(type='NATIVE_DEFAULT_ICON_NAMES',source=str(path.relative_to(root)),source_sha256=hashlib.sha256(raw).hexdigest(),inputs=catalog['inputs'],profile=catalog['profile'],output=dest.name,scope='Only four original default resource filename labels;no whole-window or other-profile acceptance.')]
    current.update(names);dest.write_text(json.dumps(metadata,indent=2)+'\n')
    return records

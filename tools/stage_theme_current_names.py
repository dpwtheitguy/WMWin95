"""Prepare Current-view resource names from verified native readback and files."""
import hashlib,json
from pathlib import Path,PureWindowsPath
from stage_theme_default_names import fields
ROOT=Path(__file__).resolve().parents[1]
ROLE_ROWS={'computer':1,'network':2,'recycle-full':3,'recycle-empty':4}

def prepare(root,catalog,library):
    root=Path(root)
    if catalog.get('schema')!=1 or len(catalog.get('scenes',[]))!=13 or set(catalog.get('colors',{}))!={f'color.{i}'for i in range(25)}:raise ValueError('Incomplete Current resource profile.')
    inputs={}
    for name,digest in catalog['inputs'].items():
        raw=(root/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('Current resource input changed: '+name)
        inputs[name]=raw
    capture=Path(catalog['capture_root']);restored=json.loads(inputs[str(capture/'restored.json')])
    if restored.get('different_pixels')!=0 or restored.get('media_equal')is not True or restored.get('final_status',{}).get('running')is not True:raise ValueError('Native Current reference restoration is incomplete.')
    records=library.get('icon_provenance',[])+library.get('appearance_provenance',[]);names={};indices=set();origins={}
    for scene in catalog['scenes']:
        index=scene['index'];name=scene['name']
        if index in indices or name in names or set(scene['roles'])!=set(ROLE_ROWS):raise ValueError('Duplicate or incomplete Current scene.')
        indices.add(index);info=fields(inputs[str(capture/f'SCN{index}.TXT')])
        expected={**catalog['conditions'],**catalog['colors'],'scene_index':str(index),'applied_theme':name,'applied_icons_only':'1','initial_after_reopen':'0','preview':'120,76,464,476,Preview Current Windows settings'}
        if any(info.get(k)!=v for k,v in expected.items()):raise ValueError('Native Current scene state changed: '+name)
        samples={}
        for row in range(6):
            sample=fields(inputs[str(capture/f'FS{index*6+row}.TXT')]);expected={**catalog['colors'],'scene_index':str(index),'applied_theme':name,'list_selection':str(row),'list_count':'6','focus_id':'614','list_focus':'1','foreground_is_preview':'1','pointer':'798,598'}
            if any(sample.get(k)!=v for k,v in expected.items()):raise ValueError('Native Current row state changed: '+name)
            if row in(0,5)and sample.get('filename')!='':raise ValueError('Native Current base assignments changed.')
            samples[row]=sample
        names[name]={}
        for role,binding in scene['roles'].items():
            if binding['row']!=ROLE_ROWS[role]:raise ValueError('Current role/row mapping changed.')
            pair=library['themes'][name]['icons'][role]
            if pair!=binding['factory_pair']:raise ValueError('Factory icon pair changed: '+name+' '+role)
            record=next((v for v in records if v.get('output')==pair['large']and v.get('role')==role),None)
            if record is None or any(record.get(k)!=binding[k]for k in('source','source_sha256','definition')):raise ValueError('Factory source provenance changed.')
            original=inputs[binding['source']];copied=inputs[binding['copied_source']]
            if original!=copied or hashlib.sha256(original).hexdigest()!=binding['source_sha256']:raise ValueError('Installed original resource differs from source.')
            if record.get('definition_sha256')!=hashlib.sha256(inputs[binding['definition']]).hexdigest():raise ValueError('Original theme definition changed.')
            sample=samples[binding['row']];display=sample.get('filename','');source_file=sample.get('source_file','');path=PureWindowsPath(source_file)
            if not display or not path.is_absolute():raise ValueError('Current resource has no qualified source path.')
            head,comma,resource_index=display.rpartition(',')
            if comma:
                if not resource_index.isdecimal()or int(resource_index)!=binding['resource_index']or head.casefold()!=source_file.casefold():raise ValueError('Current icon source index/path changed.')
            elif source_file.casefold()not in(display.casefold(),(display+'.ico').casefold()):raise ValueError('Current extension-hidden display/source binding changed.')
            if path.suffix.casefold()!=('.dll'if name=='Windows Default'else'.ico'):raise ValueError('Unexpected Current icon resource kind.')
            descriptor={'filename':display if comma else source_file,'field':display};names[name][role]=descriptor
            key=tuple(pair[size]for size in('large','small'));origins.setdefault(key,set()).add((descriptor['filename'],descriptor['field']))
    if indices!=set(range(13))or any(len(v)!=1 for v in origins.values()):raise ValueError('Ambiguous or missing Current resource origins.')
    return names

def stage(output,*,root=None,catalog_path=None):
    root=Path(root or ROOT);path=Path(catalog_path)if catalog_path else root/'config/theme-current-resource-reference.json';raw=path.read_bytes();catalog=json.loads(raw);output=Path(output);library=json.loads((output/'themes-library.json').read_bytes());names=prepare(root,catalog,library);dest=output/'theme-previews.json';metadata=json.loads(dest.read_bytes())
    records=[dict(type='NATIVE_CURRENT_ICON_NAMES',source=str(path.relative_to(root)),source_sha256=hashlib.sha256(raw).hexdigest(),inputs=catalog['inputs'],profile=catalog['profile'],output=dest.name,scope='Native logical filenames and independent displayed text for52 Current icon bindings;no bitmap or other-profile acceptance.')]
    metadata['current_names']=names;metadata['current_names_profile']=catalog['profile'];dest.write_text(json.dumps(metadata,indent=2)+'\n');return records

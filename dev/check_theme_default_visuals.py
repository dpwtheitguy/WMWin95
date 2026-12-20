#!/usr/bin/env python3
"""Exact full-window default Visuals gate over frozen guest/native evidence."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from pixels import read,write
from compare import crop,compare_images
from candidate_scope import inventory
from check_asset_bundle import validate_bundle
from stage_theme_default_names import prepare_names

def run(source,assets,evidence,reference_root,output,config):
    source,assets,evidence,reference_root,output,config=map(lambda p:Path(p).resolve(),(source,assets,evidence,reference_root,output,config))
    if output.exists()or not output.is_relative_to(reference_root/'private'):raise ValueError('Use a new private output directory.')
    catalog_raw=config.read_bytes();catalog=json.loads(catalog_raw);icon_raw=(ROOT/'config/theme-default-icon-reference.json').read_bytes()
    if catalog.get('schema')!=1 or len(catalog.get('native_captures',[]))!=6 or catalog.get('native_size')!=[344,400]or hashlib.sha256(icon_raw).hexdigest()!=catalog['icon_profile_sha256']:raise ValueError('Incomplete or changed original Visuals profile.')
    prepare_names(reference_root,json.loads(icon_raw))
    source_raw=(evidence/'job/source-manifest.json').read_bytes();assets_raw=(evidence/'job/assets-manifest.json').read_bytes();src=json.loads(source_raw);art=json.loads(assets_raw)
    if inventory(source)!=src:raise ValueError('Guest source differs from candidate.')
    validate_bundle(assets,art)
    if not json.loads((evidence/'done.json').read_bytes()).get('passed'):raise ValueError('Guest workflow did not complete.')
    for size in catalog['viewports']:
        result=json.loads((evidence/'default'/size/'result.json').read_bytes());inputs=json.loads((evidence/'default'/size/'inputs.json').read_bytes())
        if not result.get('passed')or result.get('uid')!=1001 or len(result.get('cases',[]))!=17:raise ValueError('Default guest input/effect evidence is incomplete.')
        if inputs['source_sha256']!=hashlib.sha256(source_raw).hexdigest()or inputs['assets_sha256']!=hashlib.sha256(assets_raw).hexdigest():raise ValueError('Captured default source/art identities differ.')
    output.mkdir();cache={};seen={};rows=[]
    def image(path,expected=None):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
        if expected is not None and digest!=expected:raise ValueError('Native screenshot changed.')
        if path in seen and seen[path]!=digest:raise ValueError('Capture changed during gate.')
        seen[path]=digest
        if (path,digest)not in cache:cache[path,digest]=read(path)
        return cache[path,digest],digest
    for native in catalog['native_captures']:
        ref,ref_sha=image(reference_root/native['path'],native['sha256']);expected=crop(ref,(*catalog['native_origin'],*catalog['native_size']))
        for size in catalog['viewports']:
            for state in catalog['states']:
                actual_path=evidence/'default'/size/(state+'-'+str(native['row'])+'.png');actual,sha=image(actual_path);result,diff=compare_images(expected,actual,[]);name=size+'-'+state+'-'+str(native['row']);folder=output/name;folder.mkdir();write(folder/'diff.png',*catalog['native_size'],diff);result.update(name=name,reference_sha256=ref_sha,actual_sha256=sha,reference=str(reference_root/native['path']),actual=str(actual_path),native_mode_matched=size=='800x600');(folder/'report.json').write_text(json.dumps(result,indent=2)+'\n');rows.append(result)
    for path,digest in seen.items():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Capture changed after gate.')
    if inventory(source)!=src:raise ValueError('Source changed during gate.')
    validate_bundle(assets,art)
    summary=dict(passed=all(v['passed']for v in rows),windows=len(rows),compared_pixels=sum(v['compared_pixels']for v in rows),differing_pixels=sum(v['differing_pixels']for v in rows),config_sha256=hashlib.sha256(catalog_raw).hexdigest(),scope=catalog['scope'],results=rows);(output/'report.json').write_text(json.dumps(summary,indent=2)+'\n');return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['source','assets','evidence','reference-root','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--config',type=Path,default=ROOT/'config/theme-default-visuals-reference.json');a=p.parse_args();result=run(a.source,a.assets,a.evidence,a.reference_root,a.output,a.config);print(json.dumps({k:v for k,v in result.items()if k!='results'}));return 0 if result['passed']else 1
if __name__=='__main__':raise SystemExit(main())

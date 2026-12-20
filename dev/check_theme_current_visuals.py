#!/usr/bin/env python3
"""Exact whole-window Current Visuals comparisons after thirteen icon-only themes."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from compare import crop,compare_images
from pixels import read,write
from candidate_scope import inventory
from check_asset_bundle import validate_bundle
from stage_theme_current_names import prepare


def run(source,assets,evidence,reference_root,output,config):
    source,assets,evidence,reference_root,output,config=map(lambda p:Path(p).resolve(),(source,assets,evidence,reference_root,output,config))
    if output.exists()or not output.is_relative_to(reference_root/'private'):raise ValueError('Use a new private output directory.')
    visual=json.loads(config.read_bytes());names_raw=(ROOT/'config/theme-current-resource-reference.json').read_bytes()
    if visual.get('schema')!=1 or visual.get('native_size')!=[344,400]or visual.get('native_origin')!=[120,76]or visual.get('names_profile_sha256')!=hashlib.sha256(names_raw).hexdigest():raise ValueError('Invalid or changed native Current Visuals profile.')
    refs={(row['scene'],row['row']):row for row in visual['native_captures']}
    if len(refs)!=78 or len(visual['native_captures'])!=78:raise ValueError('Incomplete original Current Visuals captures.')
    for row in refs.values():
        if hashlib.sha256((reference_root/row['path']).read_bytes()).hexdigest()!=row['sha256']:raise ValueError('Native screenshot changed.')
    catalog=json.loads(names_raw);library=json.loads((assets/'themes-library.json').read_bytes());names=prepare(reference_root,catalog,library)
    raw={key:(source.parent/(key+'-manifest.json')).read_bytes()for key in ['source','assets']}
    src,art=json.loads(raw['source']),json.loads(raw['assets'])
    if inventory(source)!=src:raise ValueError('Candidate source differs from its inventory.')
    validate_bundle(assets,art)
    done=json.loads((evidence/'done.json').read_bytes())
    if not all(done.get(key)is True for key in ['passed','real_settings_unchanged','current_release_unchanged','source_unchanged']):raise ValueError('Incomplete guest workflow/readback.')
    cases={}
    for size in ['800x600','1280x720']:
        result=json.loads((evidence/size/'result.json').read_bytes());identity=json.loads((evidence/size/'inputs.json').read_bytes())
        if not result.get('passed')or result.get('uid')!=1001 or result.get('render_palette')!=1:raise ValueError('Invalid guest display/input profile.')
        if not all(identity.get(k)is True for k in ['nonadmin','source_stable','assets_stable']):raise ValueError('Guest identity/stability check failed.')
        if any(identity[key+'_sha256']!=hashlib.sha256(value).hexdigest()for key,value in raw.items()):raise ValueError('Guest source/art differ from candidate inventories.')
        rows=result['cases'];indexed={(row['scene'],row['row']):row for row in rows}
        if len(rows)!=78 or len(indexed)!=78:raise ValueError('Incomplete or duplicate Current row evidence.')
        for scene in catalog['scenes']:
            roles={v['row']:role for role,v in scene['roles'].items()}
            for row in range(6):
                case=indexed[scene['index'],row]
                if case['theme']!=scene['name']or case['focus']!='list':raise ValueError('Current row/focus changed.')
                descriptor=names[scene['name']][roles[row]]if row in roles else {'filename':'','field':''}
                if any(case[key]!=descriptor[key]for key in ['filename','field'])or case['picture']!=(row in roles):raise ValueError('Current row resource/display/picture changed.')
        cases[size]=indexed
    output.mkdir();results=[]
    for scene in catalog['scenes']:
        for row in range(6):
            name=f"scene-{scene['index']:02}-row-{row}";reference=refs[scene['index'],row];native=reference_root/reference['path'];digest=hashlib.sha256(native.read_bytes()).hexdigest()
            if digest!=reference['sha256']:raise ValueError('Native screenshot changed during comparison.')
            expected=crop(read(native),[120,76,344,400])
            for size in cases:
                actual=evidence/size/(name+'.png');report,diff=compare_images(expected,read(actual),[]);report.update(theme=scene['name'],scene=scene['index'],row=row,viewport=size,native_mode_matched=size=='800x600',reference_sha256=digest,actual_sha256=hashlib.sha256(actual.read_bytes()).hexdigest());results.append(report)
                if not report['passed']:write(output/(size+'-'+name+'-diff.png'),344,400,diff)
    if inventory(source)!=src:raise ValueError('Source changed during comparison.')
    validate_bundle(assets,art)
    summary=dict(passed=all(row['passed']for row in results),windows=len(results),compared_pixels=sum(row['compared_pixels']for row in results),differing_pixels=sum(row['differing_pixels']for row in results),scope='Current Visuals after13factory Icons-only Apply/reopen;native prepared Plus95OSR2.5IE4 800x600x8,96dpi,English. Larger viewport is fixed-raster compatibility only.',results=results)
    (output/'report.json').write_text(json.dumps(summary,indent=2)+'\n');return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['source','assets','evidence','reference-root','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--config',type=Path,default=ROOT/'config/theme-current-visuals-reference.json');a=p.parse_args();result=run(a.source,a.assets,a.evidence,a.reference_root,a.output,a.config);print(json.dumps({k:v for k,v in result.items()if k!='results'}));return 0 if result['passed']else 1


if __name__=='__main__':raise SystemExit(main())

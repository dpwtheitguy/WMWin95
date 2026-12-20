#!/usr/bin/env python3
"""Compare pinned native static labels using preserved, source-bound guest captures."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from candidate_scope import inventory
from check_asset_bundle import validate_bundle
from compare import crop,compare_images
from pixels import read,write

def run(source,assets,evidence,reference_root,config,output):
    source,assets,evidence,reference_root,config,output=map(lambda p:Path(p).resolve(),(source,assets,evidence,reference_root,config,output))
    if output.exists()or not output.is_relative_to(reference_root/'private'):raise ValueError('Use a new private output directory.')
    raw=config.read_bytes();catalog=json.loads(raw)
    if catalog.get('schema')!=1 or len(catalog.get('cases',[]))!=15 or len(catalog.get('regions',[]))!=3:raise ValueError('Incomplete native label inventory.')
    for name,digest in catalog['input_pins'].items():
        if hashlib.sha256((reference_root/name).read_bytes()).hexdigest()!=digest:raise ValueError('Native metadata input changed: '+name)
    source_raw=(evidence/'job/source-manifest.json').read_bytes();assets_raw=(evidence/'job/assets-manifest.json').read_bytes();sources=json.loads(source_raw);art=json.loads(assets_raw)
    if inventory(source)!=sources:raise ValueError('Captured source inventory differs from the candidate.')
    validate_bundle(assets,art)
    for size in catalog['viewports']:
        ids=json.loads((evidence/'qa'/size/'inputs.json').read_bytes())
        if ids['source_sha256']!=hashlib.sha256(source_raw).hexdigest()or ids['assets_sha256']!=hashlib.sha256(assets_raw).hexdigest():raise ValueError('Guest capture input identity differs.')
        if not json.loads((evidence/'live'/size/'result.json').read_bytes()).get('passed'):raise ValueError('Existing-window workflow did not pass.')
    output.mkdir();cache={};observed={};results=[]
    def image(path,expected=None):
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if expected is not None and digest!=expected:raise ValueError('Native screenshot changed: '+str(path))
        if path in observed and observed[path]!=digest:raise ValueError('Screenshot changed during comparison.')
        observed[path]=digest;key=(path,digest)
        if key not in cache:cache[key]=read(path)
        return cache[key],digest
    for size in catalog['viewports']:
        for case in catalog['cases']:
            ref_path=reference_root/case['reference'];actual_path=evidence/case['actual'].format(size=size);reference,ref_sha=image(ref_path,case['reference_sha256']);actual,actual_sha=image(actual_path)
            for region in catalog['regions']:
                x,y,w,h=region['rect'];nx,ny=catalog['native_origin'];expected=crop(reference,(nx+x,ny+y,w,h));observed_image=crop(actual,(x,y,w,h));result,diff=compare_images(expected,observed_image,[]);name=size+'-'+case['name']+'-'+region['name'];dest=output/name;dest.mkdir()
                cfg=dict(reference=str(ref_path),reference_sha256=ref_sha,actual=str(actual_path),masks=[],region=dict(reference_rect=[nx+x,ny+y,w,h],actual_origin=[x,y]));result.update(name=name,viewport=size,native_mode_matched=size=='800x600',reference_sha256=ref_sha,actual_sha256=actual_sha,config=cfg)
                write(dest/'diff.png',w,h,diff);panels=[p for row in range(h)for panel in(expected[2],observed_image[2],diff)for p in panel[row*w:(row+1)*w]];write(dest/'comparison.png',w*3,h,panels);(dest/'report.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result)
    for path,digest in observed.items():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Screenshot changed after comparison.')
    if inventory(source)!=sources:raise ValueError('Candidate source changed during comparison.')
    validate_bundle(assets,art)
    summary=dict(passed=all(r['passed']for r in results),regions=len(results),compared_pixels=sum(r['compared_pixels']for r in results),differing_pixels=sum(r['differing_pixels']for r in results),config_sha256=hashlib.sha256(raw).hexdigest(),checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope=catalog['scope'],results=results)
    (output/'report.json').write_text(json.dumps(summary,indent=2)+'\n');return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','assets','evidence','reference-root','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--config',type=Path,default=ROOT/'config/theme-preview-label-reference.json');a=parser.parse_args();result=run(a.source,a.assets,a.evidence,a.reference_root,a.config,a.output);print(json.dumps({k:v for k,v in result.items()if k!='results'}));return 0 if result['passed']else 1
if __name__=='__main__':raise SystemExit(main())

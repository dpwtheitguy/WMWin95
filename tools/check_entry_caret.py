#!/usr/bin/env python3
"""Exact native caret-phase windows; not whole-app or timing acceptance."""
from pathlib import Path
import argparse,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from pixels import read,write
from compare import compare_images,crop
from win95lx.control_panel.theme_appearance import parse_metrics
from win95lx.apps.theme_frame import SYSTEM_COLORS


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run(project,reference,captures,output,required_engine=None):
    project,reference,output=map(lambda p:Path(p).resolve(),(project,reference,output))
    if not output.is_relative_to(project/'private'):raise ValueError('Keep original-derived comparisons private.')
    spec=json.loads(reference.read_text())
    if spec['schema']!=1 or set(spec['profiles'])!={'classic','ie4','plus'}or len(captures)!=2:raise ValueError('Incomplete caret profiles/resolutions.')
    for name,digest in spec['pins'].items():
        file=(project/name).resolve()
        if not file.is_relative_to(project)or sha(file)!=digest:raise ValueError('Changed native caret input: '+name)
    actuals=[];engines=set()
    for capture in map(lambda p:Path(p).resolve(),captures):
        meta=json.loads((capture/'themed-fresh.json').read_text())
        effects=json.loads((capture/'caret-session-input.json').read_text())
        if meta['window']!=spec['rect']or meta['server_depth']not in(24,32)or not meta['display_preferences'].startswith('DisplayPreferences(palette=1,'):raise ValueError('Guest caret geometry/palette differs.')
        if not all(effects.get(key)for key in('escape_stopped','focus_loss_stopped','hide_stopped','destroy_disconnected')):raise ValueError('Missing caret lifecycle effects.')
        engine_path=capture/'palette-engine.json'
        engine='not_recorded'
        if engine_path.is_file():
            data=json.loads(engine_path.read_text())
            if data['abi']!=1 or len(data['sha256'])!=64:raise ValueError('Invalid palette engine identity.')
            engine=data['sha256']
        if required_engine is not None and engine!=required_engine:raise ValueError('Palette engine profile mismatch.')
        engines.add(engine)
        actuals.append((capture,meta,effects))
    if len(engines)!=1:raise ValueError('Mixed palette engine profiles.')
    if {tuple(m['screen'])for _,m,_ in actuals}!={(800,600),(1280,720)}:raise ValueError('Missing guest resolution.')
    output.mkdir(parents=True,exist_ok=False);rows=[]
    for profile,cases in spec['profiles'].items():
        if set(cases)!={'selected','plain'}:raise ValueError('Missing selected/plain caret.')
        for case,entry in cases.items():
            meta=json.loads((project/entry['metadata']).read_text())
            if (meta['window']!=spec['rect']or meta['screen']!=[800,600]or meta['os']!=[4,0,1111]
                    or meta['bpp']!=8 or meta['dpi']!=96 or meta['lcid']!=1033 or meta['caret_blink_ms']!=500
                    or set(entry['images'])!={'on','off'}):raise ValueError('Native caret conditions differ.')
            fonts,metrics=parse_metrics(bytes.fromhex(meta['ncm_hex']),bytes.fromhex(meta['icon_metrics_hex']))
            colors={role:[(rgb>>shift)&255 for shift in(0,8,16)]for role,rgb in zip(SYSTEM_COLORS,meta['colors'])}
            for capture,actual,effects in actuals:
                if actual['colors']!=colors or actual['fonts']!=fonts or actual['metrics']!=metrics:raise ValueError('Theme/font/metric mismatch.')
                phase_effect=next(x for x in effects['phases']if x['tag']==case+'-caret')
                if phase_effect['point']!=entry['point']:raise ValueError('Caret point mismatch.')
                for phase,name in entry['images'].items():
                    ref=project/name;observed=capture/(case+'-caret-'+phase+'.png')
                    expected_image=read(ref);actual_image=read(observed)
                    px,py=entry['point'];expected_color=phase_effect[phase]
                    if list(expected_image[2][py*expected_image[0]+px][:3])!=expected_color:raise ValueError('Native phase mislabeled.')
                    if list(actual_image[2][py*actual_image[0]+px][:3])!=expected_color:raise ValueError('Guest phase mislabeled.')
                    expected=crop(expected_image,spec['rect']);image=crop(actual_image,spec['rect'])
                    result,diff=compare_images(expected,image,[])
                    size=actual['screen'][0];dest=output/profile/str(size)/(case+'-'+phase);dest.mkdir(parents=True)
                    write(dest/'reference.png',*expected);write(dest/'actual.png',*image);write(dest/'diff.png',result['width'],result['height'],diff)
                    result.update(profile=profile,reference_screen=meta['screen'],screen=actual['screen'],resolution_matched=meta['screen']==actual['screen'],case=case,phase=phase,reference_sha256=sha(ref),actual_sha256=sha(observed),masks=[])
                    (dest/'report.json').write_text(json.dumps(result,indent=2)+'\n');rows.append(result)
    result=dict(engine=next(iter(engines)),passed=all(x['passed']for x in rows),comparisons=len(rows),pixels=sum(x['compared_pixels']for x in rows),different_pixels=sum(x['differing_pixels']for x in rows),rows=rows,reference_sha256=sha(reference),validator_sha256=sha(Path(__file__)),source_sha256={name:sha(ROOT/name)for name in('src/win95lx/apps/wordpad.py','src/win95lx/apps/entry_caret.py','src/win95lx/control_panel/caret.py','src/win95lx/apps/combo_popup.py','src/win95lx/control_panel/display_preferences.py','src/win95lx/assets/native_palette.py','src/win95lx/assets/palette.c','src/win95lx/shell/accessories.py','src/win95lx/shell/window_caption.py')},scope=__doc__)
    (output/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project-root',type=Path,required=True);p.add_argument('--reference',type=Path,default=ROOT/'config/entry-caret-reference.json');p.add_argument('--capture',type=Path,action='append',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--engine',help='Require a recorded accelerator SHA256;missing engine metadata is not acceptance');a=p.parse_args();r=run(a.project_root,a.reference,a.capture,a.output,a.engine);print(json.dumps({k:r[k]for k in('passed','comparisons','pixels','different_pixels')}));raise SystemExit(not r['passed'])

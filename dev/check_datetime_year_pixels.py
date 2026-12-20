#!/usr/bin/env python3
"""Compare stock year fields, explicitly pairing focused caret phases; no masks."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from candidate_scope import inventory
from pixels import read,write
from compare import crop,compare_images


def run(native_seal,source,evidence,output,*,run_name='year61',pointer_native_seal=None,focus_native_seal=None):
    native_seal,source,evidence,output=map(Path,(native_seal,source,evidence,output))
    if output.exists():raise ValueError('Preserve previous evidence; use a new output directory.')
    seal=json.loads(native_seal.read_bytes());pins=seal['inputs']
    if not seal['passed']:raise ValueError('Native discovery did not pass.')
    manifests=json.loads((evidence/'guest-source-manifest.json').read_bytes())
    if inventory(source)!=manifests:raise ValueError('Candidate differs from verified guest source.')
    actual=evidence/(run_name+'-evidence');receipt=json.loads((actual/'result.json').read_bytes())
    restored=json.loads((actual/'clock-restored.json').read_bytes())
    expected_workflows={'year61':18,'year67':30,'year72':42,'year96':72}[run_name]
    expected_errors=False
    if run_name=='year96':
        faults=[row for row in receipt['cases']if row['case']=='year-focus-preview-error-retry']
        expected_errors=(len(faults)==6 and all(row['preview_calls']==2 for row in faults)
            and len(receipt['errors'])==6 and all(row['case']=='year-focus-preview-error-retry'and row['type']=='OSError'and row['message']=='The clock could not be changed. Please try again.'for row in receipt['errors']))
    if not receipt['passed']or len(receipt['cases'])!=expected_workflows or (receipt['errors']and not expected_errors)or receipt['callback_errors']:
        raise ValueError('Actual input workflows failed or were incomplete.')
    if not restored['passed']or abs(restored['clock_error_seconds'])>=2:raise ValueError('Clock restoration failed.')
    contexts={row['name']:row for row in json.loads((actual/'capture-contexts.json').read_bytes())}
    inputs={};cache={}
    def checked(path,pin=None):
        path=path.resolve();data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
        if pin is not None and digest!=pin:raise ValueError('Capture identity changed: '+str(path))
        inputs[str(path)]=digest
        if path not in cache:cache[path]=read(path)
        return cache[path]
    def phase(image,column):
        ink={image[2][row*63+column]for row in range(3,16)}
        if ink=={(0,0,0,255)}:return 'on'
        if ink=={(255,255,255,255)}:return 'off'
        raise ValueError('Unknown caret phase; do not choose by minimum pixel difference.')
    output.mkdir();results=[]
    native_root=native_seal.parent/'native-year60'
    for profile in ('classic','ie4','plus'):
        folder=native_root/(profile+'-year60')
        for width,height in ((800,600),(1280,720)):
            for state in ('a00','b00','d00','e00','g00','h00'):
                name=f'{width}-{profile}-{state}';context=contexts[name];window=context['window'];screen=context['screen']
                if (context['uid'],context['input_driver'],screen['size'],screen['depth'],screen['gdk_dpi'])!=(1001,'XTest',[width,height],24,96.0):
                    raise ValueError('Guest capture context differs.')
                if not window['active']or not window['fully_on_screen']or window['scale_factor']!=1 or context['input_focus']['xid']!=window['xid']:
                    raise ValueError('Actual input focus or visibility differs.')
                path=actual/(name+'.png');image=checked(path,context['image_sha256'])
                if image[:2]!=(404,341):raise ValueError('Actual window geometry differs.')
                observed=crop(image,(115,79,63,21));native=folder/('state-'+state+'.png');caret=None
                if state in ('b00','d00','g00'):
                    column=3 if state=='g00'else 27;caret=phase(observed,column)
                    # Choose the first recorded frame with the same independently
                    # classified blink state, never the smallest pixel delta.
                    for index in range(16):
                        candidate=folder/f'phase-{state}-{index}.png'
                        frame=crop(checked(candidate,pins[str(candidate.resolve())]),(225,189,63,21))
                        if phase(frame,column)==caret:native=candidate;break
                    else:raise ValueError('No native capture of the requested caret phase.')
                expected=crop(checked(native,pins[str(native.resolve())]),(225,189,63,21))
                result,diff=compare_images(expected,observed,[])
                result.update(name=name,profile=profile,state=state,caret_phase=caret,native=str(native),actual=str(path),
                    native_resolution_matched=width==800,reference_rect=[225,189,63,21],actual_rect=[115,79,63,21],masks=[])
                dest=output/name;dest.mkdir();write(dest/'native.png',63,21,expected[2]);write(dest/'actual.png',63,21,observed[2]);write(dest/'diff.png',63,21,diff)
                panels=[pixel for row in range(21)for panel in(expected[2],observed[2],diff)for pixel in panel[row*63:(row+1)*63]]
                write(dest/'comparison.png',189,21,panels);results.append(result)
    if pointer_native_seal is not None:
        pointer_native_seal=Path(pointer_native_seal);pointer=json.loads(pointer_native_seal.read_bytes())
        if run_name not in ('year67','year72','year96')or not pointer['passed']:raise ValueError('Selection gate requires pointer input and sealed native discovery.')
        for profile in ('classic','ie4','plus'):
            for width in (800,1280):
                for state,column,background in (
                        ('e00',27,(255,255,255,255)),('f00',3,(0,0,128,255)),
                        ('g00',27,(255,255,255,255)),('h00',9,(255,255,255,255))):
                    name=f'{width}-{profile}-selection-{state}';context=contexts[name]
                    if context['year_caret_visible']is not False or context['input_focus']['xid']!=context['window']['xid']:
                        raise ValueError('Selection capture has unmatched caret/focus state.')
                    observed=crop(checked(actual/(name+'.png'),context['image_sha256']),(115,79,63,21))
                    native=pointer_native_seal.parent/'native-year65'/(profile+'-year65')/('state-'+state+'.png')
                    expected=crop(checked(native,pointer['inputs'][str(native.resolve())]),(225,189,63,21))
                    if {expected[2][row*63+column]for row in range(3,16)}!={background}:
                        raise ValueError('Native selection caret is not off;preserve failure and capture the matching phase.')
                    result,diff=compare_images(expected,observed,[]);result.update(name=name,profile=profile,state=state,caret_phase='off',native=str(native),actual=str(actual/(name+'.png')),native_resolution_matched=width==800,masks=[])
                    dest=output/name;dest.mkdir();write(dest/'native.png',63,21,expected[2]);write(dest/'actual.png',63,21,observed[2]);write(dest/'diff.png',63,21,diff);results.append(result)
    if focus_native_seal is not None:
        focus_native_seal=Path(focus_native_seal);focus=json.loads(focus_native_seal.read_bytes())
        if run_name!='year96'or not focus['passed']:raise ValueError('Focus pixels require year96 input and native focus discovery.')
        states=(('focus-b00','b00',False),('focus-d00','d00',True),('capture-e00','e00',True),
                ('selection-focus-g00','g00',False),('selection-focus-h00','h00',True))
        for profile in ('classic','ie4','plus'):
            for width in (800,1280):
                for suffix,state,focused in states:
                    name=f'{width}-{profile}-{suffix}';context=contexts[name];window=context['window'];screen=context['screen']
                    if (context['input_focus']['xid']==window['xid'])!=focused or not window['fully_on_screen']or window['scale_factor']!=1:
                        raise ValueError('Focus-state capture owner differs.')
                    if screen['size']!=[width,600 if width==800 else 720]or screen['gdk_dpi']!=96.0:raise ValueError('Focus capture mode differs.')
                    image=checked(actual/(name+'.png'),context['image_sha256'])
                    native=focus_native_seal.parent/'native-year74'/(profile+'-year74')/('state-'+state+'.png')
                    reference=checked(native,focus['inputs'][str(native.resolve())])
                    for label,(xx,yy,ww,hh)in (('year',(115,79,63,21)),('caption-face',(180,4,180,14))):
                        expected=crop(reference,(110+xx,110+yy,ww,hh));observed=crop(image,(xx,yy,ww,hh))
                        result,diff=compare_images(expected,observed,[])
                        result.update(name=name+'-'+label,profile=profile,state=state,region_kind=label,native=str(native),
                            actual=str(actual/(name+'.png')),native_resolution_matched=width==800,masks=[])
                        if label=='year':result['caret_phase_matched']=phase(expected,3)==phase(observed,3)
                        dest=output/(name+'-'+label);dest.mkdir();write(dest/'native.png',ww,hh,expected[2]);write(dest/'actual.png',ww,hh,observed[2]);write(dest/'diff.png',ww,hh,diff);results.append(result)
    if inventory(source)!=manifests:raise ValueError('Candidate changed during comparison.')
    for path,digest in inputs.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:raise ValueError('Capture changed during comparison.')
    result={'passed':all(row['passed']for row in results),'regions':len(results),
        'differing_pixels':sum(row['differing_pixels']for row in results),
        'compared_pixels':sum(row['compared_pixels']for row in results),
        'scope':'Stock year Edit63x21 and optional empty caption focus band only. Native800x600/8-bit vs Linux24-bit;1280x720 reuses native geometry. Focused pixels do not establish blink timing,pressed arrows,all themes or whole-applet parity.',
        'native_seal_sha256':hashlib.sha256(native_seal.read_bytes()).hexdigest(),'inputs':inputs,'results':results}
    (output/'report.json').write_text(json.dumps(result,indent=2)+'\n');return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('native-seal','source','evidence','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--run-name',choices=('year61','year67','year72','year96'),default='year61');parser.add_argument('--pointer-native-seal',type=Path);parser.add_argument('--focus-native-seal',type=Path)
    args=parser.parse_args();result=run(args.native_seal,args.source,args.evidence,args.output,run_name=args.run_name,pointer_native_seal=args.pointer_native_seal,focus_native_seal=args.focus_native_seal)
    print(json.dumps({key:value for key,value in result.items()if key not in ('inputs','results')}))
    return 0 if result['passed']else 1


if __name__=='__main__':raise SystemExit(main())

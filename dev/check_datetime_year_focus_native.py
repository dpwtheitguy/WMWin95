#!/usr/bin/env python3
"""Seal native year74 focus/cancel-mode evidence,including real reactivation."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


def verify(root,mcopy):
    root=Path(root).resolve();inputs={};profiles=[]
    def raw(path,pin=None):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
        if pin is not None and digest!=pin:raise ValueError('Native evidence changed: '+str(path))
        inputs[str(path)]=digest;return data
    def document(path):return json.loads(raw(path))
    expected={'A00':('1997',1997,1,716),'B00':('2000',2000,0,0),
        'C00':('2000',2000,0,0),'D00':('2000',2000,1,706),
        'E00':('2000',2000,1,706),'F00':('2000',2000,1,706),
        'G00':('1997',1997,0,0),'H00':('1997',1997,1,706)}
    for profile in ('classic','ie4','plus'):
        folder=root/(profile+'-year74');receipt=document(folder/'receipt.json')
        if receipt['profile']!=profile or not receipt['done']['complete']or set(receipt['states'])!=set(expected):raise ValueError('Incomplete native focus run.')
        for field,name in (('source','probe.c'),('binary','DTPR2.EXE'),('build','build.py'),('capture','capture.py'),('media_export','media.img')):
            raw(folder/name,receipt[field])
        states=[]
        for state,pin in receipt['states'].items():
            data=json.loads(raw(folder/(state.lower()+'.json'),pin['meta_sha256']));raw(folder/('state-'+state.lower()+'.png'),pin['png_sha256'])
            year=next(c for c in data['controls']if c['id']==706)
            if (data['probe'],data['screen'],data['bpp'],data['dpi'],data['lcid'])!=('datetime-year74',[800,600],8,96,1033):raise ValueError('Native conditions differ.')
            if (year['message_text'],data['local_time'][0],data['owner_active'],data['focus_id'])!=expected[state]or year['selection_raw']!=0:
                raise ValueError('Native focus/selection/preview differs: '+profile+'/'+state)
            states.append({'state':state,'year':year['message_text'],'active':data['owner_active'],'focus_id':data['focus_id'],'versions':data['versions']})
        traces=[]
        for name,phase in (('UPTRACE.JSN','focus-lost'),('DNTRACE.JSN','cancel-mode')):
            exported=raw(folder/name)
            with tempfile.TemporaryDirectory(prefix='win95lx-native-focus-')as temp:
                path=Path(temp)/name
                subprocess.run([str(mcopy),'-o','-i',str(folder/'media.img'),'::/'+name,str(path)],check=True,capture_output=True)
                if path.read_bytes()!=exported:raise ValueError('Trace differs from captured media.')
            samples=json.loads(exported);held=[s for s in samples if s['phase']=='held'];after=[s for s in samples if s['phase']==phase]
            if not held or len(after)<20 or any(s['system_year']!=1997 for s in held):raise ValueError('Held-year baseline differs.')
            if {s['text']for s in after}!={'2000'}or after[-1]['system_year']!=2000:raise ValueError('Capture loss did not stop/commit year.')
            traces.append({'name':name,'phase':phase,'samples':len(samples),'stopped_year':2000})
        restored=document(folder/'restore-diff.json')
        if restored['different_pixels']or not restored['loaded']or not restored['media_equal']or not restored['dimensions_match']:raise ValueError('Reference restore failed.')
        raw(folder/'before.png',restored['before_sha256']);raw(folder/'restored.png',restored['restored_sha256'])
        if restored['before_sha256']!=restored['restored_sha256']or not document(folder/'final-status.json')['running']:raise ValueError('Reference did not resume exactly.')
        profiles.append({'profile':profile,'states':states,'traces':traces})
    for path,pin in inputs.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=pin:raise ValueError('Evidence changed during verification.')
    return {'passed':True,'scope':'OSR2.5 native year74 focus/capture discovery only;no Linux or exact timing acceptance.','profiles':profiles,'inputs':inputs}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('--mcopy',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();result=verify(a.root,a.mcopy)
    with a.output.open('x')as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({'passed':result['passed'],'profiles':3,'states':24,'traces':6}))


if __name__=='__main__':main()

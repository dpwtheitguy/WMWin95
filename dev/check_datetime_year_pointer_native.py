#!/usr/bin/env python3
"""Verify native year selection and held-input discovery,not Linux acceptance."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


def verify(root,mcopy,tag='year65'):
    root=Path(root).resolve();inputs={};rows=[]
    def raw(path,pin=None):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
        if pin is not None and pin!=digest:raise ValueError('Native input changed: '+str(path))
        inputs[str(path)]=digest;return data
    def document(path):return json.loads(raw(path))
    for profile in ('classic','ie4','plus'):
        folder=root/(profile+'-'+tag);receipt=document(folder/'receipt.json')
        if receipt['profile']!=profile or not receipt['done']['complete']or len(receipt['states'])!=8:
            raise ValueError('Incomplete original run.')
        for field,name in (('source','probe.c'),('binary','DTPR2.EXE'),('build','build.py'),('capture','capture.py'),('media_export','media.img')):
            raw(folder/name,receipt[field])
        states={}
        for state,pin in receipt['states'].items():
            data=json.loads(raw(folder/(state.lower()+'.json'),pin['meta_sha256']))
            if data['probe']!='datetime-'+tag:raise ValueError('Native probe identity differs.')
            raw(folder/('state-'+state.lower()+'.png'),pin['png_sha256'])
            if (data['screen'],data['bpp'],data['dpi'],data['lcid'])!=([800,600],8,96,1033):raise ValueError('Native context differs.')
            states[state]=data
        for state,selection in (('E00',262146),('F00',262144),('G00',262144),('H00',65536)):
            control=next(c for c in states[state]['controls']if c['id']==706)
            if control['message_text']!='1997'or control['selection_raw']!=selection:raise ValueError('Native selection differs.')
        traces={}
        for name in ('UPTRACE.JSN','DNTRACE.JSN'):
            exported=raw(folder/name)
            with tempfile.TemporaryDirectory(prefix='win95lx-native-trace-')as temp:
                target=Path(temp)/name
                subprocess.run([str(mcopy),'-o','-i',str(folder/'media.img'),'::/'+name,str(target)],check=True,capture_output=True)
                if target.read_bytes()!=exported:raise ValueError('Exported trace differs from captured media.')
            samples=json.loads(exported)
            if len(samples)<100 or any(a['ms']>b['ms']for a,b in zip(samples,samples[1:])):raise ValueError('Incomplete/nonmonotonic native trace.')
            if samples[0]['text']!='1997'or samples[0]['system_year']!=1997:raise ValueError('Unexpected opening year.')
            held=[s for s in samples if s['phase']in ('inside','outside','returned')]
            outside=[s for s in held if s['phase']=='outside'];released=[s for s in samples if s['phase']=='released']
            if any(s['system_year']!=1997 for s in held):raise ValueError('System year changed while held.')
            if len({s['text']for s in outside})!=1:raise ValueError('Repeat did not pause outside.')
            if released[-1]['system_year']!=int(released[-1]['text']):raise ValueError('Release did not preview the final year.')
            if not any(s['text']!=outside[-1]['text']for s in held if s['phase']=='returned'):raise ValueError('Return did not resume repetition.')
            changes=[];prior=None
            for sample in samples:
                key=(sample['phase'],sample['text'],sample['system_year'])
                if key!=prior:changes.append(sample);prior=key
            traces[name]={'samples':len(samples),'changes':changes}
        restored=document(folder/'restore-diff.json')
        if restored['different_pixels']or not restored['loaded']or not restored['media_equal']or not restored['dimensions_match']:raise ValueError('Native restoration failed.')
        raw(folder/'before.png',restored['before_sha256']);raw(folder/'restored.png',restored['restored_sha256'])
        if restored['before_sha256']!=restored['restored_sha256']or not document(folder/'final-status.json')['running']:raise ValueError('Reference did not restore/resume.')
        rows.append({'profile':profile,'states':8,'traces':traces})
    for path,pin in inputs.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=pin:raise ValueError('Native evidence changed during verification.')
    return {'passed':True,'scope':'OSR2.5 native '+tag+' discovery only. Repeat acceleration/timing and Linux parity remain separate.','profiles':rows,'inputs':inputs}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('--mcopy',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--tag',choices=('year65','year66'),default='year65');a=p.parse_args()
    result=verify(a.root,a.mcopy,a.tag)
    with a.output.open('x')as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps({'passed':result['passed'],'profiles':len(result['profiles']),'states':24,'traces':6}))


if __name__=='__main__':main()

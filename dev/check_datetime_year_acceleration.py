#!/usr/bin/env python3
"""Replay sealed native year transitions through the candidate model,not a GUI gate."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from win95lx.control_panel.year_edit import YearEdit


def verify(seal_path):
    seal_path=Path(seal_path);seal=json.loads(seal_path.read_bytes())
    if not seal['passed']or len(seal['profiles'])!=3:raise ValueError('Native long-hold discovery is incomplete.')
    for path,digest in seal['inputs'].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:raise ValueError('Native evidence changed: '+path)
    rows=[];threshold_band=0
    for profile in seal['profiles']:
        for name,trace in profile['traces'].items():
            direction=1 if name=='UPTRACE.JSN'else -1
            inside_start=next(row['ms']for row in trace['changes']if row['phase']=='inside')
            previous=1997
            for row in trace['changes']:
                current=int(row['text']);phase=row['phase']
                if current==previous:continue
                old=previous;previous=current
                if phase not in ('inside','returned'):continue
                elapsed=(row['ms']-inside_start)/1000
                if phase=='returned'or elapsed<1.9:policy_time=0.;kind='single'
                elif elapsed>2.2:policy_time=3.;kind='accelerated'
                else:
                    # Native20ms observations and Win95 timer granularity do not
                    # resolve an exact2s boundary. Check both observed step kinds,
                    # while keeping that timing band explicitly unaccepted.
                    threshold_band+=1
                    one=old+direction
                    if one<1980:one=2099
                    elif one>2099:one=1980
                    policy_time=0. if current==one else 3.;kind='threshold-band-step-only'
                candidate=YearEdit(str(old));predicted=candidate.spin_held(direction,policy_time)
                old_single=YearEdit(str(old)).spin(direction)
                rows.append({'profile':profile['profile'],'trace':name,'phase':phase,'ms':row['ms'],
                    'old':old,'native':current,'predicted':predicted,'kind':kind,
                    'passed':predicted==current,'previous_single_step_matches':old_single==current})
    if len(rows)<200:raise ValueError('Native transition coverage is unexpectedly small.')
    return {'passed':all(row['passed']for row in rows),'transitions':len(rows),
        'previous_single_step_mismatches':sum(not row['previous_single_step_matches']for row in rows),
        'threshold_band_step_checks':threshold_band,
        'scope':'Native year66 value-transition replay only. Exact cadence/threshold timing and real guest effects are separate. Threshold band1.9–2.2s tests observed step kind,not timing.',
        'native_seal_sha256':hashlib.sha256(seal_path.read_bytes()).hexdigest(),
        'model_sha256':hashlib.sha256((ROOT/'src/win95lx/control_panel/year_edit.py').read_bytes()).hexdigest(),'results':rows}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('seal',type=Path);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    result=verify(args.seal)
    with args.output.open('x')as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps({key:value for key,value in result.items()if key!='results'}));return 0 if result['passed']else 1


if __name__=='__main__':raise SystemExit(main())

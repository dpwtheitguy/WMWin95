#!/usr/bin/env python3
"""Compare preview label inventories to pinned original STRINGTABLE resources.

This checks labels and counts only. It does not establish list ordering,behavior,
artwork or native acceptance for another Windows release/component profile.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from resources import extract


def string_block(data):
    values=[];offset=0
    for unused in range(16):
        if offset+2>len(data):raise ValueError('Truncated original STRINGTABLE length.')
        length=struct.unpack_from('<H',data,offset)[0];offset+=2;end=offset+length*2
        if end>len(data):raise ValueError('Truncated original STRINGTABLE text.')
        try:values.append(data[offset:end].decode('utf-16le'))
        except UnicodeError as error:raise ValueError('Invalid original STRINGTABLE text.')from error
        offset=end
    if any(data[offset:]):raise ValueError('Unexpected original STRINGTABLE trailing data.')
    return values


def compare_inventory(original,expected_sha256,implementation,groups,*,language=1033):
    if hashlib.sha256(original).hexdigest()!=expected_sha256:raise ValueError('Original Themes executable identity changed.')
    labels={}
    for kind,identifier,lang,data,fmt in extract(original):
        if kind!=6 or lang!=language:continue
        if not isinstance(identifier,int)or identifier<1:raise ValueError('Invalid original STRINGTABLE identifier.')
        for index,text in enumerate(string_block(data)):
            resource_id=(identifier-1)*16+index
            if resource_id in labels:raise ValueError('Duplicate original string resource.')
            labels[resource_id]=text
    tables={}
    for node in ast.parse(implementation).body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name)and target.id in groups:
                    if target.id in tables:raise ValueError('Duplicate preview inventory definition.')
                    values=ast.literal_eval(node.value)
                    if not isinstance(values,(list,tuple))or any(not isinstance(row,(list,tuple))or not row or not isinstance(row[0],str)for row in values):raise ValueError('Invalid preview inventory definition.')
                    tables[target.id]=[row[0]for row in values]
    results=[]
    for name,ids in groups.items():
        if name not in tables:raise ValueError('Missing implementation inventory: '+name)
        if any(i not in labels or not labels[i]for i in ids):raise ValueError('Missing original preview string: '+name)
        expected=Counter(labels[i]for i in ids);actual=Counter(tables[name])
        results.append(dict(inventory=name,expected_count=sum(expected.values()),actual_count=sum(actual.values()),
                            missing=list((expected-actual).elements()),unexpected=list((actual-expected).elements()),passed=expected==actual))
    return dict(passed=all(row['passed']for row in results),results=results,
                source_sha256=expected_sha256,implementation_sha256=hashlib.sha256(implementation.encode()).hexdigest(),
                scope='Original resource labels/counts only;no ordering,pixels,workflow or other-profile acceptance.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--config',type=Path,default=ROOT/'config/theme-preview-inventory-reference.json')
    parser.add_argument('--implementation',type=Path,default=ROOT/'src/win95lx/apps/theme_previews.py')
    args=parser.parse_args();config=json.loads(args.config.read_bytes())
    try:report=compare_inventory(args.original.read_bytes(),config['source_sha256'],args.implementation.read_text(),config['groups'],language=config['language'])
    except (ValueError,OSError,SyntaxError,KeyError)as error:parser.error(str(error))
    report['profile']=config['profile'];print(json.dumps(report,indent=2));return 0 if report['passed']else 1


if __name__=='__main__':raise SystemExit(main())

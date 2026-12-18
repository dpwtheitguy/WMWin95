"""Pure reviewed setup registration. No applet invokes root writes or APT."""
import copy,json
from win95lx.control_panel.component_registry import CALCULATOR,parse_adoption
from win95lx.control_panel.package_service import registry

def registration(policy,receipt_payload,actual):
 registry(policy);adopted=parse_adoption(receipt_payload)
 if actual.installed is not True or actual.payload_complete is not True or actual.checked is not True:raise ValueError('Install and verify the Calculator payload before adoption.')
 versions=[r.version for r in actual.records if r.package==CALCULATOR.package and r.status=='installed']
 if len(versions)!=1 or not versions[0]:raise ValueError('Calculator package version is ambiguous.')
 result=copy.deepcopy(policy);row={'id':CALCULATOR.programme,'label':CALCULATOR.label,'packages':[CALCULATOR.package]}
 matches=[r for r in result['programmes']if r['id']==CALCULATOR.programme]
 if matches and matches!=[row]:raise ValueError('Conflicting Calculator registration.')
 if any(CALCULATOR.package in r['packages']and r['id']!=CALCULATOR.programme for r in result['programmes']):raise ValueError('Calculator package belongs to another programme.')
 if not matches:result['programmes'].append(row)
 registry(result);receipt=json.dumps({'schema':2,'adopted':sorted(adopted|{CALCULATOR.id})},sort_keys=True).encode()+b'\n'
 return result,receipt

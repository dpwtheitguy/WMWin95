#!/usr/bin/env python3
"""Full-window13-preset WordPad sequence gate;preserve native and input identities.
Exit1 preserves exact pixel failures;no tolerance or caret masks are applied.
"""
from pathlib import Path
import sys,json,hashlib
import argparse
parser=argparse.ArgumentParser(description=__doc__)
for name in ('native','evidence','input-pins','output'):parser.add_argument('--'+name,type=Path,required=True)
parser.add_argument('--profile',choices=('classic','ie4','plus'),required=True)
parser.add_argument('--case-prefix',default='win95lx-audio-wordpad-empty')
args=parser.parse_args()
if Path(args.case_prefix).name!=args.case_prefix or args.case_prefix in ('','.','..'):
 parser.error('Case prefix must be a directory-name prefix.')
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/'src'),str(W/'tools')]
from pixels import read,write
from compare import crop,compare_images
from win95lx.control_panel.theme_appearance import parse_metrics
from win95lx.apps.theme_frame import SYSTEM_COLORS
native=args.native.resolve();expected_inputs=json.loads(args.input_pins.read_text());receipt=json.loads((native/'receipt.json').read_text());restore=json.loads((native/'restore-diff.json').read_text());assert receipt['done']['complete']and len(receipt['states'])==26
assert restore['dimensions_match']and restore['different_pixels']==0 and restore['media_equal']and json.loads((native/'final-status.json').read_text())['running']
expected_socket={'classic':'windows95-classic.qmp','ie4':'windows95.qmp','plus':'windows95-plus-reference.qmp'}[args.profile]
assert receipt['socket']==expected_socket
for key,name in [('source','probe.c'),('binary','APPR.EXE'),('build','build.py'),('capture','capture.py')]:assert hashlib.sha256((native/name).read_bytes()).hexdigest()==receipt[key]
build=json.loads((native/'build-receipt.json').read_text())
for field,name in [('source_sha256','probe.c'),('binary_sha256','APPR.EXE'),('builder_sha256','build.py')]:assert hashlib.sha256((native/name).read_bytes()).hexdigest()==build[field]
for field,digest in [('compiled_source_path','source_sha256'),('compiled_binary_path','binary_sha256')]:
 compiled=(native.parent/build[field]).resolve();assert compiled.is_relative_to(native.parent.resolve())and hashlib.sha256(compiled.read_bytes()).hexdigest()==build[digest]
names=[s['name']for s in json.loads((W/'config/theme-current-resource-reference.json').read_text())['scenes']];assert len(names)==13
for size in(800,1280):
 root=args.evidence/(args.case_prefix+str(size));assert json.loads((root/'terminal.json').read_text())['returncode']==0
 assert json.loads((root/'capture/inputs.json').read_text())==expected_inputs
 result=json.loads((root/'capture/result.json').read_text());assert result['passed']and result['themes']==13 and not result['errors']
out=args.output.resolve();private_root=next(parent for parent in native.parents if parent.name=='private')
assert out.is_relative_to(private_root)and not out.is_relative_to(native)and not out.is_relative_to(args.evidence.resolve())
out.mkdir(parents=True,exist_ok=False);rows=[]
normalize=lambda x:json.loads(json.dumps(x))
for i in range(13):
 for suffix,kind in [('E','existing'),('F','fresh')]:
  key='P%02d%s'%(i,suffix);image=native/('state-'+key.lower()+'.png');meta=native/(key.lower()+'.json');pin=receipt['states'][key];assert hashlib.sha256(image.read_bytes()).hexdigest()==pin['png_sha256']and hashlib.sha256(meta.read_bytes()).hexdigest()==pin['meta_sha256']
  n=json.loads(meta.read_text());assert n['screen']==[800,600]and n['window']==[80,65,600,411]and n['bpp']==8 and n['dpi']==96 and n['lcid']==1033 and n['os']==[4,0,1111];assert n['requested']==n['before_apply_selected']==names[i]
  fonts,metrics=parse_metrics(bytes.fromhex(n['ncm_hex']),bytes.fromhex(n['icon_metrics_hex']));colors={role:[(v>>shift)&255 for shift in(0,8,16)]for role,v in zip(SYSTEM_COLORS,n['colors'])};expected=crop(read(image),(80,65,600,411))
  for size in(800,1280):
   c=args.evidence/(args.case_prefix+str(size))/'capture';actual=c/('%02d-%s.png'%(i,kind));a=json.loads(actual.with_suffix('.json').read_text());assert a['theme']==n['requested']and a['window']==[80,65,600,411]
   observed=crop(read(actual),(80,65,600,411));result,diff=compare_images(expected,observed,[]);result.update(theme=a['theme'],kind=kind,size=size,native_menu_rectangles=n['menu_rectangles'],native_system_metrics=n['system_metrics'],reference_sha256=pin['png_sha256'],actual_sha256=hashlib.sha256(actual.read_bytes()).hexdigest(),fonts_match=normalize(fonts)==a['fonts'],metrics_match=normalize(metrics)==a['metrics'],colors_match=colors==a['colors'])
   folder=out/('%02d-%s-%d'%(i,kind,size));folder.mkdir();(folder/'report.json').write_text(json.dumps(result,indent=2)+'\n')
   side=[]
   for y in range(411):side.extend(expected[2][y*600:(y+1)*600]+observed[2][y*600:(y+1)*600])
   write(folder/'comparison.png',1200,411,side);write(folder/'diff.png',600,411,diff);rows.append(result)
summary=dict(profile=args.profile,scope='OSR2.5 13preset Colors+Fonts+Metrics existing/fresh fullwindow.800matched native;1280fixed-window compatibility against native800.24bitLinux vs8bitnative;not physical input/full app acceptance.',comparisons=len(rows),passed=sum(r['passed']for r in rows),failed=sum(not r['passed']for r in rows),differing_pixels=sum(r['differing_pixels']for r in rows),compared_pixels=sum(r['compared_pixels']for r in rows),rows=rows)
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items()if k!='rows'}));print([(r['theme'],r['kind'],r['differing_pixels'],r['fonts_match'],r['metrics_match'],r['colors_match'])for r in rows if r['size']==800])

raise SystemExit(0 if summary["failed"]==0 and all(r["fonts_match"]and r["metrics_match"]and r["colors_match"]for r in rows)else 1)
